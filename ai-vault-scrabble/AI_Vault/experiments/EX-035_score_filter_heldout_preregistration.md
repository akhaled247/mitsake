# EX-035 — Held-out check of the frozen score filter

Status: **INCONCLUSIVE** (D-035). The text below was written before the held-out games. The rule was not refit. No champion change is authorized.

EX-034's rule was exploratory on the same 10 games. This id is the confirmation. It does not refit the rule.

## Frozen rule

On each stored position, if search's immediate score is strictly lower than the heuristic move's immediate score, the policy plays the heuristic move and the margin is 0. Otherwise the policy plays the search move and the margin is the stored one-ply margin from EX-033's definition. Agreements stay 0.

Positive still favors the filtered policy over always playing the heuristic move.

## Sample

Held-out seeds `20261640`–`20261649` (10 games), reserved in EX-033 and not used. Heuristic-versus-heuristic trajectory, one search evaluation per position, positions stored, then the frozen rule applied offline. No second trajectory. No match.

Game-cluster 95% interval, 2000 draws, seed `20261650`. Minimum 8 games and 30 positions. `BENEFIT` only if the interval lies above 0 and leave-one-game-out does not flip the sign. Otherwise `INCONCLUSIVE` or `HARM` by the same signs as EX-033. A pass still does not change the champion and does not authorize a strength match.

Do not use seeds `20261610`–`20261621`. Do not change 6 candidates, 4 trials, or either sampling flag.

## Reporting addendum, written before the held-out run

These items are reported. They do not change the frozen rule or the primary label.

- Primary rows exclude exact-solver decisions, matching the rows on which EX-034 scored the rule. The filter reads `search_score` and `heuristic_score` from that same row. It does not read a score from another ply or board.
- Also report the unfiltered margin on those same rows: the stored search-minus-heuristic margin, with its own game-cluster interval. That comparison is not a second rule.
- Activation: an override whose search immediate score is strictly lower. A changed move is that activation, because the unfiltered choice was the search move and the filter plays the heuristic move.
- Per-game means and per-stage intervals are exploratory. A stage with fewer than 8 games or 20 positions is underpowered and unlabeled as evidence.
- Record wall time, invalid rows, and missing margins.
- Hard stop if measured work passes 1200 s before the next game. A partial sample is not a result.
