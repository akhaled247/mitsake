# M-1007 closeout — depth-2 `threat_min_top4` at 12×64

**Status:** **GATES_FAILED** / **NO ADVANCE** (2026-12-13). Not Macondo strength; champion defaults unchanged.

## Verdict

Preregistered **action-diversity** gate **failed**; held-out spread-regret and cost gates **passed**.

| Gate | Result |
| --- | --- |
| Repeatable actions (12/12) | pass |
| Fixed work 768 simulations/arm, no cap/fallback | pass |
| Control threat-min activations 0 | pass |
| Treatment threat-min activation ≥6/12 | **12/12** pass |
| Action change ≥3/12 | **2/12** **fail** |
| Mean held-out spread regret reduction ≥0.25 | **+1.170** pass |
| Root wall geo ≤1.35 | **1.174** pass |
| Worst wall ratio ≤2.0 | **1.367** pass |
| All root moves legal | pass |

**Profile:** `M-1007_profile.json`, `M-1007_profile.md`; native pyd SHA `5573bcd40c50daa1ab4890ff91d3a4b6817fcdebccfd03c09cb35ad70e477a19` at execute time.

**Uncertainty:** 12 fresh development fixtures; held-out oracle 32 racks/position (no game-level CI). Proxy is depth-2 spread regret under control `score` oracle, not panel spread. Positive held-out reduction with only **2/12** root action changes is insufficient to advance per preregistered diversity gate; not retained.

## Scoped revert

Per preregistration, M-1007-only `threat_min_top4` mechanism and diagnostic counter hunks removed from `search.rs` / `lib.rs` / `agents.py` after this closeout. Runner, tests, prereg, and profile artifacts retained.

## Next

Select a **distinct** source-backed mechanism (not M-1001–M-1007 retunes on **1007xxxx**; do not repeat `threat_min_top4` or `score_exch` screens). Macondo remains blocked on context-deadline integrity.