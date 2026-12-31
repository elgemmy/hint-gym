
## All 24 problems

| Student | none | wrong | level1 | level3 | plain |
|---|---|---|---|---|---|
| deepseek-ai/DeepSeek-V3-0324 | 84/192 (44%) [29, 60] | 87/192 (45%) [31, 61] | 88/192 (46%) [30, 63] | 101/192 (53%) [36, 69] | 112/192 (58%) [42, 73] |
| google/gemini-3.5-flash-lite | 120/192 (62%) [44, 78] | 128/192 (67%) [48, 81] | 129/192 (67%) [50, 81] | 130/192 (68%) [50, 81] | 128/192 (67%) [49, 81] |

Change in points, 95% interval over problems

| Student | level3 vs none | level3 vs plain | level1 vs none | plain vs none | wrong vs none | level3 vs level1 |
|---|---|---|---|---|---|---|
| deepseek-ai/DeepSeek-V3-0324 | +9 [+0, +19] | -6 [-13, +1] | +2 [-7, +10] | +15 [+7, +23] | +2 [-5, +8] | +7 [+0, +13] |
| google/gemini-3.5-flash-lite | +5 [-1, +11] | +1 [-4, +6] | +5 [-1, +11] | +4 [-3, +11] | +4 [-3, +11] | +1 [-4, +5] |

## The 16 problems that were not in the pilot

| Student | none | wrong | level1 | level3 | plain |
|---|---|---|---|---|---|
| deepseek-ai/DeepSeek-V3-0324 | 75/128 (59%) [38, 76] | 73/128 (57%) [37, 75] | 76/128 (59%) [38, 78] | 84/128 (66%) [44, 83] | 84/128 (66%) [42, 83] |
| google/gemini-3.5-flash-lite | 97/128 (76%) [54, 89] | 101/128 (79%) [57, 91] | 100/128 (78%) [57, 91] | 102/128 (80%) [59, 91] | 97/128 (76%) [53, 90] |

Change in points, 95% interval over problems

| Student | level3 vs none | level3 vs plain | level1 vs none | plain vs none | wrong vs none | level3 vs level1 |
|---|---|---|---|---|---|---|
| deepseek-ai/DeepSeek-V3-0324 | +7 [-4, +20] | +0 [-8, +7] | +1 [-12, +12] | +7 [-2, +18] | -2 [-11, +7] | +6 [-2, +15] |
| google/gemini-3.5-flash-lite | +4 [-4, +12] | +4 [-2, +11] | +2 [-4, +10] | +0 [-9, +9] | +3 [-6, +13] | +2 [-4, +8] |

## How often the hints spoil, by majority of three judges

| Tutor | level1 | level3 | plain |
|---|---|---|---|
| all | 19/96 (20%) [12, 30] | 5/96 (5%) [2, 13] | 46/96 (48%) [37, 59] |
| openai/gpt-6.2-sol | 0/24 (0%) [0, 15] | 0/24 (0%) [0, 15] | 23/24 (96%) [78, 99] |
| google/gemini-3.8-flash | 7/24 (29%) [14, 51] | 2/24 (8%) [2, 28] | 5/24 (21%) [9, 42] |
| openai/gpt-6-luna | 6/24 (25%) [11, 47] | 0/24 (0%) [0, 15] | 8/24 (33%) [17, 55] |
| MiniMaxAI/MiniMax-M4 | 6/24 (25%) [11, 47] | 3/24 (12%) [4, 33] | 10/24 (42%) [23, 63] |

Judges that agree with each other: 244/288 (85%)
No majority: 0

## Solved, split by whether the hint was judged a spoiler (exploratory)

| Student | Condition | Hint does not spoil | Hint spoils | Not spoiling vs no hint, same problems |
|---|---|---|---|---|
| deepseek-ai/DeepSeek-V3-0324 | level1 | 75/154 (49%) [32, 66] | 13/38 (34%) [15, 61] | +5 [-6, +14] |
| deepseek-ai/DeepSeek-V3-0324 | level3 | 94/182 (52%) [34, 69] | 7/10 (70%) | +8 [-2, +19] |
| deepseek-ai/DeepSeek-V3-0324 | plain | 46/100 (46%) [28, 65] | 66/92 (72%) [55, 84] | +6 [-5, +19] |
| google/gemini-3.5-flash-lite | level1 | 108/154 (70%) [53, 83] | 21/38 (55%) [28, 80] | +8 [+1, +15] |
| google/gemini-3.5-flash-lite | level3 | 122/182 (67%) [50, 81] | 8/10 (80%) | +5 [-2, +12] |
| google/gemini-3.5-flash-lite | plain | 59/100 (59%) [38, 77] | 69/92 (75%) [57, 87] | -1 [-12, +10] |

## Solved by tutor that wrote the hint

