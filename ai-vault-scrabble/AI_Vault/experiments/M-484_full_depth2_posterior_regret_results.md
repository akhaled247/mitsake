# M484 results: full-depth-2 posterior decision regret

**Disposition: no screen signal.** The five-game diagnostic did not support a general posterior-selection advantage under the frozen full-depth-2 reference. No strength, deployment, or promotion claim follows.

## Collection and integrity

Five fresh games on seeds 20268183-20268187 completed against pinned NWL23 Macondo v0.13.8 in 1,574.3 seconds, under the 3,600-second cap. M310 selected 20 positions; 19 value audits completed and one hit the 6,000ms audit cap. All 20 passed Rust/Python candidate-order parity and public-transition checks. The observed Macondo action fell outside the frozen 12-root slate on one position (19/20 actual-in-pool); the registered M484 gate required parity, not live-action inclusion. Findings therefore concern the frozen 12-root candidate slate.

Fifteen positions had a prior observed opponent play and were eligible across all five games. Thirteen posterior updates completed; two hit the 500ms inference budget and used an exactly shared uniform rack list in both arms. The analysis verified complete Rust/Python stable-ID/order parity for every root slate, including the one M310 value row that was truncated.

## Primary outcome

The treatment action was selected from 32 posterior-weighted rack worlds; the control action from 32 uniform worlds. Both were scored on independent 128-world posterior references using the native `legacy` full-depth-2 evaluator, with the frozen roots and common refill random streams.

Primary outcome: posterior-reference value of the posterior-selected pilot action minus the uniform-selected pilot action.

- 13 updated states across five game groups.
- Mean primary difference: **-0.153 points/state**.
- Game-cluster bootstrap 95% interval: **[-2.069, +1.971]**.
- Positive game groups: **2/5**.
- Preregistered signal required mean >=+0.5, at least 4/5 positive groups, and interval lower bound >0; all three criteria failed.
- Posterior/uniform pilot actions differed in 6/13 states; independent reference best actions differed in 5/13.
- Game means: +3.610, -0.487, +0.970, -3.229, -1.630.
- Total analysis time: 1,320.8s, under the 3,600-second cap.

This is a no-signal development screen, not proof that posterior beliefs never help. The action-switch frequency is higher under the production-aligned depth-2 reference than under M482's one-reply proxy (5/13 vs 1/15), but the selected posterior actions did not yield positive average reference advantage. Possible causes include posterior-model error, finite 32-world selection noise, or game-state heterogeneity; this five-group screen does not distinguish them. Do not run the conditional 20-game confirmation or tune world counts on these states.

## Reporting limitation

The preregistration requested paired world-level uncertainty. The runner retained candidate means but not the per-world reference returns, so this secondary uncertainty could not be calculated from the archived result. The five-game cluster interval and primary gate are still computed from the independent reference means, but they do not include rack-world Monte Carlo uncertainty. This is recorded as a reporting deviation; it cannot turn the failed primary gates into a screen signal. Any future study must persist per-world values before analysis. No thresholds or outcomes were changed after seeing data.

## Reproduction and artifacts

- Preregistration: `M-484_full_depth2_posterior_regret_preregistration.md`
- Collection/M310: `M-484-panel/`
- Collection freeze: `M-484_implementation_freeze.json`
- Analysis addendum/freeze: `M-484_analysis_addendum1.md`, `M-484_depth2_analysis_freeze.json`
- Raw progress: `M-484_depth2_posterior_regret_progress.jsonl`
- Complete results: `M-484_depth2_posterior_regret_results.json`
- Collector/evaluator: `mitsake/scripts/m484_public_state_collection.py`, `mitsake/scripts/m484_depth2_posterior_regret.py`

No production defaults, champion, or EX-182 court changed. Seeds 20268183-20268187 are consumed; next unreserved seed is 20268188.
