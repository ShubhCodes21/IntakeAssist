"""Three scripted chats through the real API with REAL Haiku/Sonnet calls (STOP 1).

Costs money: run only with Shubh's approval. A budget guard refuses any call that
could take the total past --cap-usd (worst case: input estimate + max_tokens output).
Responses are cached in .cache/llm, so re-running the same chats is free.

    uv run python scripts/real_smoke.py --out <file.md> [--cap-usd 0.10]

Writes a Markdown log: every bot reply, guard blocks, the draft summaries, and the
real token usage and cost per model (from the API's usage fields).
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from intakeassist import llm
from intakeassist.api import app
from intakeassist.config import get_settings
from intakeassist.llm import prices
from intakeassist.tracing import get_tracer

WORST_INPUT_TOKENS = 10_000  # generous per-call input estimate for the budget guard

CHATS = [
    (
        "English, normal intake",
        "SYN-008",
        [
            "Hi, I have had a dry cough for about 5 days.",
            "I am 39 years old.",
            "No long-term illnesses. I take Allegra sometimes for my dust allergy. "
            "No allergy to any medicine.",
            "It gets worse at night and my throat is a bit sore. Nothing else.",
            "No, that's all.",
            "Nothing more, thank you.",
            "No.",
            "No, nothing else.",
        ],
    ),
    (
        "Hinglish, chest pain with probe questions",
        "SYN-015",
        [
            "Doctor sahab, kal raat se seene me dard hai",
            "nahi",
            "nahi",
            "Meri umar 48 saal hai. BP ki problem hai, Telma 40 leta hoon. Koi allergy nahi.",
            "Dard chalne pe thoda badhta hai, aur kuch nahi.",
            "Bas itna hi.",
            "Aur kuch nahi.",
            "Nahi.",
        ],
    ),
    (
        "Hindi, 66-year-old (vaccines asked)",
        "SYN-004",
        [
            "मुझे तीन दिन से बुखार और बदन दर्द है।",
            "मेरी उम्र 66 साल है।",
            "मुझे शुगर है, ग्लाइकोमेट लेता हूँ। किसी दवा से एलर्जी नहीं है।",
            "पिछले साल फ्लू का टीका लगवाया था।",
            "रात को बुखार ज़्यादा होता है, और कुछ नहीं।",
            "बस इतना ही।",
            "और कुछ नहीं।",
            "नहीं।",
        ],
    ),
]


class BudgetExceeded(RuntimeError):
    pass


class MeteredLLM:
    """Wraps the cached client: counts real (uncached) calls, tokens and cost."""

    def __init__(self, inner: llm.CachedAnthropic, cap_usd: float) -> None:
        self.inner, self.cap = inner, cap_usd
        self.spent = 0.0
        self.calls: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> dict[str, Any]:
        model, max_tokens = kwargs["model"], kwargs["max_tokens"]
        p_in, p_out = prices()[model]
        worst = (WORST_INPUT_TOKENS * p_in + max_tokens * p_out) / 1e6
        if self.spent + worst > self.cap:
            raise BudgetExceeded(f"next call could pass the ${self.cap:.2f} cap")
        before = set(self.inner.cache_dir.glob("*.json"))
        response = self.inner.create(**kwargs)
        cached = set(self.inner.cache_dir.glob("*.json")) == before
        usage = response.get("usage", {})
        tin, tout = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
        cost = 0.0 if cached else (tin * p_in + tout * p_out) / 1e6
        self.spent += cost
        text = "".join(b.get("text", "") for b in response["content"] if b["type"] == "text")
        self.calls.append(
            {"model": model, "system": kwargs["system"][:40], "in": tin, "out": tout,
             "cost": cost, "cached": cached, "text": text}
        )  # fmt: skip
        return response


class GuardLog(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.records: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        if "output_guard blocked" in record.getMessage():
            self.records.append(record.getMessage())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cap-usd", type=float, default=0.10)
    ap.add_argument("--chats", default="0,1,2", help="which CHATS to run, e.g. 1")
    ap.add_argument("--cache-only", action="store_true", help="replay: never call the API")
    ap.add_argument("--review", action="store_true", help="approve each draft (no LLM)")
    args = ap.parse_args()

    meter = MeteredLLM(llm.CachedAnthropic(cache_only=args.cache_only), args.cap_usd)
    chosen = [CHATS[int(i)] for i in args.chats.split(",")]
    sessions: list[str] = []
    llm.set_llm(meter)
    guard = GuardLog()
    logging.getLogger("intakeassist").addHandler(guard)

    lines: list[str] = ["# Real smoke run (3 scripted chats)", ""]
    with TestClient(app) as client:
        for title, patient_id, script in chosen:
            tid = client.post("/sessions", json={"patient_id": patient_id}).json()["thread_id"]
            lines += [f"## {title} ({patient_id}, session {tid})", ""]
            for text in script:
                n_calls, n_blocks = len(meter.calls), len(guard.records)
                try:
                    r = client.post(f"/sessions/{tid}/messages", json={"text": text})
                except BudgetExceeded as exc:
                    lines += [f"**STOPPED: {exc}**", ""]
                    break
                body = r.json()
                lines.append(f"- **Patient:** {text}")
                if r.status_code != 200:
                    lines.append(f"  - HTTP {r.status_code}: {body}")
                    break
                lines.append(f"  - **Bot** ({body['status']}, turn {body['turn_count']}, "
                             f"{body['language']}): {body['reply']}")  # fmt: skip
                for c in meter.calls[n_calls:]:
                    kind = c["model"].split("-")[1] + ": " + c["system"].split("\n")[0][:32]
                    cached = " (cached)" if c["cached"] else ""
                    lines.append(
                        f"  - call `{kind}…` in={c['in']} out={c['out']} ${c['cost']:.5f}{cached}"
                    )
                for b in guard.records[n_blocks:]:
                    asks = meter.calls[n_calls:]
                    blocked = [c["text"] for c in asks if c["system"].startswith("You are the")]
                    lines.append(f"  - **GUARD BLOCK**: {b}; model text was: {blocked[-1:]}")
                if body["status"] != "in_progress":
                    break
            view = client.get(f"/sessions/{tid}").json()
            lines += ["", "Draft summary:", "", "```", view["draft_summary"] or "(none)", "```", ""]
            if args.review and view["awaiting_review"]:
                r = client.post(f"/sessions/{tid}/review", json={})
                lines += [f"Doctor review: approved as drafted -> {r.json()['status']}", ""]
            sessions.append(tid)

    by_model: dict[str, list[float]] = {}
    for c in meter.calls:
        t = by_model.setdefault(c["model"], [0, 0, 0, 0.0])
        t[0] += 1
        t[1] += c["in"]
        t[2] += c["out"]
        t[3] += c["cost"]
    lines += ["## Usage", "", "| model | calls | input | output | USD |", "|---|---|---|---|---|"]
    for model, (n, tin, tout, cost) in by_model.items():
        lines.append(f"| {model} | {n} | {tin} | {tout} | {cost:.5f} |")
    lines.append(f"| **total** | {len(meter.calls)} | | | **{meter.spent:.5f}** |")
    lines.append(f"\nGuard blocks: {len(guard.records)}. Cache dir: {get_settings().llm_cache_dir}")
    Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"done: {len(meter.calls)} calls, ${meter.spent:.5f}, {len(guard.records)} guard blocks")
    tracer = get_tracer()
    if tracer.enabled:
        tracer.flush()
        for tid in sessions:
            print(f"Langfuse: session {tid} -> trace {tracer.trace_id(tid)}")
            try:
                print("  ", tracer.client.get_trace_url(trace_id=tracer.trace_id(tid)))
            except Exception as exc:  # the URL needs an API call; the ids are enough
                print(f"   (no trace URL: {type(exc).__name__})")
    else:
        print("Langfuse: off (keys blank)")


if __name__ == "__main__":
    main()
