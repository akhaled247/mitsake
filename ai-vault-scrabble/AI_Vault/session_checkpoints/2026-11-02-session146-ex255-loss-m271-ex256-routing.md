# Session 146 — EX-255 loss, M-271 survey, EX-256 preregistration

Date: 2026-11-02  
Initiative: `NWL23-MACONDO-ELITE`  
Formal rung: 13 `macondo-simming` remains **BLOCKED**; no ladder promotion.

## EX-255 disposition

EX-255 tested bound-guided DESPOT policy expansion under the owner-approved post-EX-239 exploration lane. The five-game screen treatment was −7.6 (95% CI −61.6..+46.4), score rate .20; matched control was −81.6 (−127.8..−35.4), score rate .00. Treatment passed the registered continuation gate and had 50/55 policy decisions meeting two-candidate/16-world coverage, with no invalid returns.

The conditional 10-game confirms were completed:

- Treatment, seeds `20264986-20264995`: mean −90.8 (95% CI −140.4..−41.2), score rate .10 (1–9), cap hits 73/114.
- Spread control, seeds `20264996-20265005`: mean +10.1 (−71.3..+91.5), score rate .50 (5–5), cap hits 78/122.
- Treatment-minus-control: −100.9 (approximate independent-arm Welch 95% CI −204.5..+2.7; SE 48.6, df 14.9).
- Treatment had 87,307 expansions, 5,008 updates, zero prunes, zero invalid returns, and mean interval gap 147,539 points. The confidence range was too loose to prune at the fixed sample budget.
- Hasty-cgp guardrail, seeds `20265006-20265010`: +6.6 (95% CI −116.9..+130.1), score rate .40; diagnostic non-collapse only.

All 35 completed games were replayed with mirrored settings. Replay spread matched live on 2/5 treatment-screen, 1/5 control-screen, 2/10 treatment-confirm, 0/10 control-confirm, and 3/5 guardrail games. Mean absolute spread difference ranged from 2.2 points on hasty to 89.1 points on control confirm. Reported replay patterns include repeated high opponent scores early and midgame; see results for seed-level examples and nondeterminism caveats.

## Quality gates and code state

- Rust release tests: 41 passed, 0 failed.
- Release extension built and installed with `maturin develop --release`.
- Full pytest after EX-255: 471 passed, 1 skipped in 530.40 seconds.
- No pytest run overlapped any panel.
- Panels ran on dirty worktree at HEAD `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the commit does not include the experimental implementation.
- No commit created.

## Artifacts

- [EX-255 results](../experiments/EX-255_bound_guided_despot_results.md)
- [EX-255 preregistration](../experiments/EX-255_bound_guided_despot_preregistration.md)
- Panel JSONs: `bench-external/EX-255_{treatment_screen_20264976_5games,control_screen_20264981_5games,treatment_confirm_20264986_10games,control_confirm_20264996_10games,hasty_guardrail_20265006_5games}.json`
- Timelines: `traces/EX-255-{treatment-screen,control-screen,treatment-confirm,control-confirm,hasty-guardrail}.jsonl`
- Survey: [M-271](../experiments/M-271_implicit_minimax_backup_survey.md)
- Preregistration: [EX-256](../experiments/EX-256_implicit_minimax_backup_preregistration.md)
- Seeds: registered in `docs/plan/benchmark-seeds.md`, blocks `20265011-20265045`.

## Next action

Implement EX-256's separate implicit-minimax response backup with fixed 0.25 mixing weight. Keep the legacy sample mean at 75%; the heuristic channel compares max-score and max-equity opponent replies, backs up the root-player worst of those response lines, and averages over sampled rack worlds. Add legality, tile conservation, chance aggregation, alpha-mixing, duplicate reply, and interruption/fallback coverage. The pre-change full pytest for this slice is the 471-passed/1-skipped gate recorded above. Then run Rust release tests, maturin release build, and full pytest before any screen. Rung promotion remains a fresh EX-182 court confirm only.
