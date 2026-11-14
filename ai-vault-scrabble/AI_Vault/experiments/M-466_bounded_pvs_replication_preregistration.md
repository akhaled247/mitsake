# M466: One larger independent replication of bounded root PVS

## Question and rationale

M465 found a small positive completion direction for bounded root PVS, but only 2–4 of 45 game groups were non-tied at each deadline. Its Holm-adjusted validation gate failed; this replication is intended to distinguish a small reproducible completion effect from chance under substantially more independent groups. It is a single follow-up, not repeated threshold selection.

## Frozen hypothesis and treatment

At equal fixed deadlines, root PVS mode 13 completes a larger fraction of public exact endgame positions than mode 0, because null-window probes avoid unnecessary full-window subtree work. The candidate and native implementation are unchanged from M465. Compare mode 0 and mode 13 at **100, 300, and 1,000 ms**. Preserve the last completed root action. Do not tune or select a single budget based on M465.

## Cohort and compute

Collect 360 fresh mobility-policy games on seeds `20267765-20268124`, in 72 fixed five-game batches. No retries or replacements. Public-state rows only until the privacy audit passes. Eligibility is unchanged: bag empty, combined racks <=6, candidate slate >=16. Require at least **200 distinct eligible game groups** before opening action/utility comparisons. This minimum is comfortably below the expected ~270 groups from M465's 45/60 yield.

Per-batch timeout: 3,600 seconds. Total collection timeout: 14,400 seconds. Analysis timeout: 3,600 seconds. At M465's observed rate, collection is projected at ~7,200 seconds (~2h); stop at caps without inference if exceeded.

## Analysis and gates

For each eligible position, obtain the mode-0 unbounded exact oracle, then run both bounded treatments at each fixed budget, alternating arm order. Hard correctness gate: all moves legal and every completed utility equals the exact oracle. Primary endpoint: per-game-group difference in completion fraction (PVS minus baseline) separately at all three budgets. Use the exact one-sided sign test over non-tied groups and Holm-adjust the three positive and three negative tests as in M465.

Validation passes only if at least one positive Holm-adjusted p-value is <.05, no budget has adjusted significant harm, and all correctness checks pass. Report discordant-group counts, group effects and intervals, completion counts, paired node and wall ratios. Do not let descriptive intervals replace the preregistered test.

## Falsification and stopping

Below 200 eligible game groups: close without outcome analysis. Any legality or exact-utility mismatch invalidates the candidate. If no positive Holm-adjusted test passes, classify the M465 signal as not replicated and retire this bounded-PVS completion claim; do not run a third replication. No Macondo panel follows a failed gate. A pass permits a separate, preregistered five-game equal-compute Macondo exploration screen; it does not imply whole-game strength or authorize promotion.

## Preregistration integrity

Freeze this registration, seed ledger entry, M466 collector, public auditor, supervisor, analyzer, Rust/Python code, native extension, runtime, and NWL23 before collection. The only M465-derived difference is increased cohort size and the corresponding ID/batch/input plumbing; treatment, budgets, endpoints, tests, multiplicity, and correctness gates are unchanged. Preserve M465 as an independent completed cohort; analyze M466 on its own.

## Reproduction

`mitsake/.venv/Scripts/python.exe mitsake/scripts/m466_generator_supervisor.py`

Then run the ID-matched M466 public audit, analyzer preflight, and analyzer in that order.
