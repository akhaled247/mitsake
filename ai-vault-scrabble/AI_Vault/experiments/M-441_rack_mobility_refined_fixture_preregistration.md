# M441: Rack-mobility diagnostic on endgame-shaped fixtures

## Motivation

M440's synthetic fixtures were degenerate: seven-tile racks and a seven-tile draw prefix left every tested candidate with an empty rack, so leave mobility was zero and all predicted next-turn slates matched. The runner also repeated each candidate calculation. M441 changes the fixture regime and removes duplicate work; it does not reuse or inspect M440 candidate rows.

## Frozen procedure

- Construct six deterministic legal-board fixtures from sequential NWL23 plays: three board shapes and two six-tile racks per shape. No game seeds, historical traces, or hidden information.
- Use a four-tile bag, with the same fixed ordered draw prefix `E?OR` for every candidate within a fixture. After a candidate move, add only the prefix length needed to refill the leave rack to seven.
- Generate the equity/score-union candidate slate with 12 candidates per component. For each candidate once, compute leave mobility (legal plays from the residual rack on the post-move board) and next-turn slate (legal plays after the fixed refill prefix).
- Report pooled Spearman correlation, and compare the next-turn slate of the leave-mobility, score-greedy, and static-equity choices in each fixture. Store aggregate metrics only, never words, move identities, scores, or candidate-level values.
- Hard-stop at 600 seconds wall time. The all-six-fixture mechanism screen must complete in at most 180 seconds to justify a source-policy pilot; otherwise, reject the full-slate version for cost.

## Decision rule

The mechanism screen passes only if pooled Spearman rho is at least 0.20, mobility-selected next-turn slate strictly exceeds score-greedy in at least four of six fixtures, and total runtime is at most 180 seconds. Static-equity differences are descriptive. A pass only licenses a separately preregistered fresh feasibility pilot; synthetic fixtures cannot support natural-game or strength claims.
