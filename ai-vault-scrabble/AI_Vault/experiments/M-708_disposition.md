# M708 disposition: posterior-TV-bounded adaptive mixture

**Date:** 2026-11-17. **Status:** Tier2 infeasible; prediction benefit untested. **Primary family:** Belief state, rack inference, and hidden-information modeling (streak 2). **No competitive-strength claim.**

## Correctness and protocol record

The M708 pure adaptive-posterior helper passed its four focused tests, including 500 randomized finite-mixture checks of the stated TV bound, weight-ordered early stopping, exact fallback, and invalid-input handling. Combined M707/M679/M680 native likelihood, duplicate/blank, super-rack chunking, and physical-composition checks also passed in the 12-test focused suite. Python compilation passed for the M708 runtime driver.

The driver required three preregistration amendments. The first two attempts stopped before producing posterior outputs due incorrect `Game` API fields; their entire local frames were retired. A third attempt evaluated nine transitions then stopped at a high/low phase mismatch; its complete frame was retired and partial output excluded. Amendment 03 added a ten-seed, five-per-phase smoke check, which passed before the final run. All amendments changed only fixture-driver correctness/seed frames, not the hypothesis or gates.

## Final Tier2 result

The final one-shot frame 7080501-7080520 completed all 20 transitions: five each for HASTY/high, SIMMING/high, HASTY/low, and SIMMING/low. Every exact full-mixture posterior was compared with the adaptive result. All 20 actual posterior TV distances were within the certified bound; maximum actual TV was 0.000981, and maximum bound was 0.072935. Normalization and public tile support passed throughout.

Runtime and prefix-width gates failed:

| Profile/phase | Within 500ms | Stopped by 3 components | Mean components | Maximum adaptive time |
| --- | ---: | ---: | ---: | ---: |
| HASTY/high | 0/5 | 5/5 | 2.0 | 19,704ms |
| SIMMING/high | 0/5 | 5/5 | 3.0 | 11,257ms |
| HASTY/low | 5/5 | 5/5 | 2.6 | 146ms |
| SIMMING/low | 5/5 | 1/5 | 3.8 | 233ms |

The total Tier2 gate fails. M704 component ordering and the conservative omitted-mass bound accurately controlled approximation error, but evaluating components through repeated native single-temperature calls was prohibitively expensive on high-bag/open-board states. Low-bag runtime was acceptable, though SIMMING often required a fourth component. This is evidence against this repeated-call adaptive implementation as a general update path; it is not evidence against M704 score weights or predictive model averaging. A native fused adaptive traversal may differ, but should not be attempted as a same-data repair.

Full results, per-seed timing, and freeze hashes are recorded in `M-708_runtime_preflight_retry3.json`. Smoke fixtures 7080991-7081000 are excluded from Tier2 metrics.

## Data, seed, and promotion disposition

- Retire local frames 7080201-7080220, 7080301-7080320, 7080401-7080420, and 7080501-7080520. The first three frames include driver/fixture failures; do not combine their partial work with the final artifact.
- No Macondo seeds, game labels, or hidden rack observations were used. Next fresh Macondo seed remains 20296618.
- No Tier3 predictive test. Do not tune the 0.10 bound or runtime gate on these outcomes.
- Keep M708 code as a research prototype only. No production/default/champion/EX-182 change.

## Reproduction

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m708_adaptive_mixture.py tests/test_m707_model.py tests/test_m679_shared_superrack.py tests/test_m680_exact_composition.py -q
.\.venv\Scripts\python.exe scripts/m708_runtime_preflight.py
```

The runtime command uses a retired one-shot seed frame and is for artifact reproduction only; do not rerun it to produce new evidence.
