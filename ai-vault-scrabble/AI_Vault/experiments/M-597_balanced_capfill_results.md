# M597 results: balanced deadline-fill E4+S8 mechanism screen

**Date:** 2026-11-14. **Status:** integrity passed after a documented analyzer correction; mechanism gates passed; no strength or promotion claim.

## Integrity and frozen design

Three arms completed on the five reserved paired seeds 20270273-20270277 under the exact EX-182 Rust court, pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread, and the 1200ms rollout cap. All 15/15 games were terminal; the arms used the exact same seed set and registered pool/settings. There were no truncations, helper/log failures, frozen-hash mismatches, or court mismatches. Frozen input hashes matched 31/31. Combined panel time was 794.2 seconds; runner wall time was 804.9 seconds, below the two-hour cap.

The first integrity script stopped because its generic telemetry predicate incorrectly required 12 available legal roots on every decision and rejected the preregistered single in-flight cap-crossing fallback. No score, spread, W/D/L, or between-arm performance comparison was inspected before correction. The original frozen analyzer and freeze remain unchanged. The separately named [integrity correction note](M-597_integrity_analysis_correction.md) and [corrected audit script](../../../mitsake/scripts/m597_capfill_ex182_analysis_integrity_correction.py) apply the preregistered rules: actual root-count/vector agreement, visits equal completed full plus fallback calls, and no more than one fallback on a cap-hit cap-fill record. Corrected integrity passed; the script and note hashes are embedded in the audit/results JSON.

## Registered mechanism metrics

Cap-fill completed 18,493 full depth-2 trials across 60 search decisions (**308.22 per decision**), versus 5,592 across 59 decisions (**94.78**) for fixed-96: **+225.2%**, or 3.25x as many. Mean search time was 1,251.2ms/decision versus 814.1ms (**+53.7%**). The median per-record root-visit range was 1, with maximum 1. All three registered mechanism gates passed.

Cap-fill reached its cap in all 57 records carrying candidate-budget telemetry. Each had exactly one accounted fallback on a cap-hit decision; no record had a visit range above 1. See the [timing audit](M-597_timing_audit.json): cap-fill native search calls exceeded 1200ms in 57/60 decisions, with maximum 1,742.5ms; fixed-96 exceeded it in 8/59 (maximum 1,426.7ms), and union in 26/60 (maximum 2,022.6ms). EX-182 configures a rollout cap, not a total-decision deadline; the one in-flight call is the preregistered overrun exception. Reported full-decision maxima also include work outside the capped rollout. This overrun behavior remains a material limitation for further fair-budget evaluation.

## Descriptive game outcomes

These five pairs are a mechanism/harmfulness screen, not strength evidence. Absolute mean spreads and W/D/L were: union **+75.0**, 4-0-1; fixed-96 **+40.2**, 4-0-1; cap-fill **+159.0**, 5-0-0. The panel's five-game intervals are descriptive and do not establish superiority.

Paired cap-fill-minus-union spread differences were **[+2, +97, +77, +62, +182]**, mean **+84.0** (5/5 positive). Fixed-96-minus-union was **[-120, +13, -206, -43, +182]**, mean **-34.8** (2 positive, 3 negative). Cap-fill-minus-fixed-96 was **[+122, +84, +283, +105, 0]**, mean **+118.8** (4 positive, 1 tie). No significance claim is made, and these results are not pooled with M595/M596.

## Decision and continuation

The preregistered compute-use gates passed, and the five-game harm stop did not trigger. This justifies a separate fresh 20-pair EX-182 relative confirmation of cap-fill against the union. Its preregistered comparison will use a paired t 95% interval (df=19), with relative adoption evidence only if paired mean is at least +8 and the lower endpoint is above zero. The candidate must also independently pass the existing absolute `significant_win` rung criterion on that new cohort before an adoption review. No champion or production default changes are authorized.

The frequent final-call overrun is part of the result and must be reported in the confirmation. Do not claim a fair equal-compute superiority result from the five-pair screen.

## Artifacts

See the [preregistration](M-597_balanced_capfill_screen_preregistration.md), [31-file freeze](M-597_implementation_freeze.json), [integrity audit](M-597_integrity_audit.json), [analysis](M-597_results.json), [timing audit](M-597_timing_audit.json), and all three raw panel JSON/JSONL/log artifacts. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/run_m597_capfill_ex182.py`, then `mitsake/.venv/Scripts/python.exe mitsake/scripts/m597_capfill_ex182_analysis_integrity_correction.py` and `mitsake/.venv/Scripts/python.exe mitsake/scripts/m597_timing_audit.py`.
