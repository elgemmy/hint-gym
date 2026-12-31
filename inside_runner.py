"""Child process: python -I inside_runner.py PROGRAM STEP_LIMIT. Limits itself, then runs a program from cases/.

PROGRAM is written by a model, so this only ever runs inside a sandbox (see backends.py).
STEP_LIMIT 0 means no counting. Otherwise executed lines are counted, which does not depend on machine speed.
"""
import os
import resource
import sys

STEP_LIMIT_EXIT = 77


def limit(kind, amount):
    try:
        resource.setrlimit(kind, (amount, amount))
    except (ValueError, OSError):
        pass  # some systems refuse a limit (macOS and RLIMIT_AS); the parent's timeout still applies


def count_lines(frame, event, arg):
    global steps_left
    if event == "line":
        steps_left -= 1
        if steps_left < 0:
            os._exit(STEP_LIMIT_EXIT)
    return count_lines


if __name__ == "__main__":
    limit(resource.RLIMIT_CPU, 10)
    limit(resource.RLIMIT_AS, 1 << 30)
    limit(resource.RLIMIT_FSIZE, 1 << 20)  # also caps stdout, which the parent sends to a file
    limit(resource.RLIMIT_CORE, 0)
    with open(sys.argv[1], encoding="utf-8") as handle:
        code = compile(handle.read(), "program", "exec")
    steps_left = int(sys.argv[2])
    if steps_left:
        sys.settrace(count_lines)
    exec(code, {"__name__": "__main__"})
