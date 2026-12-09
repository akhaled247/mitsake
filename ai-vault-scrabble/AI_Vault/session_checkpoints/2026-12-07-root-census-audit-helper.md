---
title: Root census audit helper and latest full pytest
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 root-census audit helper (no match)

Working-tree reliability/integrity helper only. Frozen M-958/M-959 scripts, prereg, and experiment artifacts were not edited. No games, benchmarks, seed reservation, or seed consume. No engine algorithm change, no commit, no champion/default promotion, no NWL23 cloud transfer.

`mitsake/scrabble_engine/root_census_audit.py` with tests `mitsake/tests/test_root_census_audit.py`. After integrity failures the helper still scans every supplied turn, accumulates visits, and independently reports record shape, per-root quota, total reconciliation, and cap/fallback checks. Reusable audit code; **not** wired into a distinct future runner.

Focused census tests: **6 passed**. Latest full Mitsake pytest: **1671 passed, 3 skipped** in **778.76s**. This supersedes the earlier latest full-suite figure **1665 passed, 3 skipped**.

LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` remains **ACTIVE**. Next unused official seed **20299175**. M-958 `20299095–20299134` and M-959 `20299135–20299174` remain **RETIRED_STOP**. No Moves/Sec or Win Rate evidence.
