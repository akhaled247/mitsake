# M-376: corrected full-rack bag-positive shared-world covariance study

## Question and preregistered hypothesis

M-373 showed that empty-bag states contain no hidden-rack uncertainty: all public unseen tiles are in the opponent's rack. M-376 tests the same mechanism on states where tiles remain in the bag.

**H1:** On fresh NWL23 roots with bag count 1–20 and 14 combined rack tiles (both racks full at seven tiles each), evaluating the same legal candidate moves on shared opponent-rack/draw worlds yields lower paired-difference variance than independent-arm variance for a majority of candidate pairs on a majority of roots.

This is a descriptive mechanism study only. It does not test adaptive stopping, confidence-sequence coverage, move choice, or general playing strength. No certified utility bound is asserted.

## Cohort and seed policy

- Collect exactly 40 serial M-357 `macondo-simming` observation games, balanced seats, seeds `20266639-20266678`; four-hour collection ceiling, no substitution or retry. This is a fresh study with corrected root eligibility after M-374 was interrupted and M-375 passed M-310 but had zero roots because of its 7/8 combined-rack filter. M-375 supplied only a public-telemetry feasibility count: 107 turns met bag 1?20 and combined rack size 14 across all 40 games. No candidate return, covariance, or move-quality outcome from M-375 was examined or reused. M-376 uses fresh seeds; M-375 is development-only for root eligibility.
- Preserve the established NWL23 Rust panel telemetry and M-357 search settings. Record public actions and the search seat's own rack only.
- Run M-310 first. Require exact 40-game seed/index mapping, balanced seats, complete trace coverage, all unseen-multiset checks, and zero privacy violations. Any integrity failure stops analysis; no exclusions or seed replacement.
- The next fresh seed after this block is `20266679`.

## Root selection

- Consider every search-seat turn with bag count 1–20 and combined rack sizes equal to 14 (seven tiles in each rack).
- Select the earliest eligible turn by turn index in each game. This gives at most one root per game and keeps root-level bootstrap units independent across games.
- Derive unseen tiles from the public board and the search seat's recorded rack. Require `unseen_count == opponent_rack_size + bag_count`; never read or use the actual opponent rack.
- Require at least eight selected roots and at least eight complete roots. No widening, replacement, or fallback roots.

## Paired-world diagnostic

- At each selected root, rank legal moves using the deterministic Rust `equity_score_union` pool and retain the top `min(12, legal_count)`; require at least two. Verify exact Rust/Python candidate-order parity, legality, and uniqueness.
- Sample 64 opponent racks uniformly without replacement within each rack from the public unseen multiset, with replacement across worlds. The residual multiset after removing the sampled rack is the draw bag. Require at least eight distinct sampled rack multisets per root; otherwise mark the root incomplete and do not replace it.
- For each candidate, call the existing native fixed-world `legal_state` diagnostic with the same opponent rack and the same per-world deterministic seed used for all candidate actions. Require 64 finite returns per candidate and record complete paired panels, world digests, and empirical ranges.
- Enforce a 120-second per-root analysis ceiling. A timeout or protocol error invalidates that root; no partial-root summaries.

## Metrics and decision

- For each root and candidate pair `(i,j)`, calculate covariance, correlation when defined, `Var(X_i-X_j)`, independent-arm variance sum `Var(X_i)+Var(X_j)`, their ratio, mean difference, and empirical paired-difference span.
- The root descriptor is the within-root fraction of candidate pairs for which covariance is positive and the paired-to-independent variance ratio is `<1` (equivalent when both variances are nonzero). Report positive-covariance and ratio fractions separately, plus per-root return ranges, unique rack-world count, and runtime.
- Primary summary: median root descriptor across complete roots. Bootstrap the median over roots using 10,000 resamples and seed `3760001`.
- A mechanism signal requires at least eight complete roots and median descriptor `>0.5`, with no protocol failure. Otherwise conclude the M-372 synthetic efficiency signal did not transfer broadly to this bag-positive Scrabble return diagnostic, or classify infeasibility if too few roots/worlds complete. Do not claim a strength change or confidence guarantee.

## Caps, contamination, and reproduction

M-376 effort cap: eight hours from registration. Collection cap: four hours. M-310 plus root selection and analysis cap: two hours. Do not alter thresholds after seeing data. M-373 established empty-bag degeneracy. M-375 was used only for the public-state root-eligibility feasibility count; no M-375 candidate-return, covariance, or move-outcome is used in M-376.

