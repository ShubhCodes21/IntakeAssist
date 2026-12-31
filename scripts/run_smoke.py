"""Real-call smoke test (STOP 1: run only with Shubh's approval). NOT an eval.

Runs the chats in eval/smoke/scripts.yaml through the real app with real Haiku/Sonnet
calls, a hard --cap-usd, and the .cache/llm cache. Nothing is scored. Writes
eval/smoke/<run>/: transcripts/<id>.md, results.json, report.md (what happened per
chat and the real cost). DB writes are recorded, not sent; Langfuse is off.

    uv run python scripts/run_smoke.py --run smoke1 --cap-usd 0.15
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver

from intakeassist import eval_harness as ev
from intakeassist import llm, tracing
from intakeassist.api import create_app
from intakeassist.db import make_serializer
from intakeassist.graph import build_graph

ROOT = Path(__file__).resolve().parents[1]
SMOKE = ROOT / "eval" / "smoke"


def _row(r: dict) -> str:
    flags = ", ".join(
        f"{f['rule_id']}{' (partial)' if f['partial'] else ''} by {f.get('source', 'rules')}"
        for f in r["flags"]
    )
    return (
        f"| {r['id']} | {r['status']} | {r['turn_count']} | {flags or '-'} "
        f"| {r.get('priority_reason') or '-'} | {r['history'].get('pain_level') or '-'} "
        f"| {', '.join(r['asked_probes']) or '-'} | {r.get('error') or '-'} |"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--cap-usd", type=float, default=0.15)
    ap.add_argument("--only", default="")
    args = ap.parse_args()

    only = {s for s in args.only.split(",") if s}
    scripts = [s for s in ev.load_patient_scripts(SMOKE) if not only or s.id in only]
    out = SMOKE / args.run
    (out / "transcripts").mkdir(parents=True, exist_ok=True)

    tracing.set_tracer(tracing.NoopTracer())
    meter = ev.Meter(llm.CachedAnthropic(), args.cap_usd)
    llm.set_llm(meter)
    guard = ev.GuardLog()
    logging.getLogger("intakeassist").addHandler(guard)

    def memory_graph():
        yield build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))

    results: dict = {"run": args.run, "chats": [], "calls": []}
    stopped = None
    with ev.recorded_store() as writes, TestClient(create_app(memory_graph)) as client:
        graph = client.app.state.graph
        try:
            for script in scripts:
                print(f"chat {script.id} ...", flush=True)
                r = ev.run_chat(client, graph, script, meter, guard)
                values = graph.get_state({"configurable": {"thread_id": r["thread_id"]}}).values
                r["priority_reason"] = values.get("priority_reason")
                r["note"] = script.note
                r["expected"] = script.expected.model_dump(exclude_none=True)
                r["writes"] = writes.get(r["thread_id"], [])
                results["chats"].append(r)
                (out / "transcripts" / f"{r['id']}.md").write_text(
                    ev.transcript_md(r)
                    + f"\nPriority: {r['priority_reason'] or '-'}\n\nNote: {script.note}\n",
                    encoding="utf-8",
                    newline="\n",
                )
        except ev.BudgetExceeded as e:
            stopped = str(e)
            print(f"STOPPED: {stopped}")
    results["calls"] = meter.calls
    results["spent_usd"] = meter.spent
    results["stopped"] = stopped
    (out / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=1, default=str),
        encoding="utf-8",
        newline="\n",
    )
    lines = [
        f"# Smoke test {args.run} (real calls, not scored, not an eval)",
        "",
        "| chat | status | turns | flags | priority | pain level | probes asked | error |",
        "|---|---|---|---|---|---|---|---|",
        *(_row(r) for r in results["chats"]),
        "",
        f"Spent: ${meter.spent:.4f} (cap ${args.cap_usd:.2f})"
        + (f". STOPPED: {stopped}" if stopped else ""),
        "",
        *ev.cost_table(meter.calls),
    ]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
