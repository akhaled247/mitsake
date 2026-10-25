# EX-196 — 10g confirm results (post–slice C EX-182 rust court)

**Prereg:** `EX-196_nwl23_ex182_throughput_scrun_preregistration.md` (confirm seeds `20263571`–`20263580`)  
**Artifact:** `bench-external/EX-196_confirm_20263571_10games.json`  
**Git:** `4818b79`  
**Experiment id in JSON:** `EX-196-CONFIRM10`

## Mean spread (95% CI)

**−3.1** (**−72.6** to **+66.4**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 3–1–6 | **ambiguous** |

## Relation to 5g SC-RUN

| Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| SC-RUN 5g | **+115.6** (−21.7 to +252.9) | ambiguous |
| **Confirm 10g** | **−3.1** (−72.6 to +66.4) | **ambiguous** |

10g mean **regressed** toward zero vs optimistic 5g; **no** `significant_win`. Rung 13 remains **BLOCKED**.

## STOP rules

| Rule | Outcome |
| --- | --- |
| SC-RUN mean > **−40** → 10g allowed | **PASS** (owner-requested confirm) |
| Confirm `significant_win` | **No** |
