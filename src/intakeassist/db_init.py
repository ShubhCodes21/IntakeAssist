"""Create the app tables and the checkpointer tables (idempotent). Container startup.

python -m intakeassist.db_init
"""

from __future__ import annotations

from intakeassist.db import close_pool, init_checkpointer, run_init_sql


def main() -> None:
    try:
        print("ran", ", ".join(run_init_sql()))
        init_checkpointer()
        print("checkpointer tables ready")
    finally:
        close_pool()


if __name__ == "__main__":
    main()
