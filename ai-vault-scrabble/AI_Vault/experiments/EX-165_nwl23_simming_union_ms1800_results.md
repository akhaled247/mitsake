# EX-165 — union court + **ms cap 1800** vs `macondo-simming`

**Artifacts:**
- `bench-external/EX-165_scrun_20263231_4games.json`
- `bench-external/EX-165_nwl23_simming_union_ms1800_20263231_10games.json`

**Ops:** First prefix attempt hit **600 s** Macondo sim CGP timeout; completed 10g with `MACONDO_CGP_BOT_TIMEOUT_SIM=900` (per long-8 plan).

## SC-RUN (4g)

| Mean spread | 95% CI | Crushed gate |
| --- | --- | --- |
| **+47.0** | **−93.4** to **+187.4** | **PASS** (mean > −40) |

## Prefix (10g)

| Mean spread | 95% CI | Gate |
| --- | --- | --- |
| **−35.8** | **−101.4** to **+29.8** | **ambiguous** |

Backup confirm court for rung 13 contingency tree (**EX-173** on fresh seeds).
