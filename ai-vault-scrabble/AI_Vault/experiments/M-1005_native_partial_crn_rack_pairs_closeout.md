# M-1005 closeout — native partial draw + CRN

**Status:** **GATES_PASSED** / **RETAIN OPT-IN** (2026-12-13). Not Macondo strength; champion defaults unchanged.

## Verdict

All preregistered gates **pass** on one completed cohort run. **Retain** opt-in `pair_trial_samples` + `search_native_partial_opponent_rack` on the serial **12×64** `equity_score_union` spread court only.

| Gate | Result |
| --- | --- |
| Repeatable actions (12/12) | pass |
| Fixed work 768 simulations/arm, no cap/fallback | pass |
| Action change ≥3/12 | **3/12** pass |
| Mean held-out spread regret reduction ≥0.25 | **+0.535** pass |
| Root wall geomean ratio ≤1.35 | **0.873** pass |
| Worst wall ratio ≤2.0 | **1.032** pass |
| All root moves legal | pass |

**Profile:** `M-1005_profile.json`, `M-1005_profile.md` (native pyd SHA-256 `17483525d75ba8ba1f4bb561ca16a60e89bd3ba20322bc80e23a8cc1f51058ef`).

**Uncertainty:** 12 development fixtures; held-out oracle uses fixed 32 racks/position (no game-level CI). Proxy is spread-value depth-2 regret, not official-panel spread. Position-bootstrap uncertainty was not a registered gate.

## Abandoned incomplete invocation

One earlier `--execute` (~864 s) completed all per-position `choose` work then exited **1** on a runner bookkeeping bug (`_agent_kwargs(antithetic=…)` leftover from M-1004 template). **No** `M-1005_profile.json` written; partial stdout only. Not interpreted as a verdict. Runner fixed; single valid `--execute --overwrite` produced the profile above.

## Code retained (scoped)

- `py_rng::sample_strings_subset`; `PARTIAL_OPPONENT_RACK_DRAW_ENABLED` + `partial_opponent_rack_draw` in native depth-2 search.
- Opt-in `SearchAgent.search_native_partial_opponent_rack` with M-1005 court guard (requires `pair_trial_samples`).
## Full retain validation

The first full pytest run exited 1 (1854 passed, 2 failed, 3 skipped). One failure found four stale official-seed pointers in `TASK.md`; the other found M-1005 had shifted the serial-BAI fixed-root positional argument. The route text was consolidated to one current seed pointer, and the native bridge / PyO3 argument order was corrected so `symmetric_root_support` remains penultimate and `fixed_root_keys` remains final. Both formerly failing focused tests then passed.

After rebuilding the native extension, the required full command `python -m pytest --tb=line --override-ini addopts= -q` from `mitsake/` exited 0: **1856 passed, 3 skipped, 0 failed** in **836.07 s**. M-1005 remains opt-in; no champion default was changed.
