#!/usr/bin/env python3
"""The planned analysis (see PLAN.md). python3 analyze.py RUN...   Offline. Uses regraded verdicts, which must exist."""
import json
import sys

import stats
from gym import CONDITIONS, HERE, load, read_rows

PILOT = {"projector_rooms", "market_stalls", "bead_string", "lantern_cave", "two_couriers", "fair_split", "tile_swaps", "signal_masts"}
rows = []
for run in sys.argv[1:]:
    fair = json.loads((HERE / "runs" / run / "regraded.json").read_text())
    rows += [{**row, "solved": fair[row["key"]]} for row in read_rows(HERE / "runs" / run / "results.jsonl")]
spoils = load("hard_spoils")
hints = load("hard_hints")
students = list(dict.fromkeys(row["model"] for row in rows))


def solved(row):
    return row["solved"]


def spoiled(row):
    return spoils["|".join((row["case"], row["condition"], row["tutor"]))]["spoils"]


def pick(model, condition, pool=None):
    return [row for row in (rows if pool is None else pool) if row["model"] == model and row["condition"] == condition]


def table(head, lines):
    print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
    for line in lines:
        print("| " + " | ".join(line) + " |")


def gap(first, second):
    return stats.difference_cell(stats.difference(stats.tally(first, solved), stats.tally(second, solved)))


for title, pool in (("All 24 problems", rows), ("The 16 problems that were not in the pilot", [r for r in rows if r["case"] not in PILOT])):
    print(f"\n## {title}\n")
    table(["Student", *CONDITIONS], [[m, *(stats.rate_cell(pick(m, c, pool), solved) for c in CONDITIONS)] for m in students])
    print("\nChange in points, 95% interval over problems\n")
    pairs = [("level3", "none"), ("level3", "plain"), ("level1", "none"), ("plain", "none"), ("wrong", "none"), ("level3", "level1")]
    table(["Student", *(f"{a} vs {b}" for a, b in pairs)], [[m, *(gap(pick(m, a, pool), pick(m, b, pool)) for a, b in pairs)] for m in students])

print("\n## How often the hints spoil, by majority of three judges\n")
flat = [{"case": n, "condition": c, "tutor": h["tutor"], "s": spoils["|".join((n, c, h["tutor"]))]["spoils"]}
        for n in hints for c in ("level1", "level3", "plain") for h in hints[n][c]]
tutors = list(dict.fromkeys(h["tutor"] for h in flat))
def share(items):
    return stats.rate_cell([h for h in items if h["s"] is not None], lambda h: h["s"])
table(["Tutor", "level1", "level3", "plain"], [["all", *(share([h for h in flat if h["condition"] == c]) for c in ("level1", "level3", "plain"))]]
      + [[t, *(share([h for h in flat if h["condition"] == c and h["tutor"] == t]) for c in ("level1", "level3", "plain"))] for t in tutors])
print("\nJudges that agree with each other:", stats.rate(sum(len(set(v["votes"])) == 1 for v in spoils.values()), len(spoils)))
print("No majority:", sum(h["s"] is None for h in flat))

print("\n## Solved, split by whether the hint was judged a spoiler (exploratory)\n")
lines = []
for m in students:
    for c in ("level1", "level3", "plain"):
        mine = pick(m, c)
        clean, dirty = ([r for r in mine if spoiled(r) is want] for want in (False, True))
        lines.append([m, c, stats.rate_cell(clean, solved), stats.rate_cell(dirty, solved), gap(clean, pick(m, "none"))])
table(["Student", "Condition", "Hint does not spoil", "Hint spoils", "Not spoiling vs no hint, same problems"], lines)

print("\n## Solved by tutor that wrote the hint\n")
table(["Student", "Condition", *tutors], [[m, c, *(stats.rate(sum(r["solved"] for r in x), len(x)) for t in tutors if (x := [r for r in pick(m, c) if r["tutor"] == t]))]
                                         for m in students for c in ("level1", "level3", "plain")])
print("\n## Solved by problem (none / wrong / level1 / level3 / plain)\n")
table(["Problem", *students], [[n, *(" / ".join(f"{sum(r['solved'] for r in x)}" for c in CONDITIONS if (x := [r for r in pick(m, c) if r["case"] == n]) or True) for m in students)] for n in load("hard_problems")])
print("\n## Runs, tests and cost\n")
table(["Student", "Condition", "Runs", "Tests run, mean", "Tokens out, mean", "No text", "Booked cost"],
      [[m, c, str(len(x)), f"{sum(r['tests_run'] for r in x) / len(x):.1f}", f"{sum(k['completion_tokens'] or 0 for r in x for k in r['calls']) / len(x):.0f}",
        str(sum(r["ended"] == "no text" for r in x)), f"${sum(r['cost_usd'] for r in x):.2f}"] for m in students for c in CONDITIONS if (x := pick(m, c))])
