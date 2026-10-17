# EX-033 results — one-ply margin, 10-game main sample

Preregistration: `EX-033_stage_margin_n10_preregistration.md`. Sample size stayed 10. Stage minimums stayed 8 games and 20 positions. No champion change (D-033).

## Runtime

Pilot seeds `20261610` and `20261611`: wall **65.752 s** (lexicon 1.733 s, replay 2.094 s, games 33.771 s and 30.248 s). Projection `(65.752 / 2) * 10 * 1.5` = **493.14 s**. Combined with the pilot: **558.89 s**, under 1200 s. The main sample started.

Main seeds `20261612`–`20261621`: wall **477.459 s**. All 10 games ended by playout. Pilot plus main: **543.21 s**. Native backend. Bootstrap seed `20261630`.

Before the main loop, the pilot count forecast (not the margins) said opening and bag-empty would miss 20 positions at this sample size (expected 15 each). Early, middle, and late looked attainable. The forecast did not change N or the thresholds.

## Primary sample

233 approximate-search rows, 10 games, 0 invalid. 19 exact-solver rows were removed from the primary mean. Override rate 0.571. Mean search wall 1.041 s per primary position.

`margin = delta(S) − delta(H)`. Positive would favor search.

| Slice | Positions | Games | Mean | Median | 95% CI | Label |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Overall | 233 | 10 | −0.944 | 0 | −1.673 to −0.326 | **HARM** |
| Opening (≥ 81) | 17 | 10 | — | — | — | **UNDERPOWERED** |
| Early (50–80) | 71 | 10 | −0.479 | 0 | −2.914 to 1.714 | **INCONCLUSIVE** |
| Middle (25–49) | 62 | 10 | −0.274 | 0 | −1.500 to 0.649 | **INCONCLUSIVE** |
| Late (1–24) | 56 | 10 | −2.804 | 0 | −5.173 to −0.666 | **HARM** |
| Bag empty, approximate | 27 | 10 | 1.296 | 0 | 0.000 to 2.806 | **INCONCLUSIVE** |

Opening is underpowered because 17 positions are below 20. That is not evidence that search is useless there. Its point estimate is not a finding.

Bag empty met both minimums. The interval includes 0, so it is inconclusive. The positive point estimate is not a benefit claim.

Early and middle are inconclusive. Leave-one-out changed the sign of each of those means. Late and the overall mean did not: overall leave-one-out means stayed between −1.126 and −0.651.

Percentiles of the 233 margins: p10 −9, p25 −2, p50 0, p75 0, p90 4.8. The median is 0 because many positions agree. The mean is pulled down by the disagreements.

Stage differences, late−early, middle−early, and bag-empty−early, all have intervals that include 0. Opening−early was not tested because opening is underpowered. The locked pattern label is **SINGLE_STAGE_SIGNAL**: late is the only adequate stage whose interval excludes 0, and that direction is harm. A stage-dependent pattern was not shown.

Exact-solver rows: 19 positions in 9 games. That block is underpowered and is not a claim about approximate search. Exact solving stays the production rule when the position is eligible.

## Decision

**No adoption.** The practical bar (overall benefit and mean at least 1.0) is not met. The one-ply proxy favors the heuristic overall and in the late bin. It does not justify spending the extra search. It is not a match win rate. Leave, later turns, and opponent adaptation are outside this margin.

Held-out seeds `20261640`–`20261649` were not used.

## Tests

`python -m pytest tests/test_ex031_stage_margin.py tests/test_ex032_stage_margin.py tests/test_ex033_stage_margin.py -q --tb=short`. Exit 0. 19 passed. Engine modules were not changed.
