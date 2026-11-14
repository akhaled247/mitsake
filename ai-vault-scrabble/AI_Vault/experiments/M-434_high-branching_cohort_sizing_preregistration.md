# M-434 preregistration: increase fresh-group coverage for M431

## Question and rationale

Can a fresh Macondo-v0.13.8/NWL23 cohort produce at least five validation game groups in the unchanged M433 public complexity stratum: empty bag, combined rack size at most six, and at least 16 recorded legal candidates?

M433's public-only audit found two qualifying groups among 15 validation games. The M433 validation outcomes remain unopened. This frequency is used only to size a new cohort, not to change eligibility or inspect outcomes. With a Jeffreys Beta(0.5,0.5) prior and the M433 count (2/15), the posterior predictive probability of at least five qualifying groups is approximately 0.888 for 90 new validation games. The estimate is uncertain; 90 is a resource-bounded feasibility attempt, not a guarantee.

## Frozen cohort and collection

- Reserve 5 fresh training games, seeds `20267285-20267289`.
- Reserve 90 fresh validation games, seeds `20267290-20267379`.
- Split into 19 fixed five-game batches: one training and eighteen validation.
- Preserve the M433/M432 collector settings: Macondo v0.13.8, NWL23, M417 teacher settings, public trace/privacy validation, and Rust/Python candidate parity.
- Cap each batch at 3,600 seconds and the full collection at 14,400 seconds. No retries, replacements, test split, or strength panel. Freeze collector/runtime before collection. Any failed batch or whole-run cap retires this cohort.

## Eligibility and gate

Use exactly the M433 public eligibility filter: `bag_count == 0`, `len(own_rack) + opponent_rack_size <= 6`, and candidate slate size at least 16. Do not inspect selected actions, move scores, solver results, or continuation values to form the cohort.

Run the public-only integrity/eligibility audit first. If fewer than five distinct validation game groups qualify, declare feasibility failure and do not open any validation move-level outcomes. If at least five groups qualify, freeze and verify the one-shot analysis runner before opening those outcomes. Apply the M433 comparison and decision criteria unchanged: paired baseline versus opt-in incumbent, same state and budget, validation game-macro mean exact-regret difference below zero, at least three qualifying groups improve, all actions legal, and every decision at most 6,250ms. No tuning or repeated validation analysis.

This experiment tests move-regret mechanism behavior only. It cannot establish general playing strength or authorize promotion. M431 remains opt-in/default-off; champion and EX-182 remain unchanged.
