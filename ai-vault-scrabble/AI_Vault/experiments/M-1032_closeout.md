# M-1032 closeout — allocation audit + root trial uncertainty diagnostic

## Audit

`M-1032_source_allocation_audit.md`: **NO_DISTINCT_IMPLEMENTATION_POLICY**. Excluded EX-199 rebalance, M-961 BAI, M-996 coarse budget, closed halving/UCB-V/PUCT families, M-1030/1031 admission. Owner example (paired variance + fixed schedule) duplicates existing `paired_sequential_halving` class.

## Diagnostic execute

- Fixtures **103210007–103210117**; **32**-rack oracle; **8**-sample bootstrap × **200** reps.
- Uncertainty activation: **12/12**
- Margin vs noise: **12/12**
- Median bootstrap wrong-top-1: **0.7925**
- Median oracle margin: **1.7382968525635079**
- First-8 deterministic wrong top-1: **9/12**
- Wall: **48.76098749996163** s
- **Disposition:** AUTHORIZE_FUTURE_PREREG

## Next route

High sampling noise: future prereg must **not** repeat halving/UCB-V/rebalance; consider inner reply eval (M-1021-authorized spread_min on **new** cohort) or belief/draw mechanisms.

**No** engine change. **No** Macondo/official seeds (**20301475** unchanged).