Collection command from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20266639 --games 40 --experiment-id M-376-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-376_paired_covariance_observation_20266639_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-376_paired_covariance_observation_20266639.jsonl --include-search-rack-in-turns --overwrite --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
```

Run `scripts/m310_live_data_audit.py` on the panel and trace before root extraction. Then run `python scripts/m376_bag_positive_return_covariance.py` from `mitsake/`; global Python is used because the adjacent AI Vault venv lacks NumPy. No strength, production, champion, EX-182, or M-301 changes are authorized by this diagnostic.

## Frozen implementation identity

Frozen 2026-11-08 19:10 UTC before any M-376 data collection or analysis. M-374 partial data and M-375 candidate returns are not inputs. The analyzer and cohort validator are exact M-375 protocol copies parameterized for this experiment ID, fresh seed block, RNG seed, and the corrected rack-size eligibility (`sum(rack_sizes_before)==14`). All other estimator thresholds are unchanged.

| Component | SHA-256 |
| --- | --- |
| `mitsake/scripts/m376_bag_positive_return_covariance.py` | `9F10671E2F686E032DDE123D2E4CFB94343DDD21E85AD28962DD6EB7748DD81F` |
| `mitsake/scripts/ex043_macondo_panel.py` | `81F93667756AB738555C1847ED38E154941D978E6C828480099D1084E781C730` |
| `mitsake/scripts/m310_live_data_audit.py` | `719C2135D712CCCE5A6983EA4010F6DC2C3A812DD6DCCFB309C1FC9204B5A124` |
| `mitsake/scripts/m310_candidate_audit.py` | `BF6AF16954FFB99BEBD02AD61E1DED91DACC4FA785228ED4AEEA69DD08163F7A` |
| `mitsake/scrabble_engine/native_bridge.py` | `A9AFF60EFFD551B340C77ACDB6B7A661EDA907B1334651431856F210C1964665` |
| `mitsake/scrabble_native/src/search.rs` | `221CE104DE535CBA66688D34A200551A1B6A683E7E5AB760BBC1341183368D79` |
| `mitsake/scrabble_native/src/lib.rs` | `D2EB36196BDF64494CB93565FBD391EDE30A9DFD9C6B72C71D1EBD45FFBC2941` |
| Loaded `scrabble_native` CPython 3.13 Windows extension | `4D01767EE1C92EE2B628F941858AB1A85520DD2A680A5CA04E3E6E869A946E9C` |
| `.tools/macondo-cgp-bot.exe` | `AC5ACED7A012E834BDC17396C8F4D0B2846DF1798D6605F2A7EAEC4883B91264` |


## External mechanism notes frozen before data

- Yadav et al. (2026), [Using Common Random Numbers for Simulation-based Planning with Rollouts](https://arxiv.org/abs/2605.04732), arXiv:2605.04732, submitted 2026-05-06. Mechanism: use shared random inputs for comparing action values, with a depth-dependent coupling that shares randomness after the compared policies coincide; their proof depends on a finite-horizon MDP and agreement of policies after a specified depth, and their tests include synthetic tasks and Ludo. Transfer hypothesis: if Scrabble candidate trajectories tend to reconverge to the same continuation policy/state at later rollout depth, stage-aware synchronized rack/draw randomness could reduce variance in pairwise action differences. This diagnostic tests only whether current whole-world shared sampling yields beneficial covariance; it does not establish the paper's assumptions or guarantee. Smallest later experiment: compare distribution-preserving global shared worlds against depth/event-keyed coupling on fixed legal roots, audit marginal equality and paired-difference variance, then held-out roots.
- Kleijnen (1988), [Analyzing Simulation Experiments with Common Random Numbers](https://doi.org/10.1287/mnsc.34.1.65), Management Science 34(1), 65-74. Mechanism: analyze shared-random-number replications with a general non-diagonal covariance matrix rather than assuming a fixed covariance pattern. Transfer: report the observed full candidate covariance matrix and root-stratified quantities; do not treat the CRN label itself as evidence of variance reduction.
- Wright and Ramsay (1979), [On the Effectiveness of Common Random Numbers](https://doi.org/10.1287/mnsc.25.7.649), Management Science 25(7), 649-656. Their inventory-model experiments show CRN can induce negative response correlation and increase variance. Falsifiable consequence: M-376 may have a median pairwise variance-saving fraction at or below .5, or show substantial harmful pairs even if some roots benefit.

Sources were accessed 2026-11-08. No source code is copied; the 2026 arXiv work is treated as a preprint, not a Scrabble result.


Analyzer reproduction command from `mitsake/`, only after the full cohort passes M-310:

```powershell
python scripts/m376_bag_positive_return_covariance.py --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-376_paired_covariance_observation_20266639_40games.json --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-376_paired_covariance_observation_20266639.jsonl --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266639_M376.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-376_bag_positive_return_covariance.json
```
