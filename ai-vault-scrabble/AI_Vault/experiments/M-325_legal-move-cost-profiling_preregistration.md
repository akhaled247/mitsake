# M-325: Native posterior legal-move cost profiling

## Hypothesis

M324 found sharply varying update latency across the same nominal particle budget. The working mechanism is variation in the number of legal actions enumerated per sampled rack, especially on open or anchor-rich boards. If correct, the total number of generated legal actions across particles will explain a substantial share of per-state native likelihood time and posterior update latency.

This is a mechanism diagnostic, not a strength experiment. It reuses the frozen 20 M315 states and cannot qualify any model or consume a strength seed.

## Frozen method

- Reconstruct the same first eligible Macondo play and adjacent Mitsake search states from `M-310_live_collection_20266169.jsonl`.
- For each state, run the existing batched normalized posterior at 64 worlds, τ=3, and the exact M315 RNG seed.
- Wrap only `native_softmax_action_probabilities` to record its elapsed time, batch size, and legal-play count returned for each rack. Return the original values unchanged.
- Record total native likelihood time, total legal plays across worlds, median/p90/max plays per rack, update wall time, ESS, fallback, board tile count, bag count, and generated call count.
- Verify the wrapper leaves every returned probability and legal-play count unchanged by running each captured native batch a second time with the same arguments and comparing outputs exactly. This replay is diagnostic only and is excluded from primary timing.

## Frozen interpretation

Primary mechanism measure: Spearman rank correlation between per-state total legal plays and native likelihood elapsed time. Report the exact two-sided permutation p-value and a state-bootstrap 95% interval; do not treat p-values as a strength claim.

Evidence for the mechanism requires rho ≥0.60 and a bootstrap lower bound above 0.20. Otherwise conclude that legal-action count alone does not explain the tail and profile the next layer (move-generation scan nodes versus equity evaluation).

Also report the paired relationship between legal-play total and full update time, and the descriptive split at seven occupied board squares motivated by the post-hoc M324 observation. That split is exploratory only. No thresholds, states, or outcomes may be changed after collection. No candidate implementation, strength panel, promotion, or seed allocation follows from this result.

## Bound and reproduction

One 20-state pass, fixed input, no parallel inference, 1,800-second cap. Abort on a wrapper integrity mismatch or any fallback/error. Reproduce with `python mitsake/scripts/m325_legal_move_cost_profile.py --turn-jsonl ai-vault-scrabble/AI_Vault/experiments/traces/M-310_live_collection_20266169.jsonl --output-json ai-vault-scrabble/AI_Vault/experiments/M-325_legal_move_cost_profile.json`.
