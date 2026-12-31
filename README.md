# Hint Gym

Do a tutor's hints help a weaker model repair broken code, or do only the hints that give the answer away help?

A "student" model gets a problem, a wrong submission and one of five conditions: no hint, a hint about another problem
(`wrong`), a level 1 hint, a level 3 hint, or an ordinary tutor reply (`plain`). It can test programs in a sandbox and has
five messages. Hidden tests then grade its last program. The tests never enter the sandbox with their answers.

A model is not a human student. Results say what helps a weak model fix code, nothing more.

![A small robot lifts a knot of cables while a rubber duck coaches](assets/gym.webp)

## Can your hint beat no hint at all?

Pick a problem, write one hint, and let a weak model try eight times with it.

```
python3 unpack.py                       # free: puts our saved runs into runs/
python3 try_hint.py                     # free: the problems, and how often the student solved them
python3 try_hint.py badge_codes         # free: read one problem and its wrong solution
export GMI_API_KEY=...
sudo -E python3 try_hint.py badge_codes --hint "Try 5, 4 and 3 by hand." --live
```

Two of our own tries, eight runs each:

| Problem | Hint | Solved with it | No hint, saved | AI hint, level 3, saved |
|---|---|---|---|---|
| badge_codes | Try the badges 5, 4 and 3 by hand. Which pair wins, and why did your loop throw one of them away? Think about which bits each badge can control. | 4/8 | 2/8 | 8/8 |
| two_couriers | Quack. Believe in yourself and check every line slowly. | 5/8 | 3/8 | 8/8 |

![Two identical ducks throw dice, one wins a trophy](assets/luck.webp)

The second hint says nothing, and it "won" by two as well. That is what luck looks like with eight runs. Use `--runs 32` before you believe a small gap.

A try of eight runs cost 3 to 5 cents here. Python 3.11 or newer, nothing to install. The student's code runs in a sandbox that needs Linux and root
(`unshare` and `setpriv`, both in util-linux). On other systems the free commands still work.

## Commands

    python3 -m unittest discover -s tests   # offline, needs root on Linux for the local sandbox
    python3 gym.py check                    # offline: references pass, buggy submissions fail
    python3 build_hard.py                   # offline: rebuild the hard problems and check them by brute force
    python3 gym.py run ... --cap 3          # dry run; add --live to spend money
    python3 gym.py report RUN --by-case

## Results

`REPORT.md` is the summary, `RESULTS.md` and `RESULTS-testing.md` hold the full tables, `PLAN.md` was written before each run.
To rebuild the tables for free: `python3 unpack.py`, then `python3 analyze.py full full-gemini` and `python3 analyze_testing.py`.
`python3 regrade.py full` runs the failed programs again, if you do not trust our verdicts. It needs the sandbox and several minutes.

## Data

- `data/problems.json`, `answers.json`, `hints.json`: 24 one-line bugs and saved hints, frozen from CP Tutor Lab by `build_data.py`.
- `data/hard_*.json`: 24 problems where the whole approach is wrong (`build_hard.py`, `hard_cases_more.py`), each checked by brute
  force. Hints by four tutor models (`make_hard_hints.py`), rated for spoiling by three judges (`judge_hints.py`).
- In every condition, repeat r of a problem uses the same tutor model, so conditions differ by the kind of hint. The exception is
  `wrong`, whose hint comes from another problem.

## Sandboxes

`--backend local` runs code without network as user nobody. `--backend agentbox` uses one GMI Agentbox sandbox per student run.
The Agentbox adapter has only been tested against a stand-in, never against the real service.

## Licence and disclosure

MIT. The author is a GMI Cloud ambassador, and GMI Cloud gave the credits for the experiment. An AI agent wrote most of the code.
