# M-1029 closeout — depth-2 `reply_eval=max_equity` vs `max_score` (local screen)

**Status:** CLOSED **GATES_FAILED** / **NO ADVANCE** / **SCOPED REVERT** (2026-12-13).

## Mechanism (distinctness)

Audited before execute: naive `reply_eval=max_equity` at depth-2 was **blocked** in `SearchAgent` and would have been a **no-op** on native depth-2 without wiring. Native opponent reply ply historically used KLV `generate_plays_best` even for `reply_eval=max_score` (distinct from depth-1 greedy max score). M-1029 added opt-in `opponent_reply_max_score` (control: `generate_plays_topk_score` k=1; treatment: equity-best). **Not** `depth2_inner_eval` / static-equity / top-4 inner families; **not** M-1028 exchange posterior.

## Results (fixtures **102910007–102910117**, 768 sims/arm)

| Metric | Value | Gate |
| --- | --- | --- |
| Reply-eval mechanism activation | **12/12** | ≥6 **pass** |
| Root action change | **1/12** | ≥3 **fail** |
| Mean held-out spread regret reduction | **−1.292** | ≥0.25 **fail** |
| Root wall geomean ratio | **0.991** | ≤1.35 **pass** |
| Root wall worst ratio | **1.292** | ≤2.0 **pass** |
| Root CPU geomean ratio | **0.994** | descriptive |
| Work integrity | 768 sims, no cap/fallback | **pass** |

Execute wall **~1053 s**. Pytest **4** collected (**3** pass, **1** skip post-revert).

## Disposition

**NO ADVANCE**; **scoped revert** of M-1029 engine hunks (`opponent_reply_max_score` / depth-2 `reply_eval` allowlist). Runner, tests, prereg, `M-1029_profile.json` retained. **No** default. **No** official seeds (**20301475** unchanged).

## Next

LOOP **ACTIVE** — select a **distinct** root-relevant mechanism (not **102910xxx** retune; not exchange posterior).