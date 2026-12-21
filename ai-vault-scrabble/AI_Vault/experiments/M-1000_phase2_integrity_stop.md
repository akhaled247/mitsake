# M-1000 — phase 2 INTEGRITY STOP (no strength result)

**Audit class:** integrity-only, outcome-blind. **No** strength analysis, spread inference, or retry on block **20301295–20301394** (`INVOKED_RETIRED`).

## Disposition

| Field | Value |
| --- | --- |
| Verdict | **INTEGRITY_STOP** |
| Baseline panel exit | **1** |
| Candidate arm | **not started** (`candidate: null`) |
| `M-1000_results.json` | **absent** |
| Seed block | **20301295–20301394** — **INVOKED_RETIRED** (registry unchanged) |

## Exact failure (wrapper)

Baseline panel stopped on first Macondo BestPlay decision. Stderr (`M-1000_baseline_panel_stderr.log`):

`M962IntegrityError: Macondo context_error is not empty at decision 0: 'context deadline exceeded'`

Exact `context_error` string: **`context deadline exceeded`** (at decision **0**).

## Helper trace (integrity fields only)

`M-1000_baseline_helper_trace.jsonl`: **11** records; every row `returncode=0`, `timed_out=false`, `cpu_limit_fired=false`. Play/score payloads **not** opened for this closeout.

## Orchestration window

`M-1000_process_status.json`: UTC **2026-12-13T04:03:32Z** – **2026-12-13T04:05:46Z**; baseline exit **1**; candidate **null**.

## Evidence paths

- `experiments/M-1000_integrity_audit.json` — `overall: fail`, `audit_verdict: INTEGRITY_STOP`
- `experiments/M-1000_process_status.json`
- `experiments/M-1000_baseline_panel_stderr.log` / `M-1000_baseline_panel_stdout.log`
- `experiments/M-1000_baseline_helper_trace.jsonl`
- Prereg / freeze / runner unchanged: `M-1000_depth2_inner_score_exch_macondo_preregistration.md`, `M-1000_phase2_source_freeze.json`, `M-1000_run_panel.py`

## Limits

- M-998 phase-1 local pass remains **eligibility-only**; it does not measure Macondo strength and does not repair this stop.
- **No** official seed reuse; **no** champion/default change; **no** post-hoc criterion change.