"""UserPromptSubmit hook: start the task timer and inject the estimation
protocol (plus calibration data from past tasks) into Claude's context."""
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (fmt_duration, load_history, now, read_stdin_json,
                     save_session, utf8_stdout)


def calibration_summary():
    history = [r for r in load_history() if r.get("tool_calls", 0) >= 3]
    if not history:
        return "No history yet — estimate from first principles and be conservative."
    durations = [r["duration_s"] for r in history]
    lines = [
        f"{len(history)} substantive tasks logged, median {fmt_duration(statistics.median(durations))}."
    ]
    estimated = [r for r in history if r.get("estimate")]
    if estimated:
        within = sum(
            1 for r in estimated
            if r["estimate"]["min_minutes"] * 60 <= r["duration_s"] <= r["estimate"]["max_minutes"] * 60
        )
        lines.append(f"Estimate hit rate so far: {within}/{len(estimated)} within range.")
    lines.append("Recent tasks (actuals):")
    for r in history[-5:]:
        snippet = (r.get("prompt") or "").replace("\n", " ")[:60]
        est = r.get("estimate")
        est_txt = (
            f", est {est['min_minutes']:g}-{est['max_minutes']:g}m" if est else ""
        )
        lines.append(
            f'- "{snippet}" -> {fmt_duration(r["duration_s"])}, {r.get("tool_calls", 0)} tools{est_txt}'
        )
    return "\n".join(lines)


def main():
    utf8_stdout()
    data = read_stdin_json()
    session_id = data.get("session_id", "unknown")
    prompt = data.get("prompt", "")

    save_session(session_id, {
        "task_start": now(),
        "prompt": prompt[:200],
        "status": "running",
        "tool_calls": 0,
        "phases": {},
        "last_tool": None,
        "last_tool_time": None,
        "estimate": None,
    })

    plugin_root = os.environ.get("CLAUDE_PLUGIN_ROOT", "")
    record_cmd = (
        f'python "{plugin_root}/scripts/record_estimate.py" '
        f'--session {session_id} --min <min_minutes> --max <max_minutes> '
        f'--complexity <easy|medium|hard>'
    )

    context = f"""[Task Time Estimator is active for this session]
If this prompt starts a SUBSTANTIVE task (likely 3+ tool calls: implementing, refactoring, debugging, multi-file work), do this FIRST, before any other tool call:
1. Record your wall-clock estimate by running:
   {record_cmd}
2. Tell the user the estimate in one short line, e.g. "Estimated: 10-20 min (medium complexity)", then start working normally.

If this is a quick question, conversation, or a trivial one-tool lookup: skip all of this and do NOT mention the estimator.

Calibrate against your real past performance:
{calibration_summary()}"""

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": context,
        }
    }))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit(0)  # never break the user's prompt over a timer
