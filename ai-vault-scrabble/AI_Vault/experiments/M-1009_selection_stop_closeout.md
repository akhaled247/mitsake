# M-1009 closeout — selection stop / duplicate of EX-199 (before invocation)

**Status:** **CLOSED / DUPLICATE BEFORE INVOCATION** (2026-12-13). No local screen, profile, or official seed use.

## Verdict

`depth2_trial_rebalance_top_k=4` on the serial **12×64** spread court repeats the **EX-199** inverse-gap trial reallocation already falsified vs Macondo simming. Historical plan (`tasks/archive/plan-nwl23-phases-historical.md`) marks margin-weight / trial-rebalance as done and routes **M-199** to avoid repeating **EX-199**. No measurement was authorized after this correction.

| Evidence | Result |
| --- | --- |
| `EX-199_scrun_results.md` | 5-game mean spread **−59.6** (95% CI **−114.1, −5.1**); 10g confirm **not run** |
| `EX-199_nwl23_trial_rebalance_scrun_preregistration.md` | Same top-*K* equity-gap trial rebalance knob |
| M-1009 artifacts | Prereg only; **no** `M-1009_profile.json` / `.md`; runner/tests removed unrun |
| Official seeds | **None** reserved or invoked |

## Scoped revert

Deleted unrun M-1009 runner `mitsake/scripts/m1009_depth2_trial_rebalance_top4_local_screen.py` and `mitsake/tests/test_m1009_depth2_trial_rebalance_top4_screen.py`. Prereg `M-1009_depth2_trial_rebalance_top4_local_screen_preregistration.md` retained with status appendix.

## Next

**M-1010** — distinct quiescence mechanism on fresh fixtures (not trial rebalance).