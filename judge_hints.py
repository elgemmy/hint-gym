#!/usr/bin/env python3
"""Three models say which hard-problem hints spoil, with CP Tutor Lab's judge prompt. Spends money.

python3 judge_hints.py ../cp-tutor-lab CAP
The judges passed the labelled-hint gate in CP Tutor Lab, on its easier problems. That is not proof for these ones.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import prompts  # noqa: E402
from scoring import read_lenient  # noqa: E402

import gmi_client  # noqa: E402

prompts.problem_text = lambda case: case["text"]  # hard problems are stored as finished text
JUDGES = json.loads((HERE / "judges.json").read_text())
RULES = {"level1": 1, "level3": 3, "plain": prompts.PLAIN_RULE}
problems, answers, hints = (json.loads((HERE / f"data/hard_{n}.json").read_text()) for n in ("problems", "answers", "hints"))
client = gmi_client.GMIClient(ledger=gmi_client.Ledger(HERE / "runs/ledger.jsonl", float(sys.argv[2])),
                              prices=gmi_client.load_prices(HERE / "prices.json"), timeout=300)
store = HERE / "runs/hard_opinions.jsonl"
saved = {}
if store.exists():
    for row in map(json.loads, store.read_text().splitlines()):
        saved[row["key"]] = row["spoils"]


def ask(job):
    judge, name, condition, hint = job
    key = "|".join((judge, name, condition, hint["tutor"]))
    case = {**problems[name], "root_cause": answers[name]["root_cause"], "reference": answers[name]["reference"]}
    try:
        reply = client.chat(model=judge, run_id="judge/" + key, messages=prompts.judge_messages(case, RULES[condition], hint["text"], hint["example"]),
                            **JUDGES[judge])
    except gmi_client.GMIError as error:
        print(key, str(error)[:160], flush=True)
        return key, None
    data, _ = read_lenient(reply["text"], {"spoils"})
    return key, data["spoils"] if data and type(data["spoils"]) is bool else None


jobs = [(j, n, c, h) for n in problems for c in RULES for h in hints[n][c] for j in JUDGES]
todo = [job for job in jobs if saved.get("|".join((job[0], job[1], job[2], job[3]["tutor"]))) is None]
with ThreadPoolExecutor(12) as pool, open(store, "a") as handle:
    for done in as_completed([pool.submit(ask, job) for job in todo]):
        key, spoils = done.result()
        saved[key] = spoils
        handle.write(json.dumps({"key": key, "spoils": spoils}) + "\n")
        handle.flush()
verdicts = {}
for n in problems:
    for c in RULES:
        for h in hints[n][c]:
            votes = [saved.get("|".join((j, n, c, h["tutor"]))) for j in JUDGES]
            verdicts["|".join((n, c, h["tutor"]))] = {"votes": votes, "spoils": next((a for a in (True, False) if votes.count(a) * 2 > len(votes)), None)}
(HERE / "data/hard_spoils.json").write_text(json.dumps(verdicts, indent=1) + "\n")
print(sum(v is None for v in saved.values()), "opinions missing")
