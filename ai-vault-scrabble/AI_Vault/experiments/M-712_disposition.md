# M712 disposition: margin-conditioned tail utility fresh confirmation

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after Search=2). **Status:** integrity passed; compute-match gate failed, so strength comparison is inconclusive. No promotion/default/champion change.

## Integrity and runtime repair

M712 used fresh paired seeds 20296618-20296627, 10 games per arm. Both arms completed under the 14,400-second combined deadline in 2,087.64 seconds. The integrity analyzer passed terminal-game, exact-seed, court, turn-coverage, no-private-rack, source-hash, and artifact-hash checks. The collector ran under the repository venv and loaded `scrabble_native.scrabble_native.cp313-win_amd64.pyd`; required exports `last_depth2_root_movegen_ms` and `last_depth2_cvar_diagnostics` were present. The 44-input source/runtime freeze SHA-256 is `786ed9676a076e614a3f30308925f6632a41a055c91a1baf3721827ecf404c41`.

The prior M631 confirmation failure was therefore corrected without reusing its retired 20270793-20270802 block. M712's pre-data Tier 1 passed: the five focused objective tests, script compilation, seed validation, venv path, compiled extension path/hash, and API checks all passed.

## Registered metric and limitation

The descriptive paired treatment-minus-control spread differences were `[-61, +22, +77, -183, -9, +3, +93, -3, -221, -79]`, mean **-36.1**, paired t 95% interval **[-109.37,+37.17]**. This does not meet the registered positive mean/lower-bound criterion. More importantly, the frozen compute-match guard failed:

- Mean full trials per decision: control 733.85, treatment 799.71; relative difference **8.97%** (limit 5%).
- Mean Mitsake search time per decision: control 6,501.0 ms, treatment 6,834.6 ms; relative difference **5.13%** (limit 5%).
- Control completed 96,868 full trials with 82 cap hits over 132 decisions; treatment completed 100,763 full trials with 78 cap hits over 126 decisions.
- Tail selection activated on 56/57 clear lead/deficit decisions (98.25%); one mean fallback occurred.

The frozen primary analysis status is `COMPUTE_MISMATCHED`. Consequently, the paired spread estimate is descriptive only: M712 does not show either a strategic gain or a reliable strategic loss. The difference in work/time is an unresolved measurement/mechanism observation, not grounds to modify the M631 utility or thresholds using these outcomes.

## Disposition

- Retire seeds 20296618-20296627; do not rerun or replace them. The old M631 confirmation seeds 20270793-20270802 remain retired.
- Preserve the complete panels, turn streams, logs, freeze, manifest, and one-shot analysis unchanged.
- Do not tune the tail rule, cap, or threshold on M712. No additional confirmation is authorized by this result.
- The score-margin tail hypothesis remains inconclusive on this court because of compute mismatch. It is not promoted, and the formal EX-182 court is unchanged.
- No default, champion, strength ladder, or promotion status changes.

## Reproduction artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_m630_margin_conditioned_cvar.py -q
.\.venv\Scripts\python.exe -m py_compile scripts/m712_freeze_confirmation.py scripts/m712_collect_confirmation.py scripts/m712_analyze_confirmation.py
.\.venv\Scripts\python.exe scripts/m712_collect_confirmation.py
.\.venv\Scripts\python.exe scripts/m712_analyze_confirmation.py
```

Collection and analysis commands are archival only and must not be rerun. Result JSON is `M-712_confirmation_analysis.json`; raw panels and turn streams are under `experiments/bench-external/`.
