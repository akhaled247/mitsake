# Preregistration: fixed-budget SIMMING-eligible root work (M794 public trace, 2026-11-27)

## Question and source basis

Under a common 2,500ms decision wall cap, what root support and completed root work do pinned Macondo v0.13.9 SIMMING and Mitsake's current Rust depth-2 path realize? This is a local, seedless cost profile only. Macondo v0.13.9 source shows `eliteBestPlay` routes unseen `<=7` to endgame and `==8` to pre-endgame under this helper, while SIMMING is used for `unseen > 8`; SIMMING asks for up to 100 root plays and Stop99 can prune roots. `CandidateStats` exposes per-root first-ply iteration counts. The earlier helper did not surface them; the temporary audit build exposes the API through an isolated local source copy. The pinned module cache is not modified.

## Cohort and eligibility

- Use only public predecision fields from the existing M794 control `turns.jsonl` at `20297462/control`; do not inspect outcomes, racks, move choices or postdecision fields.
- Before any engine call, retain rows satisfying `bag_count_before + rack_sizes_before[1-player] > 8`. This exactly excludes positions that the pinned helper's configured SIMMING bot routes to pre-endgame/endgame. Source audit predicts 46 eligible rows; abort if the count differs. Eligible ordinal 0 is reserved for the one-state smoke and excluded from the primary profile, leaving 45 uninvoked positions.
- Reconstruct a deterministic synthetic current rack by cycling through `AEINRST?BCDFGHJKLMOPQUVWXYZ`, dealing no more than one copy of each available tile per pass until the observed rack size is reached. Opponent tiles stay hidden and are sampled from the unseen pool. Verify tile inventory reconciliation.
- These rows are from an already existing local record, not new games or seeds. No M821 states/outcomes, cloud, or official-match data are used.

## Engines, work units, and fixed budget

- Macondo: pinned v0.13.9 `SIMMING_BOT`, single-thread, existing 5-ply minimum, normal Stop99, 2,500ms context created immediately before `BestPlay`. Report candidate count, sum of each root's first-ply `CandidateStats.Iterations`, ignored-root count, and internal decision time.
- Mitsake: Rust `SearchAgent`, `equity_score_union`, 12 candidates, 8 trials, depth 2, `depth2_inner_eval=static_equity`, single-thread, 2,500ms total-decision deadline with 50ms legal-move reserve. Report candidates, completed full depth-2 trials, depth-1 fallbacks, deadline status, and decision wall.
- Run three paired repetitions per row, alternating order by row and repetition. Use deterministic internal RNG streams derived only from row index and repetition; these are not game seeds. Warm local lexicon/trie initialization before timed decisions.
- Report each engine's root-work counts separately: Macondo's trajectories are 5-ply and Mitsake's trials are 2-ply, so their counts are not equivalent work units. The common comparison is decision wall under the fixed cap. This is not strength or action-quality evidence.

## Stops and artifacts

The one-state smoke on the corrected rack/context helper passed on eligible ordinal 0; its row is excluded from the primary profile. Stop without replacement on any telemetry gap, source-state parity failure, asset preflight failure, or helper process cap miss above five seconds. Do not retry an attempted row. Keep all engine options and defaults unchanged. The profile may inform the root-cost audit and identify an exactness-preserving cost integration; it cannot establish full-game time, strength, or promotion eligibility.

Primary artifact: `2026-11-27-root-support-fixed-decision-budget-20297462-simming-eligible-all45-3rep.json`.

## Resolution (2026-11-28)

The profile stopped at eligible ordinal 1 when the Macondo helper exceeded the preregistered 5-second subprocess watchdog during non-interruptible root work. Its partial artifact is `2026-11-27-root-support-fixed-decision-budget-20297462-simming-eligible-all45-3rep.json` (status `MACONDO_PROCESS_CAP_MISS`, two partial rows). Do not retry any attempted row. The failure and the fresh-cohort continuation are recorded in `2026-11-27-root-support-fixed-decision-budget-attempt-disposition.md` and `2026-11-28-root-support-budget-overrun-20297461-preregistration.md`.
