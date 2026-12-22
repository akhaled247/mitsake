# M1336 — exact endgame value on unused competitive public states

## Question and cohort

Does enabling bounded exact endgame search at 7–8 total rack tiles improve decisions in actual competitive bag-empty states under a 2,000 ms decision budget? M1335's self-play cohort was too sparse. This route uses only M1331 control turn records whose independent audit excludes outcomes, and excludes every exact public state selected by M1332 before selecting the new cohort.

- Eligible: completed SearchAgent decision; source seed cluster 20303010–20303049; bag count zero; total rack tiles 7–8; public unseen count equals opponent rack size.
- Exclude all `(seed, game_index, turn_index)` rows in `M1332_source_roots.json`.
- Select exactly one remaining eligible row per source seed cluster by minimum SHA-256 of `M1336:<seed>:<game_index>:<turn_index>`. The frozen data scan found 27 eligible states across 20 clusters; all 20 clusters are used.
- Public board, own rack, unseen counts, and score are reconstructed before either search arm. Do not read M1331 match outcomes or actual hidden rack/future data.

## Arms and exact labels

Control is current 6-candidate ×4-trial depth-one search with exact threshold 6. Candidate differs only by threshold 8. Both use the same per-root search seed, score guard, native extension, 2,000 ms decision deadline, and 20 ms reserve. The candidate's exact solver keeps its existing bounded fallback.

After the activation screen, if at least 12/20 threshold-8 root searches complete exactly and at least 3 actions differ, force each arm's selected action in a reconstructed bagless game. The unseen multiset is exactly the opponent rack. Solve the remaining game with the native exact solver (10,000 ms analysis budget per forced action). No tile-world sampling occurs. Unchanged actions contribute exact zero.

## Frozen gates and reporting

Require all 20 roots selected, candidate exact completion on at least 12, and at least 3 changed actions before value analysis. Value analysis must complete both forced continuations on all 20 roots. The primary result is exact candidate-minus-control match points (W=1, D=.5, L=0), mean over 20 source clusters and a 20,000-resample cluster bootstrap (seed 13360101). Advance only if its 95% lower bound is above zero. Otherwise close without a strength panel or default change. Report exact transition counts, spread, bounded-search fallback, and actual decision time.

This is a local competitive-state diagnostic, not a whole-game strength panel. Passing it only justifies a separately registered fresh-seed Macondo comparison.
