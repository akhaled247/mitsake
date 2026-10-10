# Baseline results

All figures below were produced on 2026-10-10 by the commands in `REPRODUCIBILITY.md`. Lexicon: ENABLE, 168,551 words. Endgame: `wespa_double`. Hardware: Ryzen 7 PRO 8840HS, Python 3.13.14, one process. No external engine took part.

Score-rate is 1 for a win, 0.5 for a draw, 0 for a loss, from agent A's side. The interval is the preregistered normal approximation, mean ± 1.96 standard errors, using the sample standard deviation.

## Timing probe, not an experiment

Seed 2, one game, greedy as player 0 and heuristic as player 1. 2.42 s, 23 turns, scores 404–432, ended by going out. Used only to pick the sample size. Not counted in HY-001.

## EX-001 / HY-001 — heuristic vs greedy

File: `experiments/HY-001.json`. 30 games. Seed 20261010 + game index. Heuristic starts on even indexes. Elapsed 69.371 s.

| | |
| --- | --- |
| Wins / draws / losses | 16 / 1 / 13 |
| Score-rate | 0.55 |
| SE | 0.0908 |
| 95% interval | 0.372 to 0.728 |
| Mean spread (heuristic − greedy) | −3.67 |
| Spread SE | 18.58 |
| Spread interval | −40.1 to +32.8 |

Verdict: **inconclusive.** The interval contains 0.5. The point estimate of the spread favors greedy. This does not support the leave-and-exposure heuristic. Do not tune the constants on these games and rerun them as confirmation.

## EX-002 / HY-002 — greedy vs random

File: `experiments/HY-002.json`. 20 games. Seed 20261011 + game index. Greedy starts on even indexes. Elapsed 33.863 s. Random mode is `plays`: uniform among legal tile plays when any exist.

| | |
| --- | --- |
| Wins / draws / losses | 20 / 0 / 0 |
| Score-rate | 1.0 |
| Preregistered SE | 0, because every outcome was a win |
| Preregistered interval | 1.0 to 1.0 |
| Mean spread | +402.95 |
| Spread SE | 20.63 |
| Spread interval | +363 to +443 |

Verdict: **greedy beats this random agent.** The preregistered normal interval collapses when the sample variance is zero, so it overstates certainty. A Wilson interval for 20/20 is about 0.84 to 1.00, which still lies above 0.5. The spread interval is the more informative one and is far from zero.

This is not strength against a tournament engine. Random play on a 168k lexicon still finds legal words; it does not manage the rack.

## Search probe

File: `experiments/search_probe.json`. Seed-7 opening, 5 candidates, 4 trials, 1.938 s, move `H8 PIBAL 20`. The heuristic on the same seed, in the one-game demo, opened `8D PIBAL 24`. Same word, different square and a lower score from the search. With 4 trials that gap is noise. It is not evidence that search is weaker or stronger.

## One-game demo

Seed 7, heuristic vs greedy, heuristic starts. Ended by going out, 444–325. Transcript is in the session checkpoint. One game is a demonstration that blanks, bingos, and going-out run. `tILLERED` scored 77 with a blank. Those words are ENABLE words. They are not certified as CSW24.

## What would count as Level 3 or 4

Level 3: a preregistered agent beats greedy on a fresh sample, with the score-rate interval above 0.5, on a stated lexicon. Level 4: the same, against Quackle or Macondo, at a stated time budget. Neither result exists.
