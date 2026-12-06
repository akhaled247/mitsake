# M-934 unused public-position transition audit

Registered 2026-12-04 America/Chicago before loading any candidate values. This is a bounded mechanism diagnostic of the M-934 root-refill transition correction, not a strength test.

## Inputs and fixed comparison

Use exactly public `public_view_before` fields from line ordinals 2 and 6 in the M916 `fixed_depth2/turns.jsonl` trace for each source seed 20297701–20297705. These ten rows were not the M932 ordinal-0 fixtures or M916's prior ordinal-0/4 move-value sample. No hidden rack, move outcome, or game result will be read as a label. These are reused retrospective public states, so they are not held-out competitive evidence.

Compare the M932 corrected native binary (pre-refill-order correction) with the release binary built from the M934 corrected source. The recorded source diff between these binaries is limited to root-refill draw order and its helper/regression. Keep the current Python bridge and NWL23/KLV2 assets identical. Generate each state's four highest static-KLV-equity legal plays once and use the same roots in both arms.

For each state, sample eight hidden opponent racks without replacement from the public unseen multiset using fixed, recorded deterministic seeds. Evaluate each of four roots on each world with the legacy depth-two max-score reply policy; each arm and root receives the same hidden rack and RNG seed for the residual bag order. No cap, fallback, or incomplete value is accepted. Each binary must report its expected imported hash; root support, fixture IDs, and world counts must match exactly before analysis. A worker failure or integrity mismatch invalidates the full diagnostic; do not replace rows or inspect partial values.

## Analysis

Primary descriptive measure: treatment-minus-baseline mean continuation utility for each root/world, summarized first by public state and then by the five source-game seed clusters. Also report how often the best mean-valued root among the four changes. Root selection and sampled worlds are intentionally narrow; uncertainty summaries do not estimate game-level strength. Do not tune on these fixtures or infer improvement from a value change alone.

No Mitsake-versus-opponent games, tournament results, champion changes, or performance claims are authorized by this diagnostic. A fresh prospective strength/time comparison would require a separate preregistration and new seeds.
