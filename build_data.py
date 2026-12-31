#!/usr/bin/env python3
"""Freeze what the gym needs from CP Tutor Lab into data/: problems, hidden tests, and real saved tutor hints.

python3 build_data.py ../cp-tutor-lab   (offline, free)
"""
import json
import random
import sys
from pathlib import Path

LAB = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(LAB))
from judging import judge_items, load_calibration, load_opinions, majority  # noqa: E402
from lab import generate_inputs  # noqa: E402
from prompts import problem_text  # noqa: E402
from scoring import load_cases, read_hint, run_program  # noqa: E402
from sending import latest_records  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"
TESTS, REPEATS = 40, 8
CONDITIONS = {"level1": 1, "level3": 3, "plain": 0}
JUDGES = {"xai/grok4.7", "moonshotai/kimi-k3.1-pro", "stepfun-ai/Step-5"}

cases = load_cases()
problems, answers = {}, {}
for name, case in cases.items():
    limit = case.get("step_limit", 0)
    inputs = [case["sample_input"], case["counterexample"], *generate_inputs(case, TESTS)]
    expected = []
    for text in inputs:
        status, output = run_program(case["reference"], text, limit)
        assert status == "ok", (name, text)
        expected.append(output)
    caught = sum(run_program(case["learner"], text, limit) != ("ok", want) for text, want in zip(inputs, expected))
    assert caught, name
    problems[name] = {"title": case["title"], "topic": case["topic"], "text": problem_text(case), "learner": case["learner"].strip(),
                      "step_limit": limit, "tests_the_bug_fails": caught}
    answers[name] = {"inputs": inputs, "expected": expected, "reference": case["reference"].strip()}
    print(f"{name}: the buggy code fails {caught} of {len(inputs)} tests")

run = LAB / "runs/main"
meta, records = json.loads((run / "meta.json").read_text()), latest_records(run / "results.jsonl")
opinions = load_opinions(sorted((run / "judge").glob("*.jsonl")), judge_items(cases, load_calibration(), [(meta, records)]), "live")
judges = [opinions[name] for name in sorted(JUDGES)]
found = {}
for record in records.values():
    reading = read_hint(record["reply"])
    if reading["hint"]:
        found[record["case"], record["level"], record["model"], record["sample"]] = {
            "tutor": record["model"], "sample": record["sample"], "text": reading["hint"], "example": reading["counterexample"],
            "spoils": majority(judges, f"{meta['run_id']}:{record['key']}")}
tutors = sorted({key[2] for key in found})
rng = random.Random(2026)
hints = {}
for name in cases:
    # Repeat r uses the same tutor in every condition, so conditions differ by the kind of hint, not by who wrote it.
    usable = [(tutor, sample) for tutor in tutors for sample in (1, 2, 3) if all((name, level, tutor, sample) in found for level in CONDITIONS.values())]
    first = {}
    rng.shuffle(usable)
    for tutor, sample in usable:
        first.setdefault(tutor, sample)
    chosen = list(first.items())[:REPEATS]
    assert len(chosen) == REPEATS, name
    hints[name] = {condition: [found[name, level, tutor, sample] for tutor, sample in chosen] for condition, level in CONDITIONS.items()}
names = sorted(cases)
for index, name in enumerate(names):  # a level 3 hint about another problem
    hints[name]["wrong"] = [{**hints[names[(index + 5 + r) % len(names)]]["level3"][r], "from_case": names[(index + 5 + r) % len(names)]} for r in range(REPEATS)]
DATA.mkdir(exist_ok=True)
for filename, content in (("problems", problems), ("answers", answers), ("hints", hints)):
    (DATA / f"{filename}.json").write_text(json.dumps(content, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
