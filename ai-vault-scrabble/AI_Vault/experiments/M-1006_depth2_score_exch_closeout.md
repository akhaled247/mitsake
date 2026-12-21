# M-1006 closeout — depth-2 inner `score_exch` at 12×64

**Status:** **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Not Macondo strength; champion defaults unchanged.

## Verdict

Preregistered gates **failed** on the held-out spread-regret quality gate. Mechanism and cost gates **passed**.

| Gate | Result |
| --- | --- |
| Repeatable actions (12/12) | pass |
| Fixed work 768 simulations/arm, no cap/fallback | pass |
| Control inner-exchange activations 0 | pass |
| Treatment inner-exchange activation ≥6/12 positions | **12/12** pass |
| Action change ≥3/12 | **3/12** pass |
| Mean held-out spread regret reduction ≥0.25 | **−0.951** **fail** |
| Root wall geo ≤1.35 | **1.019** pass |
| Worst wall ratio ≤2.0 | **1.142** pass |
| All root moves legal | pass |

**Profile:** `M-1006_profile.json`, `M-1006_profile.md`; native pyd SHA in profile JSON.

**Uncertainty:** 12 fresh development fixtures; held-out oracle uses fixed 32 racks/position (no game-level CI). Proxy is depth-2 spread regret, not official-panel spread. Treatment was modestly slower (~2% wall geo) while harming held-out regret on average.

## Scoped revert

Per preregistration, **M-1006-only** diagnostic `last_inner_exchange_activation_count` hunks in `search.rs` / `lib.rs` are removed after this closeout. Pre-existing opt-in `depth2_inner_eval=score_exch` behavior remains unchanged (not promoted; no default change). Runner, tests, prereg, and profile artifacts retained.

## Next

Select a **distinct** source-backed mechanism (not M-1001–M-1006 retunes on **1006xxxx**). Macondo remains blocked on context-deadline integrity until independently repaired.