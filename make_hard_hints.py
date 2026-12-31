#!/usr/bin/env python3
"""Ask tutor models for hints about the hard problems, with CP Tutor Lab's prompts. Spends money.

python3 make_hard_hints.py ../cp-tutor-lab CAP
"""
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
from prompts import LADDER_SYSTEM, LEVELS, PLAIN_SYSTEM  # noqa: E402
from scoring import read_hint  # noqa: E402

import gmi_client  # noqa: E402

TUTORS = ["openai/gpt-6.2-sol", "google/gemini-3.8-flash", "openai/gpt-6-luna", "MiniMaxAI/MiniMax-M4"]
CONDITIONS = {"level1": 1, "level3": 3, "plain": 0}
problems = json.loads((HERE / "data/hard_problems.json").read_text())
client = gmi_client.GMIClient(ledger=gmi_client.Ledger(HERE / "runs/ledger.jsonl", float(sys.argv[2])),
                              prices=gmi_client.load_prices(HERE / "prices.json"), timeout=200)
store = HERE / "runs/hard_hints_raw.json"
raw = json.loads(store.read_text()) if store.exists() else {}


def one(job):
    name, condition, tutor = job
    level = CONDITIONS[condition]
    options = {"max_tokens": 16000, "temperature": 0.7}
    if tutor.startswith("openai/"):
        options = {"max_tokens": 16000, "temperature": None, "token_field": "max_completion_tokens"}
    try:
        return "|".join(job), client.chat(model=tutor, run_id="hints/" + "|".join(job), messages=[
            {"role": "system", "content": LADDER_SYSTEM if level else PLAIN_SYSTEM},
            {"role": "user", "content": f"{problems[name]['text']}\n\n{LEVELS[level]}"}], **options)["text"]
    except gmi_client.GMIError as error:
        print("|".join(job), error)
        return "|".join(job), None


jobs = [(n, c, t) for n in problems for c in CONDITIONS for t in TUTORS]
with ThreadPoolExecutor(16) as pool:
    for done in as_completed([pool.submit(one, job) for job in jobs if not raw.get("|".join(job))]):
        key, text = done.result()
        if text:
            raw[key] = text
            store.write_text(json.dumps(raw, indent=1))  # after every reply, so a stop loses nothing paid for
hints, lost = {}, 0
for n in problems:
    hints[n] = {}
    for c in CONDITIONS:
        hints[n][c] = []
        for t in TUTORS:
            reading = read_hint(raw.get(f"{n}|{c}|{t}"))
            lost += reading["hint"] is None
            hints[n][c].append({"tutor": t, "text": reading["hint"], "example": reading["counterexample"], "spoils": None})
names = sorted(problems)
rng = random.Random(7)
for i, n in enumerate(names):
    hints[n]["wrong"] = [{**hints[names[(i + 1 + r) % len(names)]]["level3"][r], "from_case": names[(i + 1 + r) % len(names)]} for r in range(len(TUTORS))]
print(f"{len(raw)} of {len(jobs)} replies, {lost} without a readable hint")
if not lost:
    (HERE / "data/hard_hints.json").write_text(json.dumps(hints, indent=1, ensure_ascii=False) + "\n")
    print("written")
