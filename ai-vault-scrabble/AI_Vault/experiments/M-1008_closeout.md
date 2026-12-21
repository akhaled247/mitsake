# M-1008 closeout — Macondo level5-prob external panel

**Status:** **COMPLETE / INTEGRITY PASS / PRIMARY FAIL** (2026-12-13). Not ladder re-clearance; no champion change.

## Verdict

Both official arms finished with exit **0**, **80/80** legal games each, seeds **20301395–20301434** shared, registry **CONSUMED**. Smoke **10080001** passed for control and treatment before invoke.

**Primary competitive-support bar (treatment − control cluster spread Δ):** **FAIL**

| Metric | Value |
| --- | --- |
| Cluster-mean spread Δ (treatment − control) | **−6.96** |
| Two-sided 95% Student-t CI | **[−27.91, +13.98]** (n=40 clusters) |
| Required | mean **≥ +8** and CI lower **> 0** |

**Secondary (treatment absolute vs Macondo):** cluster mean spread **+40.0** (95% CI **[+21.25, +58.75]**); CI lower **> 0** — descriptive lead vs rung 12 on this sample only, **not** a pass of the primary M-1005-vs-control bar.

| Arm | Mean spread (game) | W-D-L (80 games) |
| --- | --- | --- |
| Control | **+46.96** (95% CI +27.2 … +66.7) | 55-0-25 |
| Treatment | **+40.00** | 52-0-28 |

**Conclusion:** Under this prospective Macondo **v0.13.8** level-5 court, the retained M-1005 opt-in package is **not** supported as competitively stronger than the control. Local M-1005 retain remains opt-in only; **no** default/promotion claim.

## Integrity

- Pins at validate-only: macondo exe, NWL23 kwg/klv2, cgp helper `12cd2a02…`, native pyd `70e704cf…`
- `search_native_partial_opponent_rack` plumbed via `ex043_macondo_panel.py` + `macondo_match.py`; treatment JSON shows both flags **true**; control **false**.
- No integrity stop; no context_error gate failures on smoke or official runs.

## Artifacts

- Prereg: `M-1008_native_partial_crn_macondo_preregistration.md`
- Raw: `M-1008_control_results.json`, `M-1008_treatment_results.json`
- Analysis: `M-1008_analysis.json`, `M-1008_analysis.md`
- Logs: `M-1008_*_panel_stdout.log`, `M-1008_*_panel_stderr.log`, `M-1008_*_process_status.json`
- Smoke: `M-1008_smoke_control_10080001.json`, `M-1008_smoke_treatment_10080001.json`

## Decision-time fairness (Mitsake only)

Independent timing from `full_decision_wall_ms_by_decision` (game total per arm, cluster-averaged pairs): control **14.16 s** vs treatment **22.40 s** mean game-total decision wall; paired cluster Δ **+8.24 s** (95% CI **[−7.87, +24.34]**, n=40). Treatment was descriptively slower under the same 1200 ms per-decision cap and similar decisions/game (~12.3). **Process-CPU and Macondo decision-wall telemetry are not in the results JSON** and were not inferred.

## Limitations

- 40 clusters; seat-swap pairs; divergent play breaks seed symmetry vs frozen-position screens.
- 1200 ms cap hits common on depth-2 12×64 (**847** control / **849** treatment depth-2 cap hits game-total); both arms share the ceiling.
- Secondary absolute spread describes treatment vs Macondo only; does not justify adopting M-1005 over control.
- No Macondo-side wall or CPU accounting on this panel; strength interpretation is spread-primary with one-sided Mitsake wall regression descriptive only.