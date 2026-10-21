# EX-173 — backup confirm **EX-165** court (union + ms 1800) vs `macondo-simming`

**Artifacts:**
- `bench-external/EX-173_scrun_20263331_4games.json`
- `bench-external/EX-173_nwl23_simming_union_ms1800_confirm_20263331_10games.json`

**Ops:** `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`.

## SC-RUN (4g)

| Mean spread | 95% CI | Crushed gate |
| --- | --- | --- |
| **−3.8** | **−149.1** to **+141.6** | **PASS** (mean > −40) |

## Confirm prefix (10g)

| Mean spread | 95% CI | Gate |
| --- | --- | --- |
| **−14.1** | **−92.2** to **+64.0** | **ambiguous** |

Backup court did not clear rung 13; contingency terminal → **M-57** halt memo.
