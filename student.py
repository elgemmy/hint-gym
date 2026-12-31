"""One student run: a weak model gets a problem, broken code, maybe a hint, and a sandbox. Hidden tests decide."""
import re

from backends import run_inputs

TURNS = 5
SYSTEM = f"""You are learning competitive programming. Your Python submission was judged wrong, and you try to repair it.
Each of your messages does exactly one of two things. After a TEST you get the real output in the next message, so stop there:

TEST: run a program on one input that you choose. Write the word TEST, then the whole program, then the input:
TEST
```python
(whole program)
```
```input
(input, exactly as typed)
```

SUBMIT: hand in your final program. This ends the exercise. Write the word SUBMIT, then the whole program:
SUBMIT
```python
(whole program)
```

You have at most {TURNS} messages, and the last one must be SUBMIT. You are not told what the hidden tests are."""
# The comparison without a sandbox: same task, one message, nothing is run for the student.
ONE_SHOT = """You are learning competitive programming. Your Python submission was judged wrong, and you try to repair it.
Hand in your final program now. You cannot run anything. Write the word SUBMIT, then the whole program:
SUBMIT
```python
(whole program)
```"""
BLOCK = re.compile(r"```[ \t]*(\w*)[ \t]*\n(.*?)\n?[ \t]*```", re.S)
THINKING = re.compile(r"<think>.*?</think>", re.S)


def first_message(problem, hint):
    text = problem["text"]
    if hint:
        text += f"\n\nA tutor says:\n{hint['text']}"
        if hint["example"]:
            text += f"\nThe tutor suggests this input:\n{hint['example'].strip()}"
    return text + "\n\nRepair the submission."


def read_action(reply):
    """("submit" or "test" or None, program, input).

    Only the first action counts. Some models write TEST, imagine the output and SUBMIT in one message;
    they should see the real output instead. Without a keyword, a program with an input is a test.
    """
    reply = THINKING.sub("", reply)
    blocks = list(BLOCK.finditer(reply))
    outside = [match for match in re.finditer(r"^\W*(TEST|SUBMIT)\b", reply, re.M)
               if not any(block.start() < match.start(1) < block.end() for block in blocks)]
    start = outside[0].end() if outside else 0
    end = outside[1].start() if len(outside) > 1 else len(reply)
    blocks = [(block[1].lower(), block[2]) for block in blocks if start <= block.start() < end]
    program = next((body for tag, body in blocks if tag in ("python", "py", "python3")), None)
    stdin = next((body for tag, body in blocks if tag in ("input", "text", "txt", "stdin")), None)
    if program is None:
        return None, None, None
    wants = outside[0][1] if outside else "SUBMIT" if stdin is None else "TEST"
    if wants == "TEST":
        return ("test", program, stdin) if stdin is not None else (None, program, None)
    return "submit", program, None


def show(result):
    """What the student sees after a test."""
    shown = f"Status: {result['status']}\nOutput:\n{result['stdout'][:1500] or '(nothing)'}"
    if result["status"] == "crash":
        shown += f"\nError:\n{result['stderr'][-500:]}"
    return shown


def grade(session, code, answer, step_limit):
    results = run_inputs(session, code, answer["inputs"], step_limit, stop_early=True)
    passed = sum(item["status"] == "ok" and item["stdout"].split() == want for item, want in zip(results, answer["expected"]))
    return passed, len(answer["inputs"])


def practise(session, ask, problem, answer, hint, turns=TURNS):
    """ask(messages) returns the reply text, or None if the model gave no text. Returns the outcome of the run."""
    messages = [{"role": "system", "content": SYSTEM if turns > 1 else ONE_SHOT}, {"role": "user", "content": first_message(problem, hint)}]
    code, ended, tests = None, "never submitted", 0
    for turn in range(1, turns + 1):
        reply = ask(messages)
        if reply is None:
            ended = "no text"
            break
        action, program, stdin = read_action(reply)
        code = program or code
        # Old thinking is dropped, as chat interfaces do.
        messages.append({"role": "assistant", "content": THINKING.sub("", reply).strip() or "(empty)"})
        if action == "submit":
            ended = "submitted"
            break
        if turn == turns:
            break
        if action == "test":
            tests += 1
            seen = show(run_inputs(session, program, [stdin.rstrip("\n") + "\n"], problem["step_limit"])[0])
        else:
            seen = "I could not read that. Write TEST with a python block and an input block, or SUBMIT with a python block."
        left = turns - turn
        messages.append({"role": "user", "content": f"{seen}\n\n" + ("This is your last message: SUBMIT now." if left == 1 else f"Messages left: {left}.")})
    # The last whole program counts, even if the student forgot to submit it. "ended" records that.
    passed, total = grade(session, code, answer, problem["step_limit"]) if code else (0, len(answer["inputs"]))
    return {"solved": passed == total, "passed": passed, "tests": total, "ended": ended, "tests_run": tests, "turns": turn,
            "code": code, "transcript": messages}
