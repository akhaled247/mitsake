# M1439 result: persistent rackout witness certificate

**Registered certificate gate failed.** On 20 hash-selected M1438 threat roots, the frozen same-witness method found no nonterminal win certificate. It considered 79 root actions and 2,089 candidate own rackouts, checked 3,186 opponent replies, and applied witnesses 2,696 times. No root timed out at the 250 ms cap; median/p95 wall time was 23.46/123.12 ms. The previous M1438 100 ms root solver completed on 7/20 roots in this subset.

The certificate is sound when returned, but no certificate was found. The mechanism tried only one unchanged own rackout across all opponent replies; it did not try different witnesses after different replies. The result rejects the fixed-witness version only. A separate branch-adaptive witness screen is justified as a distinct next test, with fresh roots from the disjoint remainder of the M1438 threat cohort. No shared engine code, build, match, or seed was touched.

Artifacts: `M1439_persistent_rackout_witness_preregistration.md`, `M1439_source_freeze.json`, `M1439_smoke.json`, `M1439_results.json`, stdout/stderr logs, and `mitsake/scripts/m1439_persistent_rackout_witness_screen.py`.
