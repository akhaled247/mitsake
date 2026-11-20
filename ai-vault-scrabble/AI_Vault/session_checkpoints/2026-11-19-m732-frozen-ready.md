# M732 frozen and reserved; target collection pending

**Date:** 2026-11-19. **Family:** Opponent action/reply, streak 1 after M731 Search.

## Verified state

- Preregistration: `experiments/M-732_profile_reply_fresh_confirmation_preregistration.md`.
- Pre-data analysis amendment: `experiments/M-732_preregistration_amendment01_analysis_alignment.md`; scorer accepts 29 or 30 unique reserved seeds/profile only when all four arms share the identical seed set. It enforces the registered median full-trial throughput ratio >=0.80.
- Tier1: 33 original focused tests passed; amendment-specific suite also passed, combined focused run 38/38. Python compilation and EX043/supervisor CLI checks passed.
- Tier2: 20 roots x four arms, 80/80 legal, zero 6,000ms overruns, all three treatment throughput ratios 1.0, 154.932s. Fixture seeds 7320001-7320020 retired.
- Base source/runtime freeze SHA-256 `cf38b34fc6ea0b64e2d21044548bdc796e367ed8d92d0a58a7f0090138d43681`; 22 frozen file inputs plus six binary/data files.
- Fresh target reservation SHA-256 `1433b94e26e4d54bf356d525c624b7214342197fcdebf0756ac52ec73de25f6b`: HASTY 20296878-20296907, SIMMING 20296908-20296937. None invoked. M729 20296818-20296877 remains retired.
- Analysis amendment freeze SHA-256 `747b870939ac969f726200f52e81442c52515d56aea852ec6607a51789d660a6`; no target outcome read.
- Champion/default/EX-182 unchanged.

## Exact next action

1. Verify canonical digests for base freeze, reservation, and analysis amendment, then recompute every listed source/binary hash. Confirm no M732 target panel artifacts, event journal/manifest, or worker processes exist.
2. From `mitsake/`, invoke once: `.venv/Scripts/python.exe scripts/m732_collect.py`. Do not read live logs, worker states, or status while it runs. Keep the 7,200s wall cap.
3. If collection ends with a terminal INCOMPLETE/INTERRUPTED manifest, preserve it and retire all target seeds without reconciliation or retry. Use `m732_reconcile.py --confirm-collector-stopped` only if the collector is confirmed stopped and no terminal manifest exists; then retire all target seeds, no retry or analysis.
4. Only for a COMPLETE integrity-passing manifest, run `.venv/Scripts/python.exe scripts/m732_analyze_confirmatory.py` once. Record uncertainty and resource results; no production/default/champion changes.

After M732 disposition, create a three-family slate. M729/M728 source and cross-domain references remain in `M-729_external_research_audit.md`; no external code was copied.
