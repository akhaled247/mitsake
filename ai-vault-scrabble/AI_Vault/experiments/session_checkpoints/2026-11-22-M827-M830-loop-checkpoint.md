# M827-M830 research checkpoint

## Verified champion and competitive baseline

- Global champion remains `champion-guarded-legacy-depth1`; production defaults and promotion rules are unchanged.
- Last valid competitive screen cited by the active project state is M794, which missed advancement. M795/M796 did not produce strategic outcomes after the host entered Modern Standby; the full M796 panel host constraint remains unresolved.
- M827-M830 were local diagnostic experiments only. None called Macondo, reserved an official Macondo seed, or establishes stronger play.
- M815 has not resolved whether the NASPA/NWL23 license covers ephemeral Colab processing. Continue using licensed NWL23 locally only; do not send it to a cloud runner.

## Closed experiments

- **M827:** 5,000 synthetic replicates/family. Cross-fitted rack-feature controls passed the aligned and robustness gates, but this was not Scrabble evidence. See `experiments/M-827_disposition.md` and the checksummed progress/results/manifest.
- **M828:** six fresh reachable roots, 320 common hidden-rack worlds/root, 100.79s. Cross-fit increased centered held-out contrast MSE 8.42%; only 1/6 roots improved. Close this exact estimator/features/budget without tuning or cohort reuse. See `experiments/M-828_disposition.md`.
- **M829:** six roots captured, then infrastructure stop before rack-world sampling because the parity helper truncated one support to 12 while full `equity_score_union` had 15. Zero depth-two rollout evaluations. Retire 8290101-8290200. See failure record and disposition.
- **M830:** seed-free full-support preflight passed; six new roots, 256 common worlds/root, 188.8s. Pareto and equity-score supports selected identical actions on all six; held-out delta 0, treatment won 0/6, median support-prep ratio 3.40x. Close this exact score/leave/exposure support rule. See disposition and action identity audit.

## M831 active preregistration

Test fixed blank-count stratification of hidden opponent racks with exact hypergeometric weights. The first stage is synthetic only: 5,000 paired replicates in blank-aligned, null, and misspecified nonlinear families; 64 worlds/arm; frozen bias, regret, and contrast-MSE gates. A pass would permit only a new fresh-root diagnostic. The external transfer and alternative-family slate are in `experiments/M-831_research_slate.md`; preregistration is `experiments/M-831_blank_stratified_sampling_preregistration.md`.

### Exact next actions

1. Implement `m831_blank_stratified_sampling.py` from the frozen preregistration, including exact hypergeometric stratum probabilities, conditional rack sampler, brute-force small-bag oracle, fixed-seed JSON, write-once outputs, and a 300-second cap.
2. Run preflight, freeze implementation/preregistration hashes, execute the one synthetic seed once, audit the manifest, and record pass/fail in the vault.
3. Only if all frozen gates pass, register M832 using new reachable NWL23 roots and an independent world reference. Otherwise close this exact partition and choose another family.

## Integrity and reproduction

M827-M830 manifests include byte counts and SHA-256 digests; all declared files were checked after M830. M830 source freeze v05 covers its final runner and amendments. M830 focused tests were `test_search_candidate_pool.py` and `test_rust_union_candidate_parity.py` (28 passed). No code was committed or pushed.

Verify a completed manifest from repository root with Python: load each manifest's `files`, hash each listed repository-relative path with SHA-256, and compare both `bytes` and `sha256`. The M830 one-shot runner must not be rerun; its seeds and positions are retired.


## Continuation correction (2026-11-22, M831 closed)

M831 completed its synthetic fixed blank-count stratification test. It had a positive aligned regret signal and passed null robustness, but contrast-MSE reduction was 13.33%, below the 15% preregistered gate. No real-root test is authorized. Current continuation is M832 adaptive, action-contrast-aware Neyman/MC-UCB allocation; see `2026-11-22-M831-synthetic-gate-miss.md` and `M-832_research_slate.md`.
