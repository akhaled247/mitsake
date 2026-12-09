---
title: M-958 Windows runner explicit search settings
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 M-958 unreserved Windows runner hardening

Harden only `mitsake/scripts/m958_symmetric_root_support_screen.py` plus focused tests and the M-958 Windows amendment. No seed reservation, freeze, match, benchmark, or data transfer. Engine, seed ledger, RESEARCH_LOG, TASK, and routing docs untouched.

`command()` now passes explicit ex043 flags: reply_eval=max_score, rollout_utility=legacy, depth2_transition=legacy, depth2_rack_sampling=uniform, clock_policy=flat, plus existing objective=spread, allocator=uniform, pool=equity_score_union, inner_eval=score, 12/8, depth=2, 6000ms, exact endgame 6, one native worker. Same values live in `protocol_settings()` and freeze provenance `settings`/`arms`. `run_arm` uses fail-closed `panel_protocol_matches` (missing field = fail). Arm argv identical except `--search-depth2-symmetric-root-support` and arm/output labels.

Commands (cwd `mitsake/`): `.\.venv\Scripts\python.exe -m py_compile scripts\m958_symmetric_root_support_screen.py tests\test_m958_symmetric_root_support_screen.py` exit 0. `.\.venv\Scripts\python.exe -m pytest tests\test_m958_symmetric_root_support_screen.py -q --tb=short` 10 passed.

Next: `--validate-only` on this host, then freeze only after a fresh reservation. Next unused official seed **20299095**.
