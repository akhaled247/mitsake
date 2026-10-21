# EX-171 — confirm **EX-166** court (union + trials=8) vs `macondo-simming`

**Artifacts:**
- `bench-external/EX-171_scrun_20263301_4games.json`
- `bench-external/EX-171_nwl23_simming_union_trials8_confirm_20263301_10games.json`

**Ops:** `MACONDO_CGP_BOT_TIMEOUT_SIM=900`; `.venv` + rust engine.

## SC-RUN (4g)

| Mean spread | 95% CI | Crushed gate |
| --- | --- | --- |
| **−15.0** | **−67.7** to **+37.7** | **PASS** (mean > −40) |

## Confirm prefix (10g)

| Mean spread | 95% CI | Gate |
| --- | --- | --- |
| **−20.2** | **−82.9** to **+42.5** | **ambiguous** |

Fresh-seed confirm did not clear rung 13; **EX-172** main 20g per contingency tree (frozen court).
