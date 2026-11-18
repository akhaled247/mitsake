# M609 helper repeatability diagnostic results

**Classification:** development-only protocol diagnostic. No predictive or strength inference.

The frozen 12-call test used M608 development fixtures 20270433 and 20270434, with three same-seed calls per fixture both without and with the already-open true-leave scoring label. All calls returned and passed history parity.

- Inference diagnostic fields matched 3/3 repeats on both fixtures in both label modes; inferred-rack counts also matched 3/3.
- Labelled true-leave scores matched 3/3 repeats on both fixtures.
- Labelled and unlabelled inference diagnostics matched on all six paired calls.
- Corrected raw-row analysis: chosen move matched 3/3 in both unlabelled groups and 2/3 and 3/3 in the labelled groups. Detailed search text matched 2/3 and 1/3 in the labelled groups, while matching 3/3 in both unlabelled groups.

The initial runner summary incorrectly reported move repeatability as 3/3 because it looked for `play` inside the metrics object; raw rows store it at top level. The corrected counts above come from `M-610_repeatability_corrected_audit.json`. Inference diagnostics and true-leave scores still matched 3/3. This supports repeatability of inference outputs on these two fixtures and shows no observed effect from the post-search scoring hook. The fixtures were selected as the first two by seed, not for complexity, and do not resolve the harder M608 move mismatches. This diagnostic does not repair M608's preregistered exact-parity failure or make its second-call lift a valid confirmation.

## Artifacts

- Preregistration: `M-609_helper_repeatability_diagnostic_preregistration.md`
- Freeze: `M-609_repeatability_freeze.json`
- Raw rows: `M-609_repeatability_rows.json`
- Summary: `M-609_repeatability_results.json`
- Runner: `mitsake/scripts/m609_helper_repeatability.py`
- Corrected comparison audit: `M-610_repeatability_corrected_audit.json`

Next: repeat the fixed call protocol on the first two M608 positions whose Phase A/B chosen moves differed (seeds 20270436 and 20270438). This tests whether disagreement concentrates in more deadline-sensitive decisions. Keep all M608 labels development-only and make no predictive or strength claim.

