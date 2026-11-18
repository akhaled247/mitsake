# M700 preregistration amendment 01: preserve the 24-trial budget when candidate lists overlap

**Date:** 2026-11-17, before any Macondo seed reservation or strength-game collection. The preregistered hypothesis, opponents, seed proposal, outcome, inferential rules, and runtime cap are unchanged.

## Triggering evidence

A deterministic no-Macondo NWL23 smoke on six fresh local public roots (four local deals, plies 0/2/5) ran both frozen configurations. The control completed 24 full depth-2 trials on all six. The unmodified `equity4_score8` treatment pool deduplicated to only 8, 8, 12, 8, 9, and 8 actions and completed 16, 16, 24, 16, 18, and 16 full trials, respectively. No caps/fallbacks occurred and every chosen action was legal. These local diagnostics are not part of the strength panel and will not be pooled with it. The result reveals a predictable candidate-union overlap issue that would otherwise violate the preregistered compute-matching premise.

## Frozen correction

Add an isolated `equity4_score8_fill12` pool for M700 treatment only: take the top four by static equity and top eight by immediate score, deduplicate, then fill any remaining slots up to `min(12, number of legal plays)` using the next highest static-equity actions. Return the resulting pool ordered by static equity with the existing deterministic tie rules. The control remains the top six static-equity actions. Keep trial settings at control 6x4 and treatment 12x2; on roots with at least 12 legal plays both now complete 24 full trials. On roots with fewer than 12, actual budget can still differ; retain the frozen aggregate +/-5% compute gate and report actual counts. Do not use a clock-fill allocator or otherwise change trial allocation.

Before fresh Macondo seed reservation, add deterministic pool identity/width/order tests, verify Rust/Python parity, build the native extension, and rerun no-seed legal-action plus actual full-trial diagnostics. If aggregate parity cannot be demonstrated under a frozen local feasibility sample, stop before Macondo collection and formally dispose as a compute-feasibility failure; do not adjust arm settings from competitive outcomes.

This is a pre-data implementation/protocol correction required to instantiate the already preregistered equal-work treatment. No M700 source Macondo seed was used or reserved at amendment time.
