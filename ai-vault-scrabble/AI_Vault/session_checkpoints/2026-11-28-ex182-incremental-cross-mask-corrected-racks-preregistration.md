# Preregistration: EX-182 incremental cross-mask cost on corrected racks (2026-11-28)

## Objective

Re-evaluate the existing opt-in exact incremental cross-mask implementation under the court that admits it, using corrected deterministic synthetic racks. This is a fixed-work local cost profile; no strength or Macondo-equivalence claim.

## Inputs and arms

- Use the sanitized 37-row public-only fixture `2026-11-28-rootwork-public-fixture-20297461-eligible-ordinals1-37.jsonl` (SHA-256 `6a31d7c8889a4337c41abe08b7f29b7e7ce2360f6e39ce1225e215a1ec8ebe6d`). It excludes the smoke row and contains no outcome, rack, or postdecision data. Racks are reconstructed with the corrected one-tile-per-type cycle.
- Both arms: Rust `SearchAgent`, `equity_score_union`, 12 candidates, 8 trials, depth 2, `depth2_inner_eval=score`, 2,500ms cap, uniform allocator/objective and registered EX-182 defaults; nine paired repetitions with alternating arm order.
- Control: full cross-mask recomputation. Treatment: `incremental_cross_masks` enabled, including candidate-root masks and post-reply updates.

## Gates and reporting

Require identical selected actions and candidate/trial/simulation/full-depth/fallback work in every pair; zero control updates and nonzero treatment updates. Report completed full trials, fallback count, summed trajectory wall by repetition, median position ratios, mask-stage medians, and update entries. The mask-stage timer includes root candidate preparation plus trial-body updates. Keep the option opt-in; do not change champion/defaults.

## Scope and artifact

No M821 outcome, game seed, official match, cloud transfer, or unauthorized lexicon processing. Local NWL23 assets stay in place. Artifact: `2026-11-28-ex182-incremental-cross-mask-corrected-racks-37x9.json`.

## Resolution (2026-11-28)

The paired harness completed all 37 positions x 9 repetitions with identical actions and work. Both arms recorded 34,776 full depth-2 trials and zero fallback. Median summed trajectory was 37.8536s control vs 37.6530s treatment (ratio 0.9947); treatment was faster on 29/37 position medians. Cross-mask stage median was 14.203ms control vs 4.435ms treatment, with 3,231,495 incremental entries. This supports a small local EX-182 cost candidate only; it is not Macondo-SIMMING static-equity-path, full-game-time, or strength evidence. Keep opt-in. Artifact: `2026-11-28-ex182-incremental-cross-mask-corrected-racks-37x9.json`.
