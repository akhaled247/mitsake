# Search vs greedy — fixed positions (EX-005)

File: `search_benchmark_suite.json`. ENABLE, seed 0, 5 candidates × 4 trials.

## Opening (seed-7 saved game, empty board)

| | Greedy | Search |
| --- | --- | --- |
| Move | `8D PIBAL 24` | `H8 PIBAL 20` |
| Immediate score | 24 | 20 |
| Leave | 1.8 | 1.8 |
| Equity (1-ply heuristic) | 25.8 | 21.8 |
| Wall time | 0.045 s | 1.64 s |
| Root legal moves | 872 | 872 |
| Simulations | — | 20 |
| Opp reply gens | — | 20 (max 9,498 replies in one gen) |
| Reply gens/s | — | 12.2 |

**Why lower score, same word?** Same main word and leave; square differs (8D vs H8). Search ranks by mean `score − best_opponent_reply + leave` over 4 random opponent racks, not immediate score or equity. With only 4 trials, a −4 point score gap is **not** evidence search is worse—high variance from sampling and reply move lists up to ~9.5k plays.

## After one greedy ply (PIBAL on board)

| | Greedy | Search |
| --- | --- | --- |
| Move | `E5 ANCIENT 36` | `7G FACT 27` |
| Score | 36 | 27 |
| Wall time | 0.029 s | 5.49 s |
| Reply gens/s | — | 3.6 |

Busier board → larger reply sets (max 19,036). Search picks a different word; again **not** a strength claim at 4 trials.

## Practical budget (this CPU, ENABLE)

| Budget | Approx wall time (opening) | Notes |
| --- | --- | --- |
| 5×4 | ~1.6 s | Current default |
| 10×50 | ~16 s+ (extrapolation) | Still &lt; 50 replies/s trigger |
| Tournament 2–3 s/move | Fits ~5×4 only on quiet positions | Crowded positions exceed budget |

No claim that search beats greedy in match play. HY-001 remains the strategic baseline; this suite diagnoses **objective and cost**, not win rate.
