#!/usr/bin/env python3
"""Can YOUR hint help a weak model more than no hint at all?

    python3 try_hint.py                                 list the problems and how often the student solved them
    python3 try_hint.py badge_codes                     read one problem and its wrong solution
    sudo -E python3 try_hint.py badge_codes --hint "..." --live     let the student try 8 times with your hint

The first two are offline and free. The last one needs GMI_API_KEY and root on Linux for the sandbox, and costs a few cents.
Run python3 unpack.py once before, so that the saved runs are there to compare with.
"""
import argparse
import json
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor

import gmi_client
from backends import Local, SandboxError
from gym import HERE, load, read_rows
from student import practise

STUDENT = "deepseek-ai/DeepSeek-V3-0324"


def saved():
    """{case: {condition: (solved, runs)}} for the student, from the published run."""
    folder = HERE / "runs/full"
    if not (folder / "regraded.json").exists():
        sys.exit("No saved runs. Run this first: python3 unpack.py")
    fair, table = json.loads((folder / "regraded.json").read_text()), {}
    for row in read_rows(folder / "results.jsonl"):
        if row["model"] == STUDENT:
            good, total = table.setdefault(row["case"], {}).get(row["condition"], (0, 0))
            table[row["case"]][row["condition"]] = (good + fair[row["key"]], total + 1)
    return table


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("problem", nargs="?")
    parser.add_argument("--hint")
    parser.add_argument("--runs", type=int, choices=range(1, 33), default=8)
    parser.add_argument("--cap", type=float, default=0.5, help="hard stop in dollars for everything booked in runs/try-ledger.jsonl")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args(argv)
    problems, table = load("hard_problems"), saved()
    if not args.problem:
        print(f"{'problem':<16} no hint  AI hint (level 3)")
        for case, row in sorted(table.items(), key=lambda item: item[1]["none"][0] - item[1]["level3"][0]):
            print(f"{case:<16} {'%d/%d' % row['none']:>7}  {'%d/%d' % row['level3']:>7}")
        print("\nThe ones at the top leave the most room for a good hint.")
        return 0
    if args.problem not in problems:
        parser.error("no such problem. Run without arguments for the list")
    problem = problems[args.problem]
    if not args.hint:
        print(problem["text"])
        print('\nWrite a hint that does not give the method away, then add --hint "..." --live')
        return 0
    if not args.live:
        print(f"Dry run: {args.runs} student runs on {args.problem} under a cap of ${args.cap}. Add --live to spend money.")
        return 0
    ledger = gmi_client.Ledger(HERE / "runs/try-ledger.jsonl", args.cap)
    before = ledger.spent()
    try:
        client = gmi_client.GMIClient(ledger=ledger, prices=gmi_client.load_prices(HERE / "prices.json"), timeout=240)
    except gmi_client.GMIError as error:
        sys.exit(f"error: {error}")
    answer = load("hard_answers")[args.problem]

    def ask(messages):
        try:
            return client.chat(model=STUDENT, messages=messages, max_tokens=6000, temperature=0.7, run_id=f"try/{uuid.uuid4().hex[:8]}")["text"]
        except gmi_client.GMIError as error:
            if not error.details:
                raise
            return None

    def one(_):
        try:
            with Local() as box:
                return practise(box, ask, problem, answer, {"text": args.hint, "example": None}, 5)["solved"]
        except (gmi_client.GMIError, SandboxError) as error:
            return str(error)[:200]

    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(one, range(args.runs)))
    done = [result for result in results if isinstance(result, bool)]
    for problem_text in {result for result in results if isinstance(result, str)}:
        print("problem:", problem_text)
    if not done:
        return 1
    row = table[args.problem]
    print(f"your hint          {sum(done)}/{len(done)}\nno hint            {'%d/%d' % row['none']}  (saved)\n"
          f"AI hint, level 3   {'%d/%d' % row['level3']}  (saved)\nplain AI reply     {'%d/%d' % row['plain']}  (saved)")
    print(f"\nBooked ${ledger.spent() - before:.4f}. Eight runs are few: a gap of two or three can be luck.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
