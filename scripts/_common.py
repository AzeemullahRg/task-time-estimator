"""Shared state helpers for the task-time-estimator plugin.

State lives under ~/.claude/task-timer/ so the hooks (which know
CLAUDE_PLUGIN_ROOT) and the statusline command (which doesn't) agree
on one location.
"""
import json
import sys
import time
from pathlib import Path

DATA_DIR = Path.home() / ".claude" / "task-timer"
SESSIONS_DIR = DATA_DIR / "sessions"
HISTORY_FILE = DATA_DIR / "history.jsonl"

# Tool name -> coarse phase label shown in the statusline.
PHASE_MAP = {
    "Read": "exploring", "Glob": "exploring", "Grep": "exploring",
    "WebFetch": "exploring", "WebSearch": "exploring", "Agent": "exploring",
    "Task": "exploring", "ToolSearch": "exploring",
    "Edit": "coding", "Write": "coding", "NotebookEdit": "coding",
    "Bash": "running", "PowerShell": "running", "Workflow": "running",
}


def utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def read_stdin_json():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def ensure_dirs():
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)


def session_path(session_id):
    safe = "".join(c for c in str(session_id) if c.isalnum() or c in "-_")
    return SESSIONS_DIR / f"{safe or 'unknown'}.json"


def load_session(session_id):
    try:
        return json.loads(session_path(session_id).read_text(encoding="utf-8"))
    except Exception:
        return None


def save_session(session_id, state):
    ensure_dirs()
    session_path(session_id).write_text(
        json.dumps(state, ensure_ascii=False), encoding="utf-8"
    )


def append_history(record):
    ensure_dirs()
    with HISTORY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_history(limit=500):
    try:
        lines = HISTORY_FILE.read_text(encoding="utf-8").splitlines()
    except Exception:
        return []
    records = []
    for line in lines[-limit:]:
        try:
            records.append(json.loads(line))
        except Exception:
            continue
    return records


def classify_tool(tool_name):
    return PHASE_MAP.get(tool_name, "working")


def fmt_duration(seconds):
    seconds = max(0, int(seconds))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}h {m}m"
    if m:
        return f"{m}m {s:02d}s"
    return f"{s}s"


def now():
    return time.time()
