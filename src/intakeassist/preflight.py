"""Startup check for the container (scripts/start.sh): refuse to start a misconfigured
public demo (DEMO_MODE on without an access code, a remote database without TLS).

    python -m intakeassist.preflight     # exit 0 = fine, 1 = refuse to start
"""

from __future__ import annotations

import sys

from intakeassist.config import demo_problems, get_settings


def main() -> int:
    problems = demo_problems(get_settings())
    for problem in problems:
        print(f"refusing to start: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
