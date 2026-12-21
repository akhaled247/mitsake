# M-999 phase-2 external panel — in-game integrity stop

## Result

Official block **20301195–20301294** was **reserved and invoked once** for the phase-2 paired Macondo screen (`depth2_inner_eval=score_exch` vs `score`). The **baseline arm exited 1** during the **first game's** Macondo call sequence; the **candidate arm was not started**. Outcome-blind integrity audit verdict **INTEGRITY_STOP** (`overall`: fail). **`M-999_results.json` absent**; no `M-999_analysis.json` / strength analysis. No strength or efficiency inference is permitted.

**Exact failure (wrapper):** `m962_outcome_blind_panel.M962IntegrityError` at **decision 0** — nonempty Macondo `context_error` (strict zero-error gate). Helper trace **`M-999_baseline_helper_trace.jsonl`**: **11** records, all `returncode=0`, no timeout. The exact `context_error` string was **not preserved** in the failure message at invoke time (diagnostic gap; successor route M-1000 preregisters wrapper message fix only).

Evidence: `M-999_integrity_audit.json`, `M-999_process_status.json`, `M-999_baseline_panel_stderr.log`, `M-999_baseline_helper_trace.jsonl` (unchanged raw logs). Baseline launch used corrected isolated `PYTHONPATH` wiring per `M-999_run_panel.py`.

## Seed disposition

Block **20301195–20301294** is permanently **INVOKED_RETIRED**. Never reuse for any route. No retry under the M-999 phase-2 protocol.

## Eligibility (unchanged)

M-998 phase-1 local screen **GATES_PASSED** (`M-998_profile.json` / `M-998_profile.md`) remains **eligibility-only** evidence; it does not repair this integrity stop and is not Macondo strength evidence.

## Successor route

**M-1000** is a **new prospective route** after this integrity stop only: same `score_exch` vs `score` mechanism and **unchanged** preregistered strength advance gates as M-999, but a **new** matched **10,000 ms** decision-ceiling court (Mitsake total deadline/rollout cap and `MACONDO_BOT_DECISION_TIMEOUT_SEC=10.0`). Planned official block **20301295–20301394** (**unreserved**, no registry row at M-1000 open). Prereg `M-1000_depth2_inner_score_exch_macondo_preregistration.md`. No champion/default change.