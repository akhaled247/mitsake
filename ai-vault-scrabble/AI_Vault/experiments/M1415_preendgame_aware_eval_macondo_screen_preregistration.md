# M1415 preregistration — independently fitted pre-endgame evaluation for bag-1–12 depth-1 search

## Question

Does an opt-in pre-endgame static adjustment, independently fitted from local M1373 development logs, improve real match points against pinned Macondo Zig v1.0.8 SIU `go auto` when added to the champion's depth-1 candidate ranking and trial leaf value for bag-1–12 positions?

## Mechanism

Add opt-in `SearchAgent(pre_endgame_aware_eval=True)` for the default Rust depth-1 6-candidate, 4-trial legacy equity court. It is active only when the public unseen multiset implies `bag_before > 0`, where `bag_before = unseen_total - opponent_rack_size`.

- Fixed independently fitted table `T = [0.0, 7.8, 3.9, 0.5, -2.7, -5.7, -4.7, 2.3, 5.8, 1.9, 0.1, -1.6, 0.0]`.
- For each root play, `idx = bag_before - tiles_played + 7`; adjustment is `T[idx]` if `0 <= idx <= 12`, else 0. Exchanges/passes are not in the root play pool.
- Candidate ranking (top-6 equity pool) orders plays by `KLV2_equity + adjustment`. Trial leaf value adds the same adjustment to `root_score - best_reply_score + KLV2_leave`.
- The existing score-sacrifice guard and exact-endgame dispatch are unchanged. When `pre_endgame_aware_eval` is false, behavior is identical to the champion. M1414's `endgame_aware_eval` remains off in both arms of this experiment.
- The table was fitted before this experiment using the exposed M1373 train logs; details and limitations are in `M1415_preendgame_fit_result.json` and `mitsake/scripts/m1415_preendgame_fit.py`.

## Conditions, arms, and cohort

- Opponent and clocks: local pinned Macondo Zig v1.0.8 SIU `go auto`, NWL23/WESPA, four workers each, 2,000 ms per-decision actor clock, 20 ms reserve, cooperative move generation.
- Arms: control = current champion defaults; candidate = same plus `--search-pre-endgame-aware-eval`.
- Smoke seed `20303441` (one seat-swapped cluster, two games per arm, blind integrity only); main block `20303421-20303440` (20 fresh NWL23/WESPA clusters, two seat-swapped games per arm; 40 games/arm, 80 total). Seeds are reserved in `docs/plan/benchmark-seeds.md`; main row becomes `INVOKED_RETIRED` before first arm and `CONSUMED` only after both arms, both audits and paired summary.

## Analysis and screen gate

Primary is paired seed-cluster match points (win=1, draw=0.5, loss=0), candidate minus control, averaged over seat-swapped games per cluster. Supporting: W/D/L, mean paired spread delta, game-total decision wall for both actors, legality/clock audit. Use 20,000 paired-cluster bootstrap resamples with fixed seeds `14150101` (MP) and `14150102` (spread).

Both arms must pass independent outcome-excluding legality, deal and 2,050 ms clock audits. The screen advances to an independent fresh-seed confirmation only if candidate-minus-control mean paired MP delta is at least +0.02 and mean paired spread delta is positive. No champion default change follows from this screen.

## Integrity and limits

Source, native binary, lexicon, local assets and this preregistration are frozen before smoke. No outcomes are analyzed before both arms complete and audits pass. Twenty clusters have wide uncertainty; observational fit confounding and small validation RMSE improvement limit prior confidence. No post-result tuning, no seed reuse, no restricted-data transfer.
