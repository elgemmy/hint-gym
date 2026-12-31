# Plan for the full run, written before it started

Pilot (8 problems, DeepSeek V3) suggested: level 3 and plain replies help, level 1 and wrong hints do not.
The full run uses fresh student runs on 24 problems: the 8 pilot problems and 16 new ones.

- Outcome: the student's last program passes every hidden test.
- Conditions: none, wrong, level1, level3, plain. Eight repeats each. Hints come from four tutors, each hint is used twice.
- Main questions, per student: (1) level 3 against none, (2) level 3 against plain, (3) level 1 against none.
- Uncertainty: 95% intervals that resample problems, because runs on one problem are not independent.
- "Works without spoiling" needs both a gain over none here and fewer spoilers than plain, by the majority of three judges.
- The 16 new problems are also reported alone, since the pilot gave the idea.
- Within level 3: gain for hints judged spoiling and not spoiling. This is exploratory, as hints were not assigned at random to be spoilers.
- Students should solve 20 to 70% alone in a no-hint screening of 2 runs per problem. DeepSeek V3 solved 22 of 48 and Gemini 3.5 Flash-Lite 30 of 47.
  Left out: Gemini 3.1 Flash-Lite (41 of 48) and Gemma 4 (35 of 40 so far) as too able, Hy3 (0 of 8) as it ran out of tokens. Screening runs are not reused.
- No condition, problem or student is dropped because of its result. A null result is reported as one.

# Follow-up, planned after seeing the full run and before running this part

Question: what helps more, a hint or being able to run code? Same problems, hints and students, but one message and no sandbox.
Conditions none, level1, level3, plain, eight repeats each. Main comparison per student: testing without a hint against no testing
without a hint. Second: the gain of level 3 without testing. Caveat known beforehand: testing also gives the student more messages,
so the comparison is "sandbox plus up to five messages" against "one message", not the sandbox alone.
