# M610 complex-fixture repeatability diagnostic

**Classification:** development-only protocol diagnostic; no predictive or strength inference.

The fixed follow-up used the first two M608 seeds whose Phase A/B chosen moves differed: 20270436 and 20270438. Each had three repeated calls without a label and three with the already-open true-leave scoring label, under identical helper settings. All 12 calls returned and passed history parity.

- Normalized inference diagnostics, inferred-rack count, and labelled true-leave score matched 3/3 on both fixtures in both modes.
- Labelled and unlabelled inference diagnostics matched on all six paired calls.
- Chosen move repeatability was 3/3 and 2/3 for unlabelled calls; 2/3 and 3/3 for labelled calls.
- Search details matched 3/3 and 2/3 unlabelled; 2/3 and 2/3 labelled.
- The repeated moves did not all reproduce both original M608 Phase A and Phase B choices. For seed 20270436, repeated calls mostly selected `M3 AIS`; for 20270438, the repeated choice varied between `15K .EEFY` and `L3 YET`.

The inference-specific summaries and true-leave scores were stable even where the deadline-limited search move/details varied. This supports separating inference validation from full move-search telemetry in a **new** preregistration. It does not alter M608's registered exact-parity failure, validate its second-call predictive estimate, or support a playing-strength claim.

The runner's original move-match summary had the same field-path bug found in M609. The corrected analysis is in `M-610_repeatability_corrected_audit.json`; retain the original raw rows and summary unchanged.

## Artifacts

- Amendment: `M-610_complex_fixture_repeatability_amendment.md`
- Retry1 freeze: `M-610_retry1_complex_repeatability_freeze.json`
- Raw rows: `M-610_complex_repeatability_rows.json`
- Original runner summary: `M-610_complex_repeatability_results.json` (move counts invalid; see corrected audit)
- Corrected audit: `M-610_repeatability_corrected_audit.json`
- Runner: `mitsake/scripts/m610_complex_fixture_repeatability.py`
- Corrected analysis: `mitsake/scripts/m610_audit_repeatability_rows.py`

Next experiment: fresh held-out predictive confirmation of budget-2 inference with a scorer-specific parity rule, frozen before any new target labels are opened. The registered move/search text parity requirement from M608 must not be retroactively changed; the next protocol needs to define its inference-only estimand and reproducibility gates prospectively.

