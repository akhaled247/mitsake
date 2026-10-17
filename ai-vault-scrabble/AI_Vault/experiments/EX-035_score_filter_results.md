# EX-035 results — frozen score filter, held-out

Preregistration: `EX-035_score_filter_heldout_preregistration.md`. The rule was not refit. No champion change (D-035).

Rule: on one position, if the search move's immediate score is strictly lower than the heuristic move's immediate score, play the heuristic move. Otherwise play the search move. Both scores come from that position's stored row.

Seeds `20261640`–`20261649`. Heuristic-versus-heuristic trajectory, one search evaluation per position. Native. Bootstrap seed `20261650`. Wall **356.976 s**. All 10 games ended by playout. Invalid or missing margins: **0**.

## Primary

232 approximate-search positions, 10 games. Exact-solver rows are excluded, as in EX-034.

Filtered margin mean **−0.112**, 95% CI **−0.444 to 0.118**. Label **INCONCLUSIVE**. Leave-one-game-out reaches **+0.029**, so the sign is not stable.

The filter activated on **85 / 232** positions (rate 0.366) and changed the chosen move on those same 85. There were 120 overrides.

## Unfiltered search on the same positions

Unfiltered mean **−0.922**, 95% CI **−2.176 to 0.610**, also **INCONCLUSIVE**. Leave-one-game-out stays negative (−1.376 to −0.544). This comparison does not change the rule.

## Exploratory slices

These tables are not the decision. Opening has 14 positions and is underpowered.

| Stage | Positions | Games | Filtered mean | 95% CI |
| --- | ---: | ---: | ---: | --- |
| Opening | 14 | 10 | — | underpowered |
| Early | 66 | 10 | 0.015 | −0.104 to 0.119 |
| Middle | 57 | 10 | 0.246 | −0.037 to 0.724 |
| Late | 69 | 10 | −0.522 | −1.822 to 0.370 |
| Bag empty | 26 | 10 | 0.115 | 0.000 to 0.321 |

Per-game filtered means run from **−1.455** (seed 20261641) to **+0.346** (seed 20261643).

## Decision

The held-out proxy does not show that the filter improves decisions. The champion stays at 6 candidates, 4 trials, sampling flags off. No strength match. The next investigation is the reply model, not another filter.

## Tests

`python -m pytest tests/test_ex035_score_filter.py -q --tb=short`. Exit 0. 4 passed.
