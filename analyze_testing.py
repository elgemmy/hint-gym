#!/usr/bin/env python3
"""Follow-up in PLAN.md: a hint against being able to run code. Offline; needs regrade.py on all four runs."""
import json

import stats
from gym import HERE, read_rows

NAMES = ("none", "level1", "level3", "plain")


def solved(row):
    return row["solved"]


def rows_of(run):
    fair = json.loads((HERE / "runs" / run / "regraded.json").read_text())
    return [{**row, "solved": fair[row["key"]]} for row in read_rows(HERE / "runs" / run / "results.jsonl")]


def pick(rows, condition):
    return stats.tally([row for row in rows if row["condition"] == condition], solved)


print("## Testing or a hint? Same 24 problems\n\n| Student | Can run code | " + " | ".join(NAMES) + " |\n|" + "---|" * 6)
pairs = [("DeepSeek V3", "full", "blind"), ("Gemini 3.5 Flash-Lite", "full-gemini", "blind-gemini")]
data = {run: rows_of(run) for _, *runs in pairs for run in runs}
for name, yes, no in pairs:
    for label, run in (("no, one message", no), ("yes, five messages", yes)):
        print(f"| {name} | {label} | " + " | ".join(stats.rate_cell([r for r in data[run] if r["condition"] == c], solved) for c in NAMES) + " |")
print("\n| Student | Testing, no hint | Level 3, no testing | Plain, no testing | Testing against level 3 | Both against testing alone |\n|" + "---|" * 6)
for name, yes, no in pairs:
    y, n = ({c: pick(data[run], c) for c in NAMES} for run in (yes, no))
    cells = [(y["none"], n["none"]), (n["level3"], n["none"]), (n["plain"], n["none"]), (y["none"], n["level3"]), (y["level3"], y["none"])]
    print(f"| {name} | " + " | ".join(stats.difference_cell(stats.difference(a, b)) for a, b in cells) + " |")
