# EX-153 — NWL23 rung 13 `macondo-simming` (EX-151 court)

**Artifacts:**
- SC-RUN: `bench-external/EX-153_scrun_20263111_4games.json`
- Prefix: `bench-external/EX-153_nwl23_simming_20263111_10games.json`

## Harness (session 73)

First SC-RUN attempt failed on game 2: `macondo-cgp-bot: use at least 2 plies`. Fix: `effective_cgp_bot_code` → `SIMMING_BOT_NO_EG` when endgame depth &lt; 2 (`D-NWL23-SIM-1PLY-EG`).

## SC-RUN (4g)

| Mean spread | 95% CI | Wall | Crushed gate |
| --- | --- | --- | --- |
| **+18.3** | **−86.7** to **+123.2** | **1083 s** | **PASS** (mean &gt; −40) |

Runtime exceeded preregistered 900 s SC-RUN budget; formal prefix proceeded because crushed gate passed.

## Prefix (10g)

| Mean spread | 95% CI | Gate |
| --- | --- | --- |
| **−72.2** | **−123.5** to **−20.9** | **crushed** |

Rung 13 **BLOCKED** on EX-151 court vs `macondo-simming`. Next improvement: **EX-159** (`search_rollout_depth_ms_cap=1800`, preregistered).
