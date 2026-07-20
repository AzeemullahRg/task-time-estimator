"""CLI Claude runs at the start of a substantive task to record its estimate.

Usage:
  python record_estimate.py --session <id> --min 10 --max 20 --complexity medium [--phases "plan:2,code:10,test:5"]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import load_session, now, save_session, utf8_stdout


def main():
    utf8_stdout()
    p = argparse.ArgumentParser()
    p.add_argument("--session", required=True)
    p.add_argument("--min", type=float, required=True, dest="min_minutes")
    p.add_argument("--max", type=float, required=True, dest="max_minutes")
    p.add_argument("--complexity", choices=["easy", "medium", "hard"], default="medium")
    p.add_argument("--phases", default="")
    args = p.parse_args()

    state = load_session(args.session) or {
        "task_start": now(), "status": "running", "tool_calls": 0,
        "phases": {}, "prompt": "",
    }
    state["estimate"] = {
        "min_minutes": args.min_minutes,
        "max_minutes": args.max_minutes,
        "complexity": args.complexity,
        "phases": args.phases,
        "recorded_at": now(),
    }
    save_session(args.session, state)
    icon = {"easy": "\U0001F7E2", "medium": "\U0001F7E1", "hard": "\U0001F534"}[args.complexity]
    print(
        f"Estimate recorded: {args.min_minutes:g}-{args.max_minutes:g} min "
        f"{icon} {args.complexity}"
    )


if __name__ == "__main__":
    main()
