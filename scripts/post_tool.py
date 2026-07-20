"""PostToolUse hook: count tool calls and track the current phase."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (classify_tool, load_session, now, read_stdin_json,
                     save_session)


def main():
    data = read_stdin_json()
    session_id = data.get("session_id", "unknown")
    tool_name = data.get("tool_name", "?")

    state = load_session(session_id)
    if state is None:
        state = {
            "task_start": now(), "status": "running", "tool_calls": 0,
            "phases": {}, "prompt": "", "estimate": None,
        }
    phase = classify_tool(tool_name)
    state["tool_calls"] = state.get("tool_calls", 0) + 1
    phases = state.setdefault("phases", {})
    phases[phase] = phases.get(phase, 0) + 1
    state["last_tool"] = tool_name
    state["last_tool_time"] = now()
    state["status"] = "running"
    save_session(session_id, state)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)  # never block a tool call over bookkeeping
