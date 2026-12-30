"""Side-by-side metrics of eval runs (counts only), from results.json + labels.yaml.

uv run python scripts/compare_runs.py v1 v2 --out eval/results/v2/compare_v1_v2.md
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

from intakeassist import eval_harness as ev

RESULTS = Path(__file__).resolve().parents[1] / "eval" / "results"


def load(run: str) -> tuple[dict, dict | None]:
    folder = RESULTS / run
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    labels_path = folder / "labels.yaml"
    labels = (
        yaml.safe_load(labels_path.read_text(encoding="utf-8")) if labels_path.exists() else None
    )
    return results, labels


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out")
    args = ap.parse_args()
    table = ev.compare_md({run: load(run) for run in args.runs})
    if args.out:
        Path(args.out).write_text(table, encoding="utf-8", newline="\n")
    print(table)


if __name__ == "__main__":
    main()
