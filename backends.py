"""Two places to run a student's code. Both take files plus one command and give back what it printed.

local     a throwaway process without network, as user "nobody", with home folders hidden. Needs root on Linux.
agentbox  one fresh GMI Agentbox sandbox per student run, deleted afterwards.
"""
import json
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
INSIDE = ("inside_batch.py", "inside_runner.py")
SECONDS = 12  # wall clock per input


class SandboxError(RuntimeError):
    """The sandbox failed, not the student. Such a run is thrown away and tried again."""


def run_inputs(session, code, inputs, step_limit=0, stop_early=False):
    job = {"code": code, "inputs": inputs, "step_limit": step_limit, "seconds": SECONDS, "stop_early": stop_early}
    raw = session.batch(json.dumps(job), limit=SECONDS * len(inputs) + 30)
    try:
        return json.loads(raw)
    except ValueError:
        raise SandboxError(f"unreadable sandbox output: {raw[:200]!r}") from None


class Local:
    name = "local"
    WRAP = ("mount -t tmpfs none /home && mount -t tmpfs none /root && "
            "exec setpriv --reuid 65534 --regid 65534 --clear-groups --no-new-privs python3 -I \"$1/inside_batch.py\" \"$1/job.json\"")

    def __enter__(self):
        self.folder = Path(tempfile.mkdtemp(prefix="gym-"))
        for name in INSIDE:
            shutil.copy(HERE / name, self.folder)
        self.folder.chmod(0o777)
        return self

    def __exit__(self, *_):
        shutil.rmtree(self.folder, ignore_errors=True)

    def batch(self, job, limit):
        (self.folder / "job.json").write_text(job, encoding="utf-8")
        try:
            done = subprocess.run(["unshare", "-n", "-m", "-p", "-f", "sh", "-c", self.WRAP, "sh", str(self.folder)],
                                  capture_output=True, text=True, timeout=limit, cwd="/", env={"PATH": "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"})
        except subprocess.TimeoutExpired:
            raise SandboxError("local sandbox timed out") from None
        if done.returncode:
            raise SandboxError(done.stderr[-300:])
        return done.stdout

    seconds_billed = 0


class Agentbox:
    """agent is an agentbox_sdk Agent whose image has python3."""
    name = "agentbox"

    def __init__(self, agent, label, instance_type, lifetime=900):
        self.agent, self.label, self.instance_type, self.lifetime = agent, label, instance_type, lifetime
        self.seconds_billed = 0
        self.folder = "/tmp/gym"

    def __enter__(self):
        self.started = time.monotonic()
        self.box = self.agent.launch(instance_type=self.instance_type,
                                     metadata={"project": "hint-gym", "run": self.label}, timeout_seconds=self.lifetime)
        try:
            self.box.wait_until_running(timeout=120, poll_interval=1.0)
            self.box.execute(f"mkdir -p {self.folder}")
            for name in INSIDE:
                self.box.upload_file(path=f"{self.folder}/{name}", file=(HERE / name).read_bytes())
        except BaseException:
            self.box.delete()
            raise
        return self

    def __exit__(self, *_):
        self.box.delete()
        self.seconds_billed = time.monotonic() - self.started

    def batch(self, job, limit):
        name = f"{self.folder}/job-{uuid.uuid4().hex}.json"
        self.box.upload_file(path=name, file=job.encode())
        done = self.box.execute(f"python3 -I {self.folder}/inside_batch.py {name} > {name}.out", wait=False)
        deadline = time.monotonic() + limit
        while done.status in ("pending", "running", "cancelling"):
            if time.monotonic() > deadline:
                raise SandboxError("sandbox command timed out")
            time.sleep(0.5)
            done = self.box.get_execution(done.id)
        if done.exit_code:
            raise SandboxError(f"exit {done.exit_code}: {str(done.data.get('stderr'))[-300:]}")
        content = self.box.download_file(path=f"{name}.out").content
        return content.decode("utf-8", "replace") if isinstance(content, bytes) else content
