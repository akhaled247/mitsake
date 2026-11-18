# M707 preregistration amendment: bounded native super-rack batching

**Date:** 2026-11-17. **Scope:** Tier1 implementation and execution-order correction only. No model, metric, threshold, seed source, or strength claim changes.

## Disclosed protocol deviation and first runtime attempt

The initial Tier2 local runtime attempt began before every preregistered Tier1 fixture had completed. The initial M707 test run had not yet exercised the multi-temperature kernel on an aggregate coordinatewise super-rack exceeding its native 15-tile limit. During Tier2, the first MAP arm completed, then the mixture arm raised `ValueError: coordinatewise super-rack exceeds the 15-tile path bound`. That first local frame is retired in full: seeds 7070201-7070220. Its partial call is not a runtime observation and is excluded from any rate or gate. No M707 Macondo seeds were reserved or invoked.

This was a feasibility defect in the batching path, not a result about rack-model averaging. The original Tier2 execution is classified exploratory and cannot satisfy the preregistered gate.

## Bounded exact correction

The Python native bridge now partitions rack proposals into stable-order batches whose coordinatewise maximum tile-count vector sums to at most 15, invokes the existing native multi-temperature routine per batch, and restores the original proposal order. Every rack still receives the same native probability calculation at every requested temperature. This is exact batching; it does not alter likelihoods, weights, fallback behavior, or computational gate definitions. An assertion rejects incomplete output.

Tier1 coverage now includes a 64-rack legal fixture whose aggregate coordinatewise super-rack exceeds 15, comparing selected multi-temperature batch results against independent per-rack, per-temperature likelihoods to absolute tolerance `1e-12`. Duplicate-tile and blank-play fixtures, the frozen 25-map score-weight calculations, phase marginals, posterior normalization/public tile counts, and existing physical-composition and native shared-super-rack oracle tests are run before the retry.

## Retry and preregistered gates

After this amendment, rerun all Tier1 tests before Tier2. If they pass, execute exactly one fresh 20-transition Tier2 frame, seeds **7070301-7070320**, alternating the two frozen profiles, with the already registered 64-particle and 500ms rack-update settings. The retry artifact is `M-707_runtime_preflight_retry1.json`. No result-dependent code or threshold changes are permitted. Apply the original preregistered gates unchanged: at least 75% mixture calls within 500ms for each profile, no more than 25% fallback per profile, with normalization and public-tile support intact. A failed retry disposes M707 before any Macondo seed reservation.

The retired and retry local seed blocks are distinct. The original proposed Macondo frames 20296618-20296697 remain entirely unreserved and untouched pending a passing Tier2 gate and a subsequent source/runtime freeze.

## Execution record

The full preregistered Tier1 command passed after the correction:

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m707_model.py tests/test_m679_shared_superrack.py tests/test_m680_exact_composition.py -q
```

The process exited 0. Tier2 retry has not yet run at the time of this amendment.