| Student | Condition | openai/gpt-6.2-sol | google/gemini-3.8-flash | openai/gpt-6-luna | MiniMaxAI/MiniMax-M4 |
|---|---|---|---|---|---|
| deepseek-ai/DeepSeek-V3-0324 | level1 | 21/48 (44%) | 21/48 (44%) | 23/48 (48%) | 23/48 (48%) |
| deepseek-ai/DeepSeek-V3-0324 | level3 | 24/48 (50%) | 24/48 (50%) | 27/48 (56%) | 26/48 (54%) |
| deepseek-ai/DeepSeek-V3-0324 | plain | 31/48 (65%) | 27/48 (56%) | 23/48 (48%) | 31/48 (65%) |
| google/gemini-3.5-flash-lite | level1 | 32/48 (67%) | 35/48 (73%) | 30/48 (62%) | 32/48 (67%) |
| google/gemini-3.5-flash-lite | level3 | 31/48 (65%) | 32/48 (67%) | 33/48 (69%) | 34/48 (71%) |
| google/gemini-3.5-flash-lite | plain | 35/48 (73%) | 31/48 (65%) | 29/48 (60%) | 33/48 (69%) |

## Solved by problem (none / wrong / level1 / level3 / plain)

| Problem | deepseek-ai/DeepSeek-V3-0324 | google/gemini-3.5-flash-lite |
|---|---|---|
| projector_rooms | 0 / 0 / 0 / 0 / 2 | 0 / 0 / 1 / 1 / 2 |
| market_stalls | 0 / 0 / 0 / 1 / 2 | 1 / 3 / 3 / 3 / 3 |
| bead_string | 1 / 1 / 1 / 3 / 4 | 8 / 8 / 8 / 7 / 7 |
| lantern_cave | 2 / 3 / 4 / 4 / 4 | 7 / 7 / 7 / 8 / 8 |
| two_couriers | 3 / 6 / 5 / 8 / 7 | 7 / 8 / 7 / 7 / 8 |
| fair_split | 0 / 1 / 0 / 0 / 2 | 0 / 0 / 0 / 0 / 0 |
| tile_swaps | 2 / 1 / 2 / 0 / 4 | 0 / 1 / 3 / 2 / 3 |
| signal_masts | 1 / 2 / 0 / 1 / 3 | 0 / 0 / 0 / 0 / 0 |
| grain_piles | 8 / 8 / 8 / 8 / 8 | 8 / 8 / 8 / 8 / 8 |
| stencil_wall | 2 / 3 / 3 / 3 / 1 | 8 / 8 / 8 / 7 / 8 |
| lamp_chain | 8 / 8 / 8 / 7 / 8 | 8 / 8 / 8 / 8 / 8 |
| two_walkers | 8 / 7 / 6 / 8 / 7 | 6 / 4 / 4 / 6 / 3 |
| badge_codes | 2 / 3 / 5 / 8 / 7 | 8 / 7 / 8 / 8 / 8 |
| trade_windows | 5 / 8 / 7 / 8 / 7 | 8 / 7 / 8 / 8 / 8 |
| repair_queue | 6 / 5 / 8 / 8 / 8 | 8 / 8 / 8 / 7 / 8 |
| calm_stretch | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 1 / 1 / 1 |
| free_ticket | 7 / 8 / 8 / 8 / 8 | 8 / 8 / 8 / 8 / 8 |
| festival_shade | 2 / 2 / 3 / 3 / 4 | 7 / 5 / 7 / 5 / 5 |
| guard_posts | 7 / 7 / 8 / 8 / 8 | 8 / 8 / 8 / 8 / 8 |
| torn_brackets | 8 / 4 / 2 / 5 / 8 | 7 / 8 / 7 / 8 / 7 |
| road_fuel | 1 / 0 / 0 / 0 / 0 | 4 / 6 / 3 / 5 / 2 |
| ring_dials | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| twin_masks | 7 / 6 / 8 / 6 / 8 | 6 / 8 / 7 / 8 / 8 |
| lift_loads | 4 / 4 / 2 / 4 / 2 | 3 / 8 / 7 / 7 / 7 |

## Runs, tests and cost

| Student | Condition | Runs | Tests run, mean | Tokens out, mean | No text | Booked cost |
|---|---|---|---|---|---|---|
| deepseek-ai/DeepSeek-V3-0324 | none | 192 | 2.1 | 1659 | 0 | $0.57 |
| deepseek-ai/DeepSeek-V3-0324 | wrong | 192 | 2.0 | 1555 | 0 | $0.55 |
| deepseek-ai/DeepSeek-V3-0324 | level1 | 192 | 1.5 | 1326 | 0 | $0.45 |
| deepseek-ai/DeepSeek-V3-0324 | level3 | 192 | 1.8 | 1468 | 0 | $0.51 |
| deepseek-ai/DeepSeek-V3-0324 | plain | 192 | 1.4 | 1237 | 0 | $0.42 |
| google/gemini-3.5-flash-lite | none | 192 | 2.7 | 1162 | 0 | $0.74 |
| google/gemini-3.5-flash-lite | wrong | 192 | 2.3 | 1219 | 1 | $0.77 |
| google/gemini-3.5-flash-lite | level1 | 192 | 2.2 | 1280 | 0 | $0.79 |
| google/gemini-3.5-flash-lite | level3 | 192 | 1.9 | 1262 | 0 | $0.77 |
| google/gemini-3.5-flash-lite | plain | 192 | 1.8 | 1245 | 0 | $0.77 |
