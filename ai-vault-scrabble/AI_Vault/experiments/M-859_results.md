# M859 results: two-step dynamic computation value

**Disposition: Tier 1 finite-mechanism pass, synthetic only.** The corrected frozen run passed all four focused tests and the exact result generator in 1.622 seconds parent wall. All seven v02 source hashes still matched after execution.

| Method / control | Exact value | Selected policy |
|---|---:|---|
| Dynamic two-query contingent planner | 1 | X, then Y0 if X=0 or Y1 if X=1 |
| Independent exhaustive oracle | 1 | Same policy |
| Immediate-VOI first, then best second query | 3/4 | Y0, then X in either branch |
| Best static pair | 3/4 | X + Y0 (tie-broken deterministically) |
| No computation | 1/2 | Either terminal action |
| Independent fair-bit null | 1/2 | No gain from computation |

Dynamic planning exceeded both myopic and static controls by exactly 1/4. All 12 contingent policies were enumerated, and the implementation's exact value for each matched the independent joint-mass oracle. Commonly adding 7 to both actions' utilities shifted dynamic value to 8 and preserved the policy. Query uniqueness and normalization checks passed.

The first v01 test invocation stopped because the test incorrectly marked a valid one-outcome deterministic query as malformed. The result generator was not run and no algorithm output was produced. Amendment 02 corrected only that test fixture; the v02 freeze preceded the single successful rerun. Preserve both freeze records and the repair history.

This validates that adaptivity can matter in the constructed finite decision problem. It does not establish that Scrabble search computations have the needed complementary outcome structure, that a practical model can predict downstream query value, that the method saves compute, or that moves/game results improve. No Scrabble data/seeds were used; champion and production defaults are unchanged. A transfer proposal must specify a leakage-safe predictive model of unsampled evaluation outcomes and compare at equal native-call budget against a strong baseline with held-out exact action-value references before collecting data.

Reproduction from `mitsake/`:

```powershell
python -m pytest tests/test_m859_dynamic_voc.py -q
python scripts/m859_dynamic_voc.py
```

Frozen artifacts: `M-859_source_freeze.json` (v01), `M-859_source_freeze_v02.json`, `M-859_amendment02_test_fixture_correction.md`, and `M-859_results.json`.
