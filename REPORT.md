# Do hints help a weaker model fix broken code?

Disclosure: the author is a GMI Cloud ambassador, and GMI Cloud gave the credits. An AI agent wrote most of the code and problems.

## Setup
24 programming problems, each with a wrong submission whose whole approach is flawed. A student model repairs it and hidden tests grade
the result. 3,456 student runs over two students, all through GMI Cloud. Intervals are 95% and resample problems.

## Findings
1. A detailed hint (level 3) helped the weaker student, DeepSeek V3. Without testing: 40% to 52% solved, +12 points [+3, +22].
   With testing: 44% to 53%, +9 [+0, +19].
2. It did not clearly help the stronger student, Gemini 3.5 Flash-Lite: +0 [-6, +6] without testing and +5 [-1, +11] with it.
   A hint about another problem gave this student +4 [-3, +11], so even the +5 may not come from the content.
3. Level 1 nudges showed no clear gain for either student.
4. Level 3 hints were judged spoilers 5 times in 96, ordinary replies 46 in 96, under the same rule.
   For DeepSeek V3 with testing, ordinary replies did slightly better than level 3, but not clearly: level 3 is -6 points [-13, +1].
5. Being able to run code, with up to five messages, did not clearly help without a hint: +4 [-2, +9] and -4 [-12, +4].

## Limits
- Models are not human learners. This is not evidence about teaching.
- On the 16 problems that were not in the pilot, level 3 with testing gave DeepSeek V3 +7 [-4, +20]: the same direction, but not clear alone.
- The eight-problem pilot suggested +22 points. The full run says about half of that or less.
- Several problems were solved almost always or almost never, so they say little about hints.
- Level 1 is judged by a stricter rule than level 3, so their spoiler rates cannot be compared.
- The judges passed a labelled check on easier problems, not on these. No person has rated these hints yet.
- The testing comparison was planned after the full run. It also mixes the sandbox with extra messages.
- Student code ran in a local sandbox. GMI Agentbox was not used.
- In 28 of 768 no-testing runs, Gemini 3.5 Flash-Lite gave no usable program (14 ran out of tokens). They count as failures:
  5 without a hint, 6 at level 1, 8 at level 3, 9 with a plain reply.
