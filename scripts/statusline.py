"""Statusline command: live elapsed time, remaining estimate, phase, progress.

Configure in ~/.claude/settings.json:
  "statusLine": {
    "type": "command",
    "command": "python \"D:/work/task-time-estimator/scripts/statusline.py\"",
    "refreshInterval": 1
  }
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (classify_tool, fmt_duration, load_session, now,
                     read_stdin_json, utf8_stdout)

BAR_LEN = 10


def progress_bar(fraction):
    fraction = max(0.0, min(fraction, 0.99))
    filled = int(round(fraction * BAR_LEN))
    return "█" * filled + "░" * (BAR_LEN - filled), int(fraction * 100)


def main():
    utf8_stdout()
    data = read_stdin_json()
    session_id = data.get("session_id", "unknown")
    model = (data.get("model") or {}).get("display_name", "")
    ctx = (data.get("context_window") or {}).get("used_percentage")

    state = load_session(session_id)
    parts = []

    if state and state.get("status") == "running" and state.get("task_start"):
        elapsed = now() - state["task_start"]
        parts.append(f"⏱ {fmt_duration(elapsed)}")
        est = state.get("estimate")
        if est:
            hi = est["max_minutes"] * 60
            remaining = hi - elapsed
            if remaining > 0:
                parts.append(f"~{fmt_duration(remaining)} left")
            else:
                parts.append(f"est +{fmt_duration(-remaining)} over")
            bar, pct = progress_bar(elapsed / hi if hi else 0)
            parts.append(f"[{bar}] {pct}%")
        if state.get("last_tool"):
            parts.append(f"phase: {classify_tool(state['last_tool'])}")
        parts.append(f"{state.get('tool_calls', 0)} tools")
    elif state and state.get("last_duration_s"):
        line = f"✓ last task {fmt_duration(state['last_duration_s'])}"
        est = state.get("estimate")
        if est:
            line += f" (est {est['min_minutes']:g}–{est['max_minutes']:g}m)"
        parts.append(line)
    else:
        parts.append("⏱ task-timer ready")

    if model:
        parts.append(model)
    if ctx is not None:
        parts.append(f"ctx {ctx}%")

    print(" · ".join(parts))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("task-timer")
    sys.exit(0)
