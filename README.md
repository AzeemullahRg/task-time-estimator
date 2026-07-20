# Task Time Estimator — Claude Code plugin

Answers "is this going to take 30 seconds or 30 minutes?" Before starting a
substantive task, Claude records a time estimate; while it works, the
statusline shows a live elapsed timer, remaining estimate, phase, and tool
count; when it finishes, you get an estimated-vs-actual summary. Every
completed task is logged, and future estimates are calibrated against your
real history instead of the model's imagination.

## How it works

| Piece | Mechanism |
|---|---|
| Start timer + inject estimation protocol & calibration data | `UserPromptSubmit` hook (`scripts/prompt_submit.py`) |
| Claude records its estimate | It runs `scripts/record_estimate.py --session <id> --min 10 --max 20 --complexity medium` |
| Live progress signal | `PostToolUse` hook counts tool calls and classifies the phase (exploring / coding / running) |
| Live display | Statusline command (`scripts/statusline.py`) — configured in your own `settings.json`, since plugins can't ship a statusline |
| Completion summary + history logging | `Stop` hook (`scripts/stop.py`) shows `⏱️ Completed in 12m 3s · estimated 10–20m · ✅ within estimate` and appends to history |
| Review accuracy | `/timer-stats` slash command |

State lives in `~/.claude/task-timer/` (`sessions/*.json` for live state,
`history.jsonl` for the calibration log).

## Install

Requires **Python 3.8+ on PATH**. No third-party dependencies.

In Claude Code:

```
/plugin marketplace add AzeemullahRg/task-time-estimator
/plugin install task-time-estimator@azeem-tools
```

Then run `/timer-setup` once — it adds the live statusline to your
`~/.claude/settings.json` (plugins can't ship a statusline themselves; this
command writes the config for you and asks first if you already have one).

### Local development install

```powershell
git clone https://github.com/AzeemullahRg/task-time-estimator
claude --plugin-dir ./task-time-estimator
```

Or add the statusline manually to `~/.claude/settings.json`:

```json
"statusLine": {
  "type": "command",
  "command": "python \"<absolute-path-to-plugin>/scripts/statusline.py\"",
  "refreshInterval": 1
}
```

## Statusline examples

While working (with an estimate recorded):

```
⏱ 4m 12s · ~13m 48s left · [██░░░░░░░░] 23% · phase: coding · 17 tools · Fable · ctx 25%
```

Idle:

```
✓ last task 12m 3s (est 10–20m) · Fable · ctx 25%
```

## Design notes / honest limitations

- **Estimates start out unreliable.** Claude has no innate sense of
  wall-clock time. The value comes from the calibration loop: after a few
  dozen logged tasks, the injected history grounds estimates in your actual
  numbers. `/timer-stats` shows the hit rate.
- **The progress bar tracks elapsed time against the estimate's upper
  bound**, capped at 99% — it is not a claim about how much work remains.
- **Quick turns are kept quiet.** Turns with fewer than 3 tool calls and
  under 60 s get no completion message, and Claude is told not to estimate
  trivial prompts.
- **A mid-task user message restarts the timer** (each prompt→stop cycle is
  one "task"). Known v0 simplification.
- The `UserPromptSubmit` injection costs roughly 300–400 tokens per prompt.
