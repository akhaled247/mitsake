# 2026-11-17 checkpoint: M729 incomplete; no strength analysis

## Disposition

The M729 one-shot collector stopped after a Windows `PermissionError: [WinError 5]` on `os.replace` while updating the outer manifest heartbeat, at 2,082.4s elapsed. The exception handler terminated the active supervised panel. Three HASTY arms completed 30 games each; HASTY simming-T6 has 16 game lines and no panel JSON; all four SIMMING arms were never started. The collector and worker PIDs are absent. No Macondo process remains.

The durable collection manifest is `experiments/M-729_collection_manifest.json`, status INCOMPLETE. Recovery record: `experiments/M-729_interruption_reconciliation.json`. It marks the fourth HASTY arm INTERRUPTED and the four SIMMING arms RETIRED_NOT_STARTED. Three complete panels and all sidecars remain in `bench-external/` and worker-state; the partial HASTY panel log is preserved. No M729 analysis ran. The visible log spreads were not analyzed or pooled. Since a launched profile block failed, retire the full reservation with no retries/replacements: HASTY 20296818-20296847 and SIMMING 20296848-20296877. Retirement artifact: `experiments/M-729_seed_retirement.json`.

Disposition and diagnosis: `experiments/M-729_disposition.md`, `experiments/M-729_collection_infrastructure_diagnosis.md`. The failure is infrastructure-only; the exact Windows access-denial cause remains unknown. A bounded retry/fault-injection/concurrent-reader harness is required before another long panel. Do not alter frozen M729 sources or restart the collector. The profile-conditioned reply-policy strength hypothesis remains unadjudicated.

M729 Tier 1 passed 40 focused tests plus compile/CLI checks. Tier 2 passed 80/80 legal moves, zero >6,000ms fixture decisions, and throughput gates (ratios 1.0). These are feasibility results only. No champion/default/EX-182 changes.

## External research

`experiments/M-729_external_research_audit.md` records Macondo, Quackle, ISMCTS, and imperfect-information selection mechanisms, assumptions, transfer ideas, and why no outside code is copied. The source literature suggests possible next studies but does not change the family constraint: M730's substantive primary family must differ from Opponent action/reply (streak 2). Form a fresh three-family slate after checking the current registry and research-diversity policy.

## Recovery and next actions

- No active experiment process; no execution session is expected to continue.
- Run `mitsake/.venv/Scripts/python.exe scripts/m729_reconcile_failed_collector.py` only as a forensic reproduction if needed; it refuses an existing reconciliation artifact and must not rerun against current data.
- Next: audit the manifest/replacement failure, create a bounded local infrastructure verification for retry/recovery semantics, and prepare a fresh three-family M730 slate. No M729 strength analysis or seed reuse.
