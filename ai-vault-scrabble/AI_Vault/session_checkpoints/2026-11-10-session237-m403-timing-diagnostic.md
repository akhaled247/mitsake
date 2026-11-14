# Session 237 checkpoint — M-403 timing diagnostic

## Verified baseline and authority

- Current champion/defaults/EX-182 are unchanged. M-402 fresh screen remains a no-go: both M-310 audits passed, but treatment missed the non-crushing gate and differed from control compute by -15.2%.
- No new game seeds were used in M-403; next fresh seed pointer remains 20267130.
- M-403 is timing/compute diagnosis only. No move-quality, strength, or promotion inference.

## M-403 result

- Five eligible states from the M-402 control trace; 25 complete interleaved pairs; two excluded warm-ups. The first attempt had one control warm-up and failed before measured pairs due a runner assumption about optional root-ID telemetry. It is preserved; preregistration amended before measurement; resumed with one treatment warm-up. No pair retry or replacement.
- Primary mean of state medians: +1,523.7ms treatment-minus-control; median +678.2ms; descriptive five-game bootstrap 95% [-198.4,+4,345.6]. Three states slower, two faster.
- State 3 posterior update consumed 9.69–10.51s on all five treatment repetitions, leaving 0–6.8ms native search and zero full depth-2 calls; control made 768 calls per repetition in about 3.2s. Other state posterior medians were 105–234ms. State 0 also showed deadline effects; state 4 exceeded the six-second deadline in both arms.
- Interpretation: posterior cost is strongly state-dependent and can catastrophically exceed the decision budget. This is a plausible mechanism behind M-402 compute mismatch, but prevalence is unknown. Keep posterior opt-in.

## Artifacts

- Preregistration/amendment: `experiments/M-403_identical_state_compute_preregistration.md`
- Amended source/input freeze: `experiments/M-403_implementation_freeze_amended.json`
- Results: `experiments/M-403_identical_state_compute_results.md`, amended JSON/progress, analysis manifest
- Preserved initial no-pair progress: `experiments/M-403_identical_state_compute_results.json.progress.jsonl`
- Runner: `mitsake/scripts/m403_identical_state_compute_diagnostic.py`

## Next experiment

M-404 tested one-rack batches and a 500ms cutoff on the same five development states. Nine focused tests passed before freeze. All 25 updates fell back; state 3 posterior time dropped from ~10.1s to 650ms and restored all 768 full depth-2 calls, but other states paid ~500ms versus 106–232ms for fixed-64 updates. Single-rack overhead failed the practical gate.

Next: preregister four-rack batching under the same cutoff, still development-only on these states. Use fresh public transitions only after feasibility passes. Keep all defaults unchanged pending the frozen promotion court.

## Reproduction

From `mitsake/` run `..\.venv\Scripts\python.exe scripts\m403_identical_state_compute_diagnostic.py` with the `--trace`, `--audit`, `--output ...results_amended.json`, and `--failed-attempt ...results.json` arguments in the results report. M-403 and M-404 pairs are complete; do not rerun them. M-404 artifacts are in `experiments/M-404_bounded_softmax_posterior_results.md`, its JSON/progress, `M-404_analysis_manifest.json`, and `M-404_implementation_freeze.json`. Seed pointer remains 20267130; champion/default/EX-182 unchanged.

## M-405 result and continuation

- Four-rack batches completed all 64 particles on all ordinary states, but added 175–180ms posterior time vs the fixed one-call path, failing the registered +100ms ordinary-state gate. On state 3, four proposals then fallback bounded posterior work to 635ms and restored all 768 full depth-2 calls. No strength inference.
- M-405 results/report/freeze/manifest: `experiments/M-405_four_rack_batch_results.md`, result/progress JSON, `M-405_implementation_freeze.json`, `M-405_analysis_manifest.json`.
- Next research: one native call with deadline checks between rack computations, eliminating repeated Python/native dispatch. Preserve exact fixed-64 parity when complete; discard all partial results on timeout. Fresh cohort only after timing/validity feasibility. Seed pointer 20267130; defaults/champion/EX-182 unchanged.

## M-406 result and next confirmation

- Single native call with 500ms per-update budget passed both feasibility gates. All ordinary-state updates completed 64 particles in 5/5 repetitions with posterior time within 9ms of fixed control. State 3 safely fell back within 643ms max and restored all 768 full depth-2 calls. Focused exact-parity and incomplete-return tests passed after rebuilding the Rust release extension.
- Results/report/manifest/freeze: `experiments/M-406_native_deadline_posterior_results.md`, JSON/progress, `M-406_analysis_manifest.json`, `M-406_implementation_freeze.json`.
- Next: preregister a fresh paired Macondo screen M-407 with seeds 20267130–20267134, same M-402 settings and gates, candidate opt-in native budgeted posterior, both M-310 audits. Seed pointer advances only under preregistered process. Keep defaults/champion/EX-182.


## M-407 result and continuation

- Fresh seeds 20267130?20267134, both panels completed 5/5 without truncation; M-310 passed 56/56 control and 59/59 treatment unseen checks, no exclusions/privacy violations.
- Treatment mean spread +35.8, score rate .60 passed non-crush. Paired deltas [+11,+1,+30,+41,+180], mean +52.6, t95 [-37.9,+143.1]. Compute failed: 4,804.7ms vs 5,448.7ms control (-11.82%; allowed +/-5%). No strength inference, no conditional panels; seeds spent, next seed pointer 20267135.
- Results/report/freeze/manifest: `experiments/M-407_native_budgeted_posterior_fresh_screen_results.md`, panels/traces, M-310 audits, `M-407_implementation_freeze.json`, `M-407_analysis_manifest.json`.
- Next: preregister a retrospective public-trace-only compute decomposition on these arms. It is diagnostic, not independent confirmation or strength analysis. Then choose a fresh, materially distinct experiment; do not threshold-tune or reuse seeds. Champion/default/EX-182 unchanged.


## M-408 result and M-409 continuation

- Numeric-only retrospective analysis; trace/panel counts reconciled (56/59), total elapsed discrepancy 3.2ms/arm. Treatment added 11.84s posterior but used 32.10s less native search and 1.38s less residual time, totaling 21.65s less. About 18.4s of gap was in public low-bag turns. Trajectory explanation is non-causal; M-407 no-go unchanged.
- Results: `experiments/M-408_m407_compute_decomposition_results.md`, JSON, preregistration, `M-408_implementation_freeze.json`, `M-408_analysis_manifest.json`.
- Next: preregister M-409 development-only deadline-aware root-search continuation to use remaining decision clock on uncertain moves, with fixed 6,000ms ceiling, correctness/stopping checks and equal-compute criteria. Seed pointer 20267135; defaults/champion/EX-182 unchanged.
