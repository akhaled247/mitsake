# M707 disposition: score-weighted temperature model averaging

**Date:** 2026-11-17. **Status:** Tier 2 infeasible; predictive hypothesis unadjudicated. **Primary family:** Belief state, rack inference, and hidden-information modeling (family streak 1; M706 Opponent intervened). **No strength evidence.**

## Result

The corrected Tier1 suite passed (12 focused tests, process exit 0), including exact mixture checks on duplicate/blank fixtures and a 64-rack batch whose coordinatewise super-rack exceeds the native 15-tile bound. Exact stable-order chunking was added and disclosed in the preregistration amendment.

The one permitted local Tier2 retry ran 20 fresh legal transitions (seeds 7070301-7070320), 40 paired MAP/mixture calls. The mixture gate failed in both profiles:

| Profile | Mixture calls within 500ms | Fallback fraction | Median mixture time |
| --- | ---: | ---: | ---: |
| HASTY | 4/10 (0.40) | 0.60 | 521.07ms |
| SIMMING | 2/10 (0.20) | 0.80 | 1,345.42ms |

All 20 fixtures landed in `high_bag`; low-phase feasibility was not sampled. MAP controls had median 182.03ms HASTY and 213.82ms SIMMING, though each had one large outlier. The mixture calls demonstrate an unacceptable update-time/fallback result under the registered gate. The observed runtime does not establish a rack-prediction improvement or disprove the statistical model-averaging hypothesis.

Full rows and exact environment/model hashes are in `M-707_runtime_preflight_retry1.json`. The first Tier2 attempt and its stage-order deviation are documented in `M-707_preregistration_amendment_superrack_chunking.md`; its retired seeds are excluded.

## Data and promotion disposition

- Retire local frames 7070201-7070220 and 7070301-7070320. Do not rerun either frame.
- No Macondo seeds were reserved or invoked. Proposed HASTY 20296618-20296657 and SIMMING 20296658-20296697 remain untouched; next fresh seed remains 20296618.
- No M707 rack labels or post-action outcomes were collected/opened. M705 labels remain excluded from any future fitting or tuning.
- Do not proceed to M707 Tier3. Do not change thresholds or treat runtime as strength evidence.
- The exact M707 implementation is archived as a test candidate. No production/default/champion/EX-182 change.

## Interpretation and next question

The fixed exact mixture was much slower than the single MAP component on this high-bag local cohort. The native kernel already shares move generation across temperature components; the implementation still accumulates several temperature-specific exponentials over every supported play/rack pair, while the Python bridge chunks large aggregate rack supports. The specific contribution of those costs was not isolated. The next hypothesis should test whether score-weight concentration permits an error-bounded adaptive mixture that evaluates fewer components while controlling posterior distortion, using fresh local states and a new preregistration. Do not assume that speed or bounded approximation yields better rack prediction.

## Reproduction

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m pytest tests/test_m707_model.py tests/test_m679_shared_superrack.py tests/test_m680_exact_composition.py -q
.\.venv\Scripts\python.exe scripts/m707_runtime_preflight.py
```

The runtime script is a one-shot record generator; its seed frame has been retired and must not be rerun for new evidence.
