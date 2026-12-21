# M-1023 closeout — GATES_FAILED / NO ADVANCE

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Profile `M-1023_profile.json` / `M-1023_profile.md`. **No** cycle-owned engine hunks (treatment is existing opt-in `depth2_inner_eval=equity_charge` only). Runner/tests/prereg retained.

## Result vs prereg gates

| Gate | Required | Observed | Pass |
| --- | --- | --- | --- |
| Repeatable actions | all positions | yes | yes |
| Completed work | 768 sims, no cap/fallback | all 12 positions | yes |
| Mechanism exercised | candidate means differ ≥6/12 | 0/12 (means list empty from native on this court; identical actions) | **no** |
| Action change | ≥3/12 | **0/12** | **no** |
| Held-out regret reduction | mean ≥0.25 | **0.0** | **no** |
| Wall geo | ≤1.35 | **0.989** | yes |
| Wall worst | ≤2.0 | **1.080** | yes |
| Legal roots | all | all | yes |

**Disposition:** **NO ADVANCE** on serial **12×64** midbag court for `equity_charge` vs `score`. Macondo **M-932/M-933** remain the prior charge evidence (12×8 games). Opt-in flag stays in production unchanged; **not** champion default. No commit.

## Failure reason (exact)

Held-out spread proxy and root selection were **identical** to control on all twelve fixtures at matched work (768 simulations/arm). Preregistered effect gates **fail**. Cost gates **pass**. Do **not** retune **102310xxx** cohort.

## Provenance

- Prereg: `M-1023_depth2_equity_charge_local_screen_preregistration.md` (SHA at validate-only run).
- Execute wall ~912 s host; focused pytest **3** pass.
- Official seeds unchanged (**20301475** next unused).