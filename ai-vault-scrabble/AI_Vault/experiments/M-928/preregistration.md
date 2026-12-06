# M-928: exact finite-pool refill model feasibility

Registered 2026-12-03 before public-position model evaluation.

## Mechanism and source basis

Established Scrabble static equity combines immediate score and a leave-table estimate. Mitsake's existing KLV2-backed `evaluate.leave_value` and `agents._exchange_if_strictly_better` implement that family. The source/gap audit documents pinned Macondo KLV2 and Quackle leave evaluation in docs/plan/mitsake-integration-efficiency-gap-matrix.md. Current exchange evaluation uses kept-tile leave at average replacement composition. Proposed original extension: enumerate distinct refill multisets and weight them with multivariate-hypergeometric probabilities from public unseen inventory. Under a uniform hidden rack assumption, the marginal bag draw is a sample without replacement from unseen. Exchanged tiles are not returned until after the draw. This is a finite-pool adaptation of Scrabble leave evaluation, not a claim of a published established-engine implementation.

The component `scrabble_engine/refill_expectation.py` is experimental. It sums complete distributions only and returns no value when the outcome cap is exceeded. It is not wired into production. Full-rack KLV expectation is a new horizon evaluation and is not automatically calibrated to static partial-rack leave. Compare plays and exchanges on the same post-refill horizon; never compare a post-refill exchange value directly against a pre-refill play equity.

## Development diagnostic (no strength inference)

Select first 12 distinct public predecision states with bag_count 7 through 14 inclusive from sorted M-916 turn logs/event order, both racks nonempty. These are reused development states. Freeze fixtures, all evaluation/move/rule/lexicon sources and asset hashes before evaluation. If fewer than 12 qualify, use all eligible states and report denominator; if zero, stop ineligible without adjusting selection rules. Never inspect M-925 outcomes or use closed M-922 outcomes for tuning.

Per fixture evaluate the top three static-equity plays and all legal exchange subsets. Score each as immediate score plus expected post-refill KLV; include no extra current partial-leave term. Use the identical public unseen pool across actions. Draw min(number of played tiles,bag_count) for plays, number exchanged for exchanges. Remove played/exchanged tiles from the known rack, not the unseen pool. Distribution cap 4096 outcomes/action; process cap 120 seconds/fixture. Any cap/invalid state leaves the fixture incomplete for complete-ranking purposes; never drop an incomplete competitor and call the ranking exact.

Report complete-action coverage, full-fixture coverage, outcomes/model evaluations, wall time, and rank changes versus current static equity. The static recommendation, expected-refill recommendation, and all returned model values are development outputs, not strength labels. Require >=75% complete fixtures and <=100ms median total model time per fixture before proposing a separate position-reference experiment. No parameter tuning, promotion or competitive screen based solely on rank changes. A strength-bearing stage requires fresh preregistered positions with independent higher-budget Scrabble simulation, matched candidate support/compute, and held-out confirmation.
