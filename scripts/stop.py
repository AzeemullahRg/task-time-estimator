"""Stop hook: finalize the task, show the completed-vs-estimated summary,
and append the record to history for future calibration."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (append_history, fmt_duration, load_session, now,
                     read_stdin_json, save_session, utf8_stdout)


def verdict(duration_s, est):
    lo, hi = est["min_minutes"] * 60, est["max_minutes"] * 60
    if duration_s < lo:
        return f"✅ {fmt_duration(lo - duration_s)} under estimate"
    if duration_s <= hi:
        return "✅ within estimate"
    return f"⚠️ {fmt_duration(duration_s - hi)} over estimate"


def main():
    utf8_stdout()
    data = read_stdin_json()
    if data.get("stop_hook_active"):
        return
    session_id = data.get("session_id", "unknown")

    state = load_session(session_id)
    if not state or state.get("status") != "running":
        return

    duration_s = now() - state.get("task_start", now())
    tool_calls = state.get("tool_calls", 0)
    estimate = state.get("estimate")

    state["status"] = "idle"
    state["last_duration_s"] = duration_s
    save_session(session_id, state)

    if tool_calls >= 1:
        append_history({
            "ts": now(),
            "session_id": session_id,
            "prompt": state.get("prompt", ""),
            "duration_s": round(duration_s, 1),
            "tool_calls": tool_calls,
            "phases": state.get("phases", {}),
            "estimate": estimate,
        })

    # Only announce turns that were actual tasks, not quick replies.
    if tool_calls < 3 and duration_s < 60:
        return

    parts = [f"⏱️ Completed in {fmt_duration(duration_s)}"]
    if estimate:
        parts.append(
            f"estimated {estimate['min_minutes']:g}–{estimate['max_minutes']:g}m"
        )
        parts.append(verdict(duration_s, estimate))
    parts.append(f"{tool_calls} tool calls")
    print(json.dumps({"systemMessage": " · ".join(parts), "suppressOutput": True}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
