#!/usr/bin/env python3
"""Grade the failed final programs again, a few at a time, so a busy computer cannot fail a program by the clock.

A pass stays a pass. A program that finishes with a wrong answer is a real failure, so its check stops there.

python3 regrade.py RUN...   writes runs/RUN/regraded.json   (offline, free)
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from backends import Local, run_inputs
from gym import HERE, load, read_rows

answers = load("hard_answers")


def one(program):
    case, code = program
    pairs = list(zip(answers[case]["inputs"], answers[case]["expected"]))
    with Local() as box:
        for start in range(0, len(pairs), 15):
            part = pairs[start:start + 15]
            results = run_inputs(box, code, [text for text, _ in part], 0, stop_early=True)
            if len(results) < len(part) or any(r["status"] != "ok" or r["stdout"].split() != want for r, (_, want) in zip(results, part)):
                return program, False
    return program, True


for run in sys.argv[1:]:
    rows = read_rows(HERE / "runs" / run / "results.jsonl")
    programs = {(row["case"], row["code"]): None for row in rows if row["code"] and not row["solved"]}
    with ThreadPoolExecutor(3) as pool:
        verdicts = dict(pool.map(one, programs))
    result = {row["key"]: row["solved"] or bool(row["code"]) and verdicts[row["case"], row["code"]] for row in rows}
    changed = [row["key"] for row in rows if row["solved"] != result[row["key"]]]
    (HERE / "runs" / run / "regraded.json").write_text(json.dumps(result))
    print(f"{run}: {len(rows)} runs, {len(programs)} different failed programs, {len(changed)} verdicts changed", *changed[:20], sep="\n  ")
