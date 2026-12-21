# M-966 one-shot strength/efficiency analysis

**Status:** **FAIL**. Integrity gate previously **pass** (71/71; 0 unverifiable). Seeds **20299575–20299674** remain `INVOKED_RETIRED` permanently. Champion defaults **unchanged**. No retune. LOOP **ACTIVE**.

**Court:** opt-in capped candidate `champion-guarded-legacy-depth1` + `total_decision_deadline_ms=2500` vs pinned Macondo v0.13.9 `SIMMING_BOT` (corrected helper). Not un-capped champion defaults. Not promotion.

## Integrity (precondition; not recomputed as a new gate)

- Audit `M-966_integrity_audit.json` SHA-256 `8dca03565ccbcea6cb8ddc5422dd62ec2c4bbd6f4f97466b7c812a9d671e29f8` (**7584** bytes): overall **pass**.
- Results `M-966_results.json` SHA-256 `5678cda1b32ef72394a71ab7165d95404c2a2b0e588cd50a25a59fe638ccee85` (**954627** bytes).
- Manifest SHA-256 `544d5082b16d6aafdc549482c757335b5535bd433ef8b5f54b40d533e58d4149`; launcher SHA-256 `a80b822073e41267bf442d25224fd473fcd09dce89e1780fd7d8344659b23df2` (**6197** bytes); process exit **0**.
- Did **not** open M-965 results/logs/trace for outcomes. Did **not** open M-963/M-964 results/traces.

## Primary strength (n=100 pair means)

Spread is Mitsake minus Macondo (`spread_search`). Pair mean `d_k = (spread_0 + spread_1) / 2`.

| Estimand | Value |
| --- | --- |
| Mean `d̄` | **-393.400000000000** |
| SD | 68.118138612860 |
| SE | 6.811813861286 |
| Two-sided 95% Student-t CI (df=99) | **[-406.916116534615, -379.883883465385]** |
| One-sided 95% lower bound | **-404.710275491713** |
| Hurdle | `d̄ ≥ +8` **and** one-sided 95% LB `> 0` |
| Point `d̄ ≥ +8` | False |
| One-sided LB `> 0` | False |
| **Strength** | **FAIL** |

## Co-primary efficiency (actual engine decision wall)

`T^M` = `full_decision_wall_ms_total/1000`; `T^O` = `macondo_bestplay_wall_ms_total/1000` (BestPlay, not helper IPC). Geometric mean of pair ratios `r_k`.

| Estimand | Value |
| --- | --- |
| Geometric mean `r` | **0.004652634560** |
| Two-sided 95% CI | **[0.004398345708, 0.004921625034]** |
| One-sided 95% upper bound | **0.004876686748** |
| Hurdle | one-sided 95% UB **< 1.00** |
| **Efficiency (wall)** | **PASS** |

## Secondary CPU (cannot pass efficiency)

Process CPU geometric mean **0.009023678210**; two-sided 95% CI **[0.008683583514, 0.009377092798]**; one-sided 95% UB **0.009318484164**.

## Descriptive (not hurdles)

- Game W-D-L from `spread_search`: **0–0–200** (200 games).
- Mitsake deadline-overrun games / decisions: **0** / **0**.
- Macondo `context deadline exceeded` count: **2975**; BestPlay decisions with elapsed `> 2500` ms: **2489**.
- Overrun reporting does **not** pass or fail the efficiency co-primary by itself.

## Decision

**FAIL.** Strength **FAIL**; wall efficiency **PASS**.

Do **not** change champion defaults. Do **not** weaken gates. Do **not** retune on these seeds. **No** milestone commit. Next unused official seed **20299675**. M-965 outcome analysis remains prohibited.

t critical values: two-sided `t_{0.975,99}` = 1.984216951586; one-sided `t_{0.95,99}` = 1.660391156017. Sample SD uses `scipy.stats.tstd` (ddof=1).
