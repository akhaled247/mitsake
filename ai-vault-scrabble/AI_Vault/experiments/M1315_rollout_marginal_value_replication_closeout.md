# M1315 rollout marginal-value replication closeout

**Disposition: NO ADVANCE for rollout vs static equity rank one; no champion change.** Both arms completed 64 games across the same 32 NWL23/WESPA seed clusters against pinned Macondo Zig v1.0.8 `go auto`. Independent outcome-excluding audits passed with zero integrity errors, all 64 games per arm complete, and no decision above the registered 2,050 ms limit. The registered paired-cluster bootstrap ran only after both audits passed.

| Measure | Rollout | Forced static |
|---|---:|---:|
| W-D-L | 27-0-37 | 28-0-36 |
| SearchAgent total decision wall time | 54,944.686 ms | 49,762.631 ms |
| Mean SearchAgent game-total decision time | 858.510 ms | 777.541 ms |

Rollout-minus-static paired match points were **-0.015625 per cluster**, with registered 20,000-resample 95% CI **[-0.15625,+0.12500]**. The registered gate (+0.05 and interval lower bound above zero) failed. Rollout-minus-static mean spread was **+3.203 points**, CI **[-21.703,+29.516]**, so spread was inconclusive. Actions differed on **52/217 (23.96%)** exact shared public SearchAgent states, passing the activation threshold but not the strength gate. Clock ceilings passed; observed game-total SearchAgent time was lower for static.

This result does not show rollout is weaker or static is superior; the match-point interval spans both directions. The separate M1316 constrained-score selector hypothesis remains eligible for development: retain the existing score guard, then select the highest rollout estimate among already-sampled roots whose immediate score is at least static rank one. It requires independent activation/value evidence and a separate fresh-seed strength test. No M1315 outcomes or criteria are reused for that confirmation.

Seeds `20302957-20302988` are consumed. Smoke seeds `20302989-20302992` remain `INVOKED_RETIRED`. Evidence: `M1315_rollout_marginal_value_replication_preregistration.md`, `M1315_panel_rollout_audit.json`, `M1315_panel_static_audit.json`, `M1315_panel_rollout_panel.json`, `M1315_panel_static_panel.json`, and `M1315_summary.json`.
