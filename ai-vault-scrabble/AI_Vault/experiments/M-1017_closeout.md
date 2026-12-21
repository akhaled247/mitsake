# M-1017 closeout — Macondo level5-prob external panel (parallel inner movegen)

**Status:** **COMPLETE / INTEGRITY PASS / PRIMARY FAIL** (2026-12-13). Not ladder re-clearance; no champion change.

## Verdict

Both official arms finished exit **0**, **80/80** legal games each, seeds **20301435–20301474** shared, registry **CONSUMED**. Smoke **10170001** passed control and treatment before invoke.

**Primary competitive-support bar (treatment − control cluster spread Δ):** **FAIL**

| Metric | Value |
| --- | --- |
| Cluster-mean spread Δ (treatment − control) | **+11.91** |
| Two-sided 95% Student-t CI | **[−13.75, +37.58]** (n=40 clusters) |
| Required | mean **≥ +8** and CI lower **> 0** |

Mean spread cleared the +8 point threshold, but the 95% CI lower bound is negative, so the preregistered primary bar **fails** (wide uncertainty).

**Secondary (treatment absolute vs Macondo):** cluster mean spread **+35.9** (95% CI **[+16.96, +54.79]**); CI lower **> 0** — descriptive lead vs rung 12 on this sample only, **not** primary pass.

| Arm | Mean spread (game) | W-D-L (80 games) | Depth-2 cap hits (game-total) |
| --- | --- | --- | --- |
| Control (baseline) | **+24.0** (95% CI +4.8 … +43.1) | 49-0-31 | **839** |
| Treatment (`search_depth2_parallel_inner_movegen`) | **+35.9** (95% CI +17.0 … +54.8) | 56-0-24 | **892** |

**Conclusion:** Under this prospective Macondo **v0.13.8** level-5 court, the retained M-1016 opt-in is **not** supported as competitively stronger than the frozen baseline per the preregistered cluster CI gate. Local M-1016 retain remains opt-in only; **no** default/promotion claim. Descriptively, treatment beat control on mean paired spread (+11.9) and absolute spread vs Macondo, but uncertainty is too wide to claim competitive superiority.

## Decision-time fairness (Mitsake)

From `full_decision_wall_ms_by_decision` (cluster-mean game totals):

| Arm | Cluster-mean game-total decision wall |
| --- | --- |
| Control | **13.80 s** (95% CI 13.33 … 14.27 s) |
| Treatment | **14.40 s** (95% CI 13.75 … 15.05 s) |
| Paired Δ (treatment − control) | **+0.60 s** (95% CI **[−0.03, +1.22]** s, n=40) |

Treatment was slightly slower on mean game-total decision wall; CI includes zero. This is **not** the large wall win from the M-1016 local screen (different cap/work profile).

**Process-CPU:** **unavailable** in results JSON (`mitsake_process_cpu.available=false`). No post-hoc instrumentation added.

## Pre-invoke harness note (not strength evidence)

Smoke initially failed: Rust eligibility for `parallel_inner_movegen` allowed caps **3_600_000** and **6000** ms only, not the preregistered **1200** ms Macondo court. **One-line allowlist** addition for **1200.0** ms in `search.rs` (eligibility only; no algorithm change) plus native rebuild was required before treatment could run. Documented here; not a retrospective criterion change.

## Integrity

- Validate-only pins: macondo exe, NWL23 kwg/klv2, cgp helper, native pyd (post-rebuild).
- Treatment JSON header `search_depth2_parallel_inner_movegen=true`; control **false**.
- No `context_error` on smoke or official runs.

## Provenance

- Prereg: `M-1017_depth2_parallel_inner_movegen_macondo_preregistration.md`
- Runner: `M-1017_run_panel.py`
- Raw: `M-1017_control_results.json`, `M-1017_treatment_results.json`
- Analysis: `M-1017_analysis.json`, `M-1017_analysis.md`
- Logs: `M-1017_*_panel_stdout.log`, `M-1017_*_panel_stderr.log`, `M-1017_*_process_status.json`
- Smoke: `M-1017_smoke_control_10170001.json`, `M-1017_smoke_treatment_10170001.json`
- `git_head` `cf6cd80f7ba9545256b1a399a4bfde6c51121958` (dirty worktree)

## Limits

- 40 clusters; divergent play breaks frozen-position symmetry vs M-1016 local screen.
- Local screen wall geo **0.616** at uncapped fixtures does **not** transfer to capped complete games.
- Secondary absolute spread is descriptive only.
- No commit on this cycle (primary fail).