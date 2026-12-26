# Local preregistration: combined depth-2 reply caches (2026-11-26)

## Question
Does enabling both already-supported exact depth-2 integrations together reduce complete Mitsake decision-path wall time on the fixed public-position diagnostic workload while preserving selected actions and completed search work?

## Arms
- Control: both `search_depth2_movegen_context_cache` and `incremental_cross_masks` disabled.
- Treatment: both enabled together through the normal Rust `SearchAgent.choose` path.

## Frozen workload
Use the existing 45 public M794 predecision positions only; extract public board, score, bag count, player, and rack sizes, and construct synthetic inventory-valid racks. No known rack, game outcome, future move, source-game seed, or M821 result may enter the input. Decision seed 0; Rust; `equity_score_union`; 12 candidates; 8 trials; depth 2; static-equity reply evaluation (`score` inner evaluation); 60,000ms per-decision cap; nine paired repetitions per position. Alternate arm order by repetition and position parity.

## Measurements and validity
Primary outcome: treatment/control ratio of the median over nine paired trajectory totals (sum of 45 decision wall times). Also report per-position medians and stage timings. Require identical selected action for every position and repetition, identical candidate/trial/simulation counts, identical full depth-2 completion and fallback counts, zero control context reuse and cross-mask updates, and nonzero treatment context reuse and incremental updates. Any mismatch or invalid accounting aborts artifact creation and invalidates the run. No strength inference, default change, champion change, or official-match claim is permitted from this profile.

## Data and asset boundaries
The configured local NWL23 KLV2 is read in place only under its existing authorization. No cloud or external transfer. No game seeds are consumed or reserved.

## Artifact
`2026-11-26-rust-depth2-combined-caches-all45-9rep.json`
