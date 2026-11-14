# M599 results: cap-fill E4+S8 cross-opponent screen

**Date:** 2026-11-14. **Status:** integrity passed; no obvious-harm stop; no strength claim.

## Integrity

Both arms completed 5/5 terminal games on paired NWL23 seeds 20270298-20270302 against pinned Macondo v0.13.9 `macondo-level5-prob`. The exact EX-182 settings, seed coverage, and 46 frozen hashes passed; there were no truncations, helper/log/illegal/court failures. Combined panel wall was 131.8 seconds, under the two-hour cap.

## Descriptive outcomes

Cap-fill spread averaged **+0.2** (panel 95% interval [-81.65,+82.05]), W/D/L **2/0/3**. Union averaged **+17.2** ([-43.14,+77.54]), W/D/L **4/0/1**. Paired cap-fill-minus-union differences were **[+89,-153,+3,+38,-62]**, mean **-17.0** (3 positive, 2 negative). The preregistered obvious-harm rule did not trigger because the treatment did not lose all five pairs. Five games do not establish superiority, harm, or rung status.

Cap-fill completed **21,915** full depth-2 trials over 60 decisions (**365.25/decision**) versus **6,858** over 61 union decisions (**112.43/decision**). Mean recorded rollout time was 1,210.9ms versus 830.2ms. This confirms the allocator spends more compute; it does not show that the extra work improves play against this opponent.

## Decision

The compact E4+S8 cap-fill package has not demonstrated relative superiority against union on either the simming 20-pair confirm (M598, inconclusive) or this five-pair rung-12 transfer screen (descriptive negative point estimate). Do not adopt it. Preserve the balanced allocator mechanism as a research component, and test a different combination: retain union's broader root slate while filling the existing rollout budget. M600 will isolate that combination with exact root-list parity and a fresh five-pair mechanism/harmfulness screen; no default change follows.

## Artifacts

See the [preregistration](M-599_capfill_cross_opponent_screen_preregistration.md), [46-file freeze](M-599_implementation_freeze.json), [integrity audit](M-599_integrity_audit.json), [results JSON](M-599_results.json), and raw control/treatment panels. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/run_m599_cross_opponent.py` followed by `mitsake/.venv/Scripts/python.exe mitsake/scripts/m599_cross_opponent_analysis.py`.
