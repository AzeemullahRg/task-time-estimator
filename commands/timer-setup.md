---
description: Configure the task-timer statusline in your settings.json
allowed-tools: Read, Edit, Write, Bash(python *)
---

Set up the Task Time Estimator statusline for this user. Plugins cannot ship a statusline, so it must be added to the user's own `~/.claude/settings.json`.

1. First verify Python works: run `python --version`. If it fails, tell the user Python 3.8+ must be on PATH and stop.
2. Read `~/.claude/settings.json` (create it with `{}` if it doesn't exist).
3. If a `statusLine` key already exists, show it to the user and ask before replacing it. Otherwise add:

```json
"statusLine": {
  "type": "command",
  "command": "python \"${CLAUDE_PLUGIN_ROOT}/scripts/statusline.py\"",
  "refreshInterval": 1
}
```

Important: `${CLAUDE_PLUGIN_ROOT}` above is substituted with this plugin's absolute install path when this command runs — write the RESOLVED absolute path into settings.json (statusline configs do not resolve plugin variables). On Windows, use forward slashes in the path.

4. Confirm to the user that the statusline is configured and will appear on their next session (or immediately).
