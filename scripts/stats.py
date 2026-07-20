"""Print task history and estimate-accuracy stats (used by /timer-stats)."""
import datetime
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fmt_duration, load_history, utf8_stdout


def main():
    utf8_stdout()
    history = load_history()
    if not history:
        print("No tasks logged yet.")
        return

    substantive = [r for r in history if r.get("tool_calls", 0) >= 3]
    estimated = [r for r in substantive if r.get("estimate")]

    print(f"Tasks logged: {len(history)} total, {len(substantive)} substantive (3+ tools)")
    if substantive:
        durations = [r["duration_s"] for r in substantive]
        print(
            f"Duration: median {fmt_duration(statistics.median(durations))}, "
            f"mean {fmt_duration(statistics.mean(durations))}, "
            f"max {fmt_duration(max(durations))}"
        )
    if estimated:
        within = over = under = 0
        errors = []
        for r in estimated:
            lo = r["estimate"]["min_minutes"] * 60
            hi = r["estimate"]["max_minutes"] * 60
            d = r["duration_s"]
            if d < lo:
                under += 1
                errors.append(lo - d)
            elif d <= hi:
                within += 1
                errors.append(0)
            else:
                over += 1
                errors.append(d - hi)
        pct = round(100 * within / len(estimated))
        print(
            f"Estimates: {len(estimated)} recorded · {pct}% within range "
            f"({under} under, {over} over) · mean miss {fmt_duration(statistics.mean(errors))}"
        )

    print("\nRecent tasks:")
    for r in history[-15:]:
        when = datetime.datetime.fromtimestamp(r["ts"]).strftime("%m-%d %H:%M")
        snippet = (r.get("prompt") or "").replace("\n", " ")[:55]
        est = r.get("estimate")
        est_txt = (
            f"  est {est['min_minutes']:g}-{est['max_minutes']:g}m" if est else ""
        )
        print(
            f"  {when}  {fmt_duration(r['duration_s']):>8}  "
            f"{r.get('tool_calls', 0):>3} tools{est_txt}  \"{snippet}\""
        )


if __name__ == "__main__":
    main()
