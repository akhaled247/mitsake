# Local preregistration: SIMMING-like static-equity reply masks (2026-11-26)

## Fidelity correction
The preceding profiles used `depth2_inner_eval=score`, which chooses max-score replies. Pinned Macondo v0.13.9 SIMMING calls `bestStaticTurn`/`GenBestStaticTurn`, selecting the top static-equity reply. This run sets Mitsake `depth2_inner_eval=static_equity` so root-mask and reply-mask costs are measured on the closer source-corresponding response policy. Prior score-inner artifacts remain valid diagnostics but are not represented as Macondo-like.

## Arms and workload
Control: full candidate-root and post-reply cross-mask rebuild. Treatment: existing `incremental_cross_masks` enabled, deriving candidate-root masks from one parent pack and updating post-reply masks incrementally. Same 45 public M794 predecision positions; public board, scores, bag, player and rack sizes only; synthetic inventory-valid racks. Rust seed 0; `equity_score_union`; 12 candidates; 8 trials; depth 2; `depth2_inner_eval=static_equity`; 60,000ms cap; diagnostic timing including root mask prep; nine paired repetitions and alternating arm order.

## Gates and analysis
Require identical selected actions and candidate/trial/simulation/full-depth/fallback counts; zero control updates and nonzero treatment updates. Report median summed trajectory wall, position wins, cross-mask stage and update counts. Do not compare stage values to score-inner artifacts because reply generation differs. No M821 outcomes, hidden racks, source-game seeds, game outcomes, cloud transfer, or new seed reservation. Keep opt-in and make no strength/game-total claim. Official Macondo match remains rights/host gated.

## Smoke and primary artifact
A one-repetition static-equity eligibility smoke may run first and is mechanism-only. Primary nine-repetition artifact: `2026-11-26-rust-static-equity-root-mask-incremental-all45-9rep.json`.

## Resolution (2026-11-27)

The permitted one-repetition smoke did not produce a profile artifact. It was rejected during `SearchAgent` construction: `incremental_cross_masks requires the EX-182 depth-2 court`. The existing EX-182 guard pins `depth2_inner_eval=score`, along with its other workload settings. No code or court definition was changed to bypass that guard, and the primary nine-repetition run was not launched. This preregistration is closed as unexecutable under the current promotion safeguards. Earlier score-mode artifacts remain valid EX-182 local cost measurements only; they do not establish cost on Macondo's static-equity reply path. Next deliverable is a bounded source-level root-support/cost reconciliation against the pinned static-equity path, followed by an integration that fits an existing court or a clearly specified separate-court prerequisite. No default/champion change.
