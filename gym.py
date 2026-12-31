#!/usr/bin/env python3
"""Hint Gym: do a tutor's hints help a weaker model repair the code?

check   offline: every reference passes and every buggy submission fails in the sandbox
run     sends requests and spends money, only with --live
report  tables for one run
"""
import argparse
import collections
import json
import os
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gmi_client
import stats
from backends import Agentbox, Local, SandboxError
from student import TURNS, grade, practise

HERE = Path(__file__).resolve().parent
CONDITIONS = ("none", "wrong", "level1", "level3", "plain")
GIVE_UP = 4


def load(name):
    return json.loads((HERE / "data" / f"{name}.json").read_text(encoding="utf-8"))


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def agentbox_factory(slug, size):
    from agentbox_sdk import AgentBoxClient  # reads GMI_AGENTBOX_API_KEY
    agent = AgentBoxClient().agents.get(slug)
    return lambda label: Agentbox(agent, label, size)


def cmd_check(args):
    problems, answers = load("problems"), load("answers")

    def one(name):
        with Local() as box:
            limit = problems[name]["step_limit"]
            good, total = grade(box, answers[name]["reference"], answers[name], limit)
            bad, _ = grade(box, problems[name]["learner"], answers[name], limit)
        return name, good == total and bad < total, good, bad, total
    with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
        rows = list(pool.map(one, problems))
    for name, fine, good, bad, total in rows:
        print(f"{'ok ' if fine else 'BAD'} {name}: reference {good}/{total}, buggy {bad}/{total}")
    return 0 if all(row[1] for row in rows) else 1


def cmd_run(args):
    problems, answers, hints = load(args.set + "problems"), load(args.set + "answers"), load(args.set + "hints")
    prices = gmi_client.load_prices(HERE / "prices.json")
    folder = HERE / "runs" / args.run_id
    path = folder / "results.jsonl"
    done = {row["key"] for row in read_rows(path)}
    cases = args.cases or list(problems)
    jobs = [(model, case, condition, repeat) for repeat in range(1, args.repeats + 1) for case in cases
            for condition in args.conditions for model in args.models]
    jobs = [job for job in jobs if "|".join(map(str, job)) not in done]
    print(f"{len(jobs)} runs to do, {len(done)} saved. Backend {args.backend}. Cap ${args.cap}.")
    if not args.live:
        print("Dry run: add --live to spend money.")
        return 0
    ledger = gmi_client.Ledger(HERE / "runs/ledger.jsonl", args.cap)
    ledger_before = ledger.spent()
    client = gmi_client.GMIClient(ledger=ledger, prices=prices, timeout=240, max_attempts=4)
    make_box = (lambda label: Local()) if args.backend == "local" else agentbox_factory(args.agent, args.size)
    folder.mkdir(parents=True, exist_ok=True)
    lock, stop, in_a_row, problems_seen = threading.Lock(), threading.Event(), collections.Counter(), []

    def work(job):
        model, case, condition, repeat = job
        if stop.is_set() or in_a_row[model] >= GIVE_UP:
            return
        key, calls = "|".join(map(str, job)), []
        hint = None if condition == "none" else hints[case][condition][(repeat - 1) % len(hints[case][condition])]

        def ask(messages):
            try:
                reply = client.chat(model=model, messages=messages, max_tokens=args.max_tokens, temperature=0.7, run_id=f"{args.run_id}/{key}/{uuid.uuid4().hex[:6]}")
            except gmi_client.GMIError as error:
                if not error.details:
                    raise
                reply = error.details
            calls.append({name: reply.get(name) for name in ("prompt_tokens", "completion_tokens", "cost_usd_estimate", "finish_reason", "model_returned", "latency_s")})
            text = reply.get("text")
            return text if isinstance(text, str) and text.strip() else None
        try:
            box = make_box(key[:200])
            with box:
                outcome = practise(box, ask, problems[case], answers[case], hint, args.turns)
        except gmi_client.BudgetExceeded as error:
            stop.set()
            problems_seen.append(str(error))
            return
        except (gmi_client.GMIError, SandboxError) as error:
            with lock:
                in_a_row[model] += 1
                problems_seen.append(f"{key}: {str(error)[:200]}")
            return  # not saved, so the next run tries again
        row = {"key": key, "model": model, "case": case, "condition": condition, "level": condition, "sample": repeat, "backend": args.backend, "turns_allowed": args.turns,
               "tutor": hint and hint["tutor"], "hint_spoils": hint and hint["spoils"], **outcome, "calls": calls,
               "cost_usd": sum(call["cost_usd_estimate"] or 0 for call in calls), "sandbox_seconds": round(box.seconds_billed, 1)}
        with lock:
            in_a_row[model] = 0
            with open(path, "a", encoding="utf-8") as handle:
                handle.write(json.dumps(row) + "\n")
    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(work, jobs))
    print(f"Booked ${ledger.spent() - ledger_before:.4f} now, ${ledger.spent():.4f} for this project in total.")
    for line in problems_seen[:15]:
        print("problem:", line)
    return 1 if problems_seen else 0


