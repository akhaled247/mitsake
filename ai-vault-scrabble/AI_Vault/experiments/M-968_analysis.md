# M-968 one-shot strength/efficiency analysis

**Status:** **FAIL**. Integrity gate previously **pass** (76/76; 0 unverifiable; outcomes not inspected). Seeds **20299775–20299874** remain `INVOKED_RETIRED` permanently. Champion defaults **unchanged**. No retune. LOOP **ACTIVE**.

**Court:** opt-in serial Rust depth-2 `equity_score_union` 12×8, `total_decision_deadline_ms=5000`, one worker vs pinned Macondo v0.13.9 `SIMMING_BOT` (corrected helper). Not champion defaults. Not heuristic `score_rate`. Not promotion. This is the registered one-shot analysis; criteria were not changed after seeing results.

## Integrity (precondition; not recomputed as a new gate)

- Audit `M-968_integrity_audit.json` SHA-256 `f4ab4e74e0460c4412d941cf2eb3e8375b9ff903af34d4640822ddd8563fc1f4` (**17158** bytes): overall **pass**.
- Results `M-968_results.json` SHA-256 `fc87e73d2b7b6d97df7a4cea7357d709dcfa78faf245c11b012b22bf114a29d0` (**6387192** bytes).
- Prereg `M-968_depth2_deadline_macondo_preregistration.md` SHA-256 `f1ab1129e4ec1d0197a202500b7a134dc193e63f1cc314030643deb00605fa6d` (**11932** bytes).
- Manifest SHA-256 `9419be0b80d36917ac8cd58267c6f35f6773d6d8da329943cd1b70bb925df7f6`; launcher SHA-256 `817d90f64f9c9598cf49a8a7c5a1b277bf169c205d6dd33514e4ee74e7602ae6` (**6509** bytes); process exit **0**.
- Did **not** open M-967 outcomes/artifacts. Did **not** open M-966/M-965/M-964/M-963 outcome fields. Did **not** open `M-968_helper_trace.jsonl`.

## Estimator (frozen)

Same as `mitsake/scripts/m966_strength_analysis.py`: n=100 adjacent seat-swap pair means; Student-t df=99; sample SD `scipy.stats.tstd` (ddof=1). Wall/CPU geometric mean of pair ratios `r_k = exp(0.5(log(T^M_0/T^O_0)+log(T^M_1/T^O_1)))` with `T^M=full_decision_wall_ms_total/1000` and `T^O=macondo_bestplay_wall_ms_total/1000`. No game filtering. No missing-metric substitution. No alternate estimators. Prior experiment outcomes were not imported.

t critical values: two-sided `t_{0.975,99}` = 1.984216951586; one-sided `t_{0.95,99}` = 1.660391156017.

## Primary strength (n=100 pair means)

Spread is Mitsake minus Macondo (`spread_search`). Pair mean `d_k = (spread_0 + spread_1) / 2`. Sample: **100** pairs / **200** games; seeds **20299775–20299874**.

| Estimand | Value |
| --- | --- |
| Mean `d̄` | **4.315000000000** |
| SD | 71.422192424393 |
| SE | 7.142219242439 |
| Two-sided 95% Student-t CI (df=99) | **[-9.856712492795, 18.486712492795]** |
| One-sided 95% lower bound | **-7.543877664481** |
| Hurdle | `d̄ ≥ +8` **and** one-sided 95% LB `> 0` |
| Point `d̄ ≥ +8` | False |
| One-sided LB `> 0` | False |
| **Strength** | **FAIL** |

## Co-primary efficiency (actual engine decision wall)

| Estimand | Value |
| --- | --- |
| Geometric mean `r` | **0.190583521413** |
| Two-sided 95% CI | **[0.177916086316, 0.204152864342]** |
| One-sided 95% upper bound | **0.201874120874** |
| Hurdle | one-sided 95% UB **< 1.00** |
| **Efficiency (wall)** | **PASS** |

## Secondary CPU (cannot pass efficiency)

Process CPU geometric mean **0.190509336735**; two-sided 95% CI **[0.178031785045, 0.203861391234]**; one-sided 95% UB **0.201620099737**.

## Descriptive (not hurdles)

- Game W-D-L from `spread_search`: **90–0–110** (200 games).
- Harness W-D-L: **90–0–110**. Harness mean spread (game-level, not the pair-mean gate): **4.315**.
- Mitsake deadline-overrun games / decisions: **1** / **1**.
- Macondo `context deadline exceeded` count: **2182**; BestPlay decisions with elapsed `> 5000` ms: **1804**.
- Overrun reporting does **not** pass or fail the efficiency co-primary by itself. Heuristic `score_rate` is **not** this court.

## Decision

**FAIL.** Strength **FAIL**; wall efficiency **PASS**. Both co-primaries were required.

Do **not** change champion defaults. Do **not** weaken gates. Do **not** retune on these seeds. **No** milestone commit. Next unused official seed **20299875**.
