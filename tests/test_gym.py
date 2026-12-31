"""Offline tests. Local sandbox tests need root on Linux. python3 -m unittest discover -s tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gym  # noqa: E402
from backends import Agentbox, Local, SandboxError, run_inputs  # noqa: E402
from student import first_message, practise, read_action  # noqa: E402

PROBLEMS, ANSWERS, HINTS = (gym.load(name) for name in ("problems", "answers", "hints"))


def submit(code):
    return f"SUBMIT\n```python\n{code}\n```"


class Actions(unittest.TestCase):
    def test_reads_test_and_submit(self):
        self.assertEqual(read_action("TEST\n```python\nprint(1)\n```\n```input\n3 4\n```"), ("test", "print(1)", "3 4"))
        self.assertEqual(read_action("Done.\n**SUBMIT**\n```python\nprint(1)\n```")[0], "submit")
        self.assertEqual(read_action("<think>SUBMIT ```python\nbad\n```</think>nothing"), (None, None, None))
        self.assertEqual(read_action("TEST\n```python\nx\n```")[0], None)

    def test_keyword_inside_code_does_not_count(self):
        self.assertEqual(read_action("TEST\n```python\nSUBMIT = 1\n```\n```input\n1\n```")[0], "test")


    def test_first_action_wins(self):
        both = "TEST\n```python\na\n```\n```input\n1\n```\nIt prints 2.\nSUBMIT\n```python\nb\n```"
        self.assertEqual(read_action(both), ("test", "a", "1"))
        self.assertEqual(read_action("```python\na\n```\nSUBMIT\n```python\nb\n```"), ("submit", "b", None))


class Data(unittest.TestCase):
    def test_nothing_secret_in_the_prompt(self):
        for name, problem in PROBLEMS.items():
            text = first_message(problem, None)
            self.assertNotIn(ANSWERS[name]["reference"], text)
            self.assertIn(problem["learner"], text)

    def test_hints_are_paired_by_tutor_and_wrong_hints_are_foreign(self):
        for name, sets in HINTS.items():
            for one, three, plain, wrong in zip(sets["level1"], sets["level3"], sets["plain"], sets["wrong"]):
                self.assertEqual(one["tutor"], three["tutor"])
                self.assertEqual(one["tutor"], plain["tutor"])
                self.assertNotEqual(wrong["from_case"], name)


class LocalSandbox(unittest.TestCase):
    def test_isolation(self):
        code = ("import os,socket\nprint(os.getuid(), bool(os.listdir('/home')), sorted(os.environ))\n"
                "try:\n    socket.create_connection(('1.1.1.1', 443), 2); print('NET')\nexcept OSError: print('offline')")
        with Local() as box:
            out = run_inputs(box, code, [""])[0]["stdout"]
        self.assertIn("65534 False", out)
        self.assertIn("offline", out)
        self.assertNotIn("GMI", out)

    def test_crash_and_step_limit(self):
        with Local() as box:
            self.assertEqual(run_inputs(box, "1/0", [""])[0]["status"], "crash")
            self.assertEqual(run_inputs(box, "while True:\n    pass", [""], step_limit=1000)[0]["status"], "too slow")

    def test_full_run(self):
        case = "lamp_inspection"
        seen = []
        replies = iter([f"TEST\n```python\n{PROBLEMS[case]['learner']}\n```\n```input\n1 1 1\n```", submit(ANSWERS[case]["reference"])])

        def ask(messages):
            seen.append(json.loads(json.dumps(messages)))
            return next(replies)
        with Local() as box:
            result = practise(box, ask, PROBLEMS[case], ANSWERS[case], HINTS[case]["level3"][0])
        self.assertTrue(result["solved"])
        self.assertEqual((result["turns"], result["tests_run"], result["ended"]), (2, 1, "submitted"))
        self.assertIn("Output:\n0", seen[1][-1]["content"])
        self.assertIn("A tutor says", seen[0][1]["content"])

    def test_bug_is_not_solved_and_silence_is_recorded(self):
        case = "lamp_inspection"
        with Local() as box:
            self.assertFalse(practise(box, lambda _: submit(PROBLEMS[case]["learner"]), PROBLEMS[case], ANSWERS[case], None)["solved"])
            silent = practise(box, lambda _: None, PROBLEMS[case], ANSWERS[case], None)
        self.assertEqual((silent["solved"], silent["ended"]), (False, "no text"))


class FakeBox:
    """Acts like an agentbox_sdk Sandbox, but runs commands in a local folder."""
    def __init__(self, root):
        self.root, self.deleted, self.fail = root, False, False

    def wait_until_running(self, **_):
        if self.fail:
            raise SandboxError("no")

    def execute(self, command, wait=True):
        import subprocess
        done = subprocess.run(command.replace("/tmp/gym", str(self.root)), shell=True, capture_output=True, text=True)
        self.result = SimpleNamespace(id="e", status="succeeded", exit_code=done.returncode, data={"stderr": done.stderr})
        return SimpleNamespace(id="e", status="running", exit_code=None, data={}) if not wait else self.result

    def get_execution(self, _):
        return self.result

    def upload_file(self, path, file):
        Path(path.replace("/tmp/gym", str(self.root))).write_bytes(file)

    def download_file(self, path):
        return SimpleNamespace(content=Path(path.replace("/tmp/gym", str(self.root))).read_bytes())

    def delete(self):
        self.deleted = True


class AgentboxAdapter(unittest.TestCase):
    def test_same_answers_and_always_deleted(self):
        with tempfile.TemporaryDirectory() as root:
            box = FakeBox(Path(root))
            launches = []
            agent = SimpleNamespace(launch=lambda **options: launches.append(options) or box)
            with Agentbox(agent, "label", "gmi.sandbox.small") as session:
                self.assertEqual(run_inputs(session, "print(int(input()) + 1)", ["4\n"])[0]["stdout"], "5\n")
            self.assertTrue(box.deleted)
            self.assertEqual(launches[0]["timeout_seconds"], 900)
            box.deleted, box.fail = False, True
            with self.assertRaises(SandboxError):
                Agentbox(agent, "label", "gmi.sandbox.small").__enter__()
            self.assertTrue(box.deleted)


if __name__ == "__main__":
    unittest.main()