def cmd_report(args):
    rows = read_rows(HERE / "runs" / args.run_id / "results.jsonl")
    models = list(dict.fromkeys(row["model"] for row in rows))
    conditions = [name for name in CONDITIONS if any(row["condition"] == name for row in rows)]

    def pick(model, condition):
        return [row for row in rows if row["model"] == model and row["condition"] == condition]
    def solved(row):
        return row["solved"]
    print("### Runs in which the student's program passed every hidden test\n")
    print("| Student | " + " | ".join(conditions) + " |\n|" + "---|" * (len(conditions) + 1))
    for model in models:
        print(f"| {model} | " + " | ".join(stats.rate_cell(pick(model, name), solved) or "no data" for name in conditions) + " |")
    if "none" in conditions and len(conditions) > 1:
        print("\n### Change against no hint, in points\n")
        print("| Student | " + " | ".join(conditions[1:]) + " |\n|" + "---|" * len(conditions))
        for model in models:
            base = stats.tally(pick(model, "none"), solved)
            print(f"| {model} | " + " | ".join(stats.difference_cell(stats.difference(stats.tally(pick(model, name), solved), base)) for name in conditions[1:]) + " |")
    print("\n### How the runs went\n")
    print("| Student | Runs | Turns, mean | Tests run, mean | Submitted | No text | Tokens out, mean | Cost per run |\n|" + "---|" * 8)
    for model in models:
        mine = [row for row in rows if row["model"] == model]
        n = len(mine)
        print(f"| {model} | {n} | {sum(r['turns'] for r in mine) / n:.1f} | {sum(r['tests_run'] for r in mine) / n:.1f} | "
              f"{stats.rate(sum(r['ended'] == 'submitted' for r in mine), n)} | {stats.rate(sum(r['ended'] == 'no text' for r in mine), n)} | "
              f"{sum(c['completion_tokens'] or 0 for r in mine for c in r['calls']) / n:.0f} | ${sum(r['cost_usd'] for r in mine) / n:.4f} |")
    if args.by_case:
        print("\n### Solved without a hint, by problem\n")
        for case in dict.fromkeys(row["case"] for row in rows):
            print(f"- {case}: " + ", ".join(f"{m.split('/')[-1]} {sum(r['solved'] for r in rs)}/{len(rs)}" for m in models
                                            if (rs := [r for r in pick(m, 'none') if r['case'] == case])))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check").set_defaults(go=cmd_check)
    run = commands.add_parser("run")
    run.add_argument("--run-id", required=True)
    run.add_argument("--models", nargs="+", required=True)
    run.add_argument("--cases", nargs="+")
    run.add_argument("--conditions", nargs="+", choices=CONDITIONS, default=list(CONDITIONS))
    run.add_argument("--repeats", type=int, choices=range(1, 17), default=1)
    run.add_argument("--max-tokens", type=int, default=6000)
    run.add_argument("--cap", type=float, required=True, help="hard stop in dollars for the whole project ledger")
    run.add_argument("--workers", type=int, default=8)
    run.add_argument("--backend", choices=("local", "agentbox"), default="local")
    run.add_argument("--agent", help="slug of the Agentbox agent")
    run.add_argument("--size", default="gmi.sandbox.small")
    run.add_argument("--turns", type=int, default=TURNS, help="1 means the student cannot test anything")
    run.add_argument("--set", choices=("", "hard_"), default="")
    run.add_argument("--live", action="store_true")
    run.set_defaults(go=cmd_run)
    report = commands.add_parser("report")
    report.add_argument("run_id")
    report.add_argument("--by-case", action="store_true")
    report.set_defaults(go=cmd_report)
    args = parser.parse_args(argv)
    return args.go(args)


if __name__ == "__main__":
    sys.exit(main())
