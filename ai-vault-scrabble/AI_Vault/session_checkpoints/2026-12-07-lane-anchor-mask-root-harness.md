---
title: Lane-anchor-mask supplemental root harness executed
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 lane-anchor-mask descriptive root harness

Exact command from repo root: `mitsake/.venv/Scripts/python.exe benchmarks/benchmark.py --base-seed 20299055 --games 40`. Exit **0**. Shell elapsed **269576 ms**. Seed `20299055`–`20299094` **CONSUMED** by harness lifecycle (was `RESERVED_NOT_INVOKED`).

Versus **frozen heuristic only** (not Macondo; not paired keep/revert): W-L-D **17-23-0**; score_rate **0.425**, 95% CI **[0.26984986592798543, 0.5801501340720145]**; mean spread **-8.875**, 95% CI **[-37.94032967476137, 20.190329674761372]**; Moves/Sec **324784.4106832985**. Printed `Win Rate: 42.5%` is the same heuristic score_rate.

Wall: `wall_seconds=174.692`; `match_panel_seconds` **174.8748672999791**; `match_games_total_seconds` **171.64783399994485**; `harness_total_seconds` **191.0179361999617**.

Artifacts: `experiments/BENCH-root-harness-20299055.json`, `experiments/BENCH-champion_vs_heuristic_20299055_40games.json`. No extra seed, no Macondo, no candidate/prereg/range edit. Next unused official seed **20299095**.
