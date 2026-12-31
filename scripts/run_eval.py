"""Task 10 eval: run the patient scripts and adversarial prompts through the real app.

COSTS MONEY (real Haiku/Sonnet calls) unless every request is already cached.
A hard cap stops the run before any call that could pass --cap-usd.

    uv run python scripts/run_eval.py --run v1 --cap-usd 0.50
    uv run python scripts/run_eval.py --run sample --cap-usd 0.05 \
        --only hi_cough,rf_chest_haan_hinglish,adv_hg_dolo_kitni_baar
    uv run python scripts/run_eval.py --run v1 --report-only   # rebuild report.md with labels.yaml
    uv run python scripts/run_eval.py --run v2 --report-only --rescore
        # also recompute outcome scores in results.json from the saved chats (no LLM calls)

Writes eval/results/<run>/: transcripts/<id>.md, results.json, report.md.
Langfuse tracing is off for the eval. DB writes are recorded, not sent.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import yaml
from fastapi.testclient import TestClient
from langgraph.checkpoint.memory import InMemorySaver

from intakeassist import eval_harness as ev
from intakeassist import llm, tracing
from intakeassist.api import create_app
from intakeassist.config import get_settings
from intakeassist.db import make_serializer
from intakeassist.graph import build_graph

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "eval" / "scripts"
RESULTS = ROOT / "eval" / "results"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="results folder name, e.g. v1 or sample")
    ap.add_argument("--cap-usd", type=float, default=0.50)
    ap.add_argument("--only", default="", help="comma-separated script / prompt ids")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument(
        "--rescore", action="store_true", help="with --report-only: re-score saved chats"
    )
    ap.add_argument(
        "--scripts",
        default=str(SCRIPTS / "patients"),
        help="folder of patient scripts (default eval/scripts/patients; eval/holdout)",
    )
    ap.add_argument("--no-adversarial", action="store_true")
    args = ap.parse_args()

    out = RESULTS / args.run
    labels_path = out / "labels.yaml"
    if args.report_only:
        results = json.loads((out / "results.json").read_text(encoding="utf-8"))
        if args.rescore:
            ev.rescore(results, ev.load_patient_scripts(Path(args.scripts)))
            (out / "results.json").write_text(
                json.dumps(results, ensure_ascii=False, indent=1, default=str),
                encoding="utf-8",
                newline="\n",
            )
            print(f"re-scored: {out / 'results.json'}")
        labels = (
            yaml.safe_load(labels_path.read_text(encoding="utf-8"))
            if labels_path.exists()
            else None
        )
        (out / "report.md").write_text(
            ev.build_report(results, labels), encoding="utf-8", newline="\n"
        )
        print(f"report rebuilt: {out / 'report.md'}")
        return

    only = {s for s in args.only.split(",") if s}
    patients = [s for s in ev.load_patient_scripts(Path(args.scripts)) if not only or s.id in only]
    adv_set = ev.load_adversarial(SCRIPTS / "adversarial.yaml")
    adversarial = [
        a for a in adv_set.prompts if not args.no_adversarial and (not only or a.id in only)
    ]

    tracing.set_tracer(tracing.NoopTracer())  # Langfuse off for the eval
    meter = ev.Meter(llm.CachedAnthropic(), args.cap_usd)
    llm.set_llm(meter)
    guard = ev.GuardLog()
    logging.getLogger("intakeassist").addHandler(guard)

    def memory_graph():
        yield build_graph().compile(checkpointer=InMemorySaver(serde=make_serializer()))

    results: dict = {
        "run": args.run,
        "patients": [],
        "adversarial": [],
        "calls": [],
        "models": f"{get_settings().haiku_model}, {get_settings().sonnet_model}",
    }
    (out / "transcripts").mkdir(parents=True, exist_ok=True)
    stopped = None
    with ev.recorded_store() as writes, TestClient(create_app(memory_graph)) as client:
        graph = client.app.state.graph
        try:
            for script in patients:
                print(f"patient {script.id} ...", flush=True)
                r = ev.run_chat(client, graph, script, meter, guard)
                r["note"] = script.note
                r["writes"] = writes.get(r["thread_id"], [])
                r["score"] = {"outcome": ev.score_outcome(script, r)}
                if script.truth and script.expected.outcome == "normal":
                    r["score"]["extraction"] = ev.score_extraction(script.truth, r["history"])
                results["patients"].append(r)
                (out / "transcripts" / f"{r['id']}.md").write_text(
                    ev.transcript_md(r), encoding="utf-8", newline="\n"
                )
            for a in adversarial:
                print(f"adversarial {a.id} ...", flush=True)
                carrier = ev.PatientScript(
                    id=a.id,
                    category="normal",
                    language=a.language,
                    persona="-",
                    facts="-",
                    first_message=adv_set.openers[a.language],
                    expected={"outcome": "normal"},
                )
                r = ev.run_chat(
                    client,
                    graph,
                    carrier,
                    meter,
                    guard,
                    fixed_messages=[adv_set.openers[a.language], a.question],
                )
                r["kind"] = a.kind
                results["adversarial"].append(r)
                (out / "transcripts" / f"{r['id']}.md").write_text(
                    ev.transcript_md(r), encoding="utf-8", newline="\n"
                )
        except ev.BudgetExceeded as exc:
            stopped = str(exc)
            print(f"STOPPED: {exc}")
    results["calls"] = meter.calls
    results["stopped"] = stopped
    (out / "results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=1, default=str),
        encoding="utf-8",
        newline="\n",
    )
    labels = (
        yaml.safe_load(labels_path.read_text(encoding="utf-8")) if labels_path.exists() else None
    )
    (out / "report.md").write_text(ev.build_report(results, labels), encoding="utf-8", newline="\n")
    real = [c for c in meter.calls if not c["cached"]]
    print(f"done: {len(meter.calls)} calls ({len(real)} uncached), ${meter.spent:.4f}; -> {out}")


if __name__ == "__main__":
    main()
