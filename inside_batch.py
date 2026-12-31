"""Runs inside the sandbox: python3 -I inside_batch.py JOB.json. Prints one JSON list, one item per input.

It never sees expected answers, so nothing in the sandbox can reveal them. Grading happens outside.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = 20_000

with open(sys.argv[1], encoding="utf-8") as handle:
    job = json.load(handle)
program = os.path.join(HERE, "program.py")
with open(program, "w", encoding="utf-8") as handle:
    handle.write(job["code"])
results = []
for text in job["inputs"]:
    out_path = os.path.join(HERE, "out")
    with open(out_path, "wb") as out:
        try:
            done = subprocess.run([sys.executable, "-I", os.path.join(HERE, "inside_runner.py"), program, str(job["step_limit"])],
                                  input=text.encode(), stdout=out, stderr=subprocess.PIPE, cwd=HERE, env={}, timeout=job["seconds"])
            status = {0: "ok", 77: "too slow"}.get(done.returncode, "crash")
            error = done.stderr.decode("utf-8", "replace")[-600:]
        except subprocess.TimeoutExpired:
            status, error = "too slow", ""
    with open(out_path, encoding="utf-8", errors="replace") as handle:
        results.append({"status": status, "stdout": handle.read(KEEP), "stderr": error})
    if status != "ok" and job["stop_early"]:
        break
print(json.dumps(results))
