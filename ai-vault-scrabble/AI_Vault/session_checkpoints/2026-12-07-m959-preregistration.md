---
title: M-959 fresh preregistration and Windows runner
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 M-959 preregistration (no reservation, no match)

Copied/adapted untracked M-958 Windows runner and focused tests to M-959. New preregistration only. No seed reservation, master seed, freeze, preflight, game artifacts, ledger edit, or M-958 outcome inspection.

Experiment **M-959**; output `experiments/M-959`; planned unused block **20299135–20299174** (unreserved). Retired reuse includes M-955/M-956, original M-958 **20298715–20298754**, INVOKED_RETIRED **20298935–20298974**, and entire M-958 **20299095–20299134**. Algorithm, 12×8 serial, 6s cap, v0.13.9 SIMMING/NWL23, integrity, thresholds, and fail-closed rules unchanged; no tuning.

Focused pytest: `tests/test_m959_symmetric_root_support_screen.py`. One read-only seedless helper BestPlay via `macondo_bot_play` + UTF-8 traced capture; no game seed. TASK/AGENT_CURRENT/RESEARCH_LOG/engine defaults not edited.
