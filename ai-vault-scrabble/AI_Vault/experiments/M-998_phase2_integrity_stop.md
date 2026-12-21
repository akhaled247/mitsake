# M-998 phase-2 external panel — pre-game integrity stop

## Result

Official block **20301095–20301194** was **reserved and invoked once** for the phase-2 paired Macondo screen (`depth2_inner_eval=score_exch` vs `score`). The **baseline arm exited 1** before any game started; the **candidate arm was not started**. Outcome-blind integrity audit verdict **INTEGRITY_STOP** (`overall`: fail). **`M-998_results.json` absent**; no cluster spread, W-D-L, or match-point analysis was performed. No strength or efficiency inference is permitted.

**Exact failure (orchestration):** `m962_outcome_blind_panel.M962IntegrityError` — `PYTHONPATH` must start with the isolated native site then worktree `mitsake`; the panel child received only the worktree `mitsake` path (isolated `isolated_native_site` missing from `PYTHONPATH`). This is a **runner/runtime wiring fault**, not evidence for or against `score_exch`.

Evidence: `M-998_integrity_audit.json`, `M-998_baseline_panel_stderr.log`, `M-998_process_status.json`, `M-998_baseline_panel_stdout.log` (unchanged raw logs).

## Seed disposition

Block **20301095–20301194** is permanently **INVOKED_RETIRED**. Never reuse for any route. No retry under the M-998 phase-2 protocol.

## Phase-1 local screen (unchanged)

Phase-1 gates **passed** on fixtures **99810007–99810117** (`M-998_profile.json` / `M-998_profile.md`). That result remains **local eligibility only**; it does not repair this integrity stop and is not Macondo strength evidence.

## Successor route

**M-999** is a **new prospective route** (distinct experiment ID) repeating the **same** frozen phase-2 match package and advance gates, with a **fresh** official block **20301195–20301294** (planned, **unreserved** until freeze re-audit and registry reservation immediately before invoke). Prereg `M-999_depth2_inner_score_exch_macondo_preregistration.md`. No champion/default change.