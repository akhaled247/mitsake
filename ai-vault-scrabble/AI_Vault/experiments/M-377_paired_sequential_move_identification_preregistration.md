# M-377: paired sequential move identification on fresh Scrabble roots

## Question and preregistered hypothesis

M-376 found strong positive covariance among candidate returns when the same public-conditional opponent-rack/draw worlds were used for each candidate. M-377 tests whether that correlation, combined with sequential elimination, improves root move identification at a fixed native-evaluation budget.

**H1:** On fresh NWL23 full-rack, bag-positive roots, paired sequential halving selects a lower-regret move than an independent-world, uniform fixed-budget baseline under the same 384 native evaluations per root.

This is a move-identification diagnostic. It does not test full-game strength, certify an online stopping rule, or authorize production changes.

## Cohort and seed policy

- Collect exactly 40 serial M-357 `macondo-simming` observation games on fresh seeds `20266679-20266718`, balanced seats, with the frozen M-357 search settings and telemetry including only the search seat's own rack. Four-hour collection ceiling; no substitution, retry, or seed replacement. The next fresh seed is `20266719`.
- Run M-310 first using experiment id `M-377-observation`. Require all 40 games valid, balanced, complete, and all public unseen-multiset checks passed with zero privacy violations.
- Select the earliest search-seat turn per game with bag count 1-20 and combined rack size 14 (7+7). Require at least 30 complete roots. Fewer than 30 is an underpowered design outcome; do not widen root eligibility or replace roots.
- Existing M-376 returns, roots, and worlds are development evidence only and are not inputs to the M-377 treatment, candidate selection, or holdout evaluation.

## Root candidate and world generation

- Use the existing deterministic Rust `equity_score_union` candidate pool; require exactly 12 unique legal candidates and exact Python/Rust order parity.
- At each root, sample opponent racks uniformly without replacement within a rack from the public unseen multiset. The residual unseen multiset is the draw bag. Evaluations use the existing native fixed-world `legal_state` depth-2 diagnostic and the frozen M-357 transition/evaluator.
- Discovery streams for every method are deterministically derived from the root seed/game/turn and method label. The holdout stream is separate from all discovery streams. Use identical holdout worlds across the 12 candidates so holdout regret uses paired comparisons; do not reuse discovery worlds for holdout.
- Cap each root at 240 seconds and M-310 plus root analysis at three hours. Timeout invalidates that root; no partial root metrics, retry, or replacement. Total M-377 effort cap is eight hours from registration.

## Four equal-budget discovery methods

Every method uses exactly 384 native candidate evaluations per root.

1. **Independent uniform:** 32 independent public-conditional worlds per candidate.
2. **Paired uniform:** 32 shared public-conditional worlds, evaluating all 12 candidates on each world.
3. **Independent sequential halving:** 384 evaluations across stages with 12, 6, 3, then 2 active candidates. The stages use 8, 16, 32, then 48 additional samples per active candidate; candidate worlds are independently sampled. At each stage, retain the highest empirical-mean `ceil(active/2)` candidates; break ties by original candidate index.
4. **Paired sequential halving:** the same stage schedule and tie rule, with each active set evaluated on a common sampled rack/draw world per round.

The three comparisons involving paired uniform/sequential methods are secondary and descriptive; they distinguish common-world coupling from sequential allocation. No confidence-sequence or false-elimination guarantee is claimed.

## Independent holdout and metrics

- Evaluate all 12 candidates on 256 fresh shared holdout worlds per root. The holdout oracle is the candidate with highest mean holdout value.
- For each method, report selected candidate, holdout simple regret (holdout oracle mean minus selected candidate mean), oracle-match indicator, evaluation count, and elapsed time.
- Primary contrast: paired sequential minus independent uniform holdout regret, averaged across complete roots. Bootstrap roots with replacement for 10,000 resamples, seed `3770001`.
- A diagnostic signal requires mean regret difference at most -2 points and the bootstrap 95% upper endpoint below zero. Otherwise H1 is not supported under this budget. Secondary contrasts are reported without additional promotion claims.
- Also report holdout estimates and their finite-sample limits; 256-world holdout maxima are noisy and are not exact game-theoretic values.

## Correctness, caps, and interpretation

Run the synthetic allocation smoke before collection: each of the four discovery schedules must perform exactly 384 calls and sequential halving must preserve deterministic tie-breaking. At each real root, verify public tile accounting, 12-candidate Rust/Python parity, legality/uniqueness, finite evaluator values, exact discovery evaluation counts, and independent holdout seed stream. Abort on any failure.

The result is restricted to selection regret under the current depth-2 diagnostic and the sampled root distribution. Even a positive result is not general strength evidence or a calibrated confidence guarantee. A negative result can reject this particular equal-budget racing design without rejecting paired sampling generally.

## External and prior evidence

M-376 preregistered and observed the covariance mechanism but did not test sequential choice. M-371/M-372 calibrated and compared paired empirical-Bernstein procedures only in bounded synthetic models; those results do not establish real Scrabble coverage. Yadav et al. (2026), [Using Common Random Numbers for Simulation-based Planning with Rollouts](https://arxiv.org/abs/2605.04732), motivates controlled coupling, while Wright and Ramsay (1979), [On the Effectiveness of Common Random Numbers](https://doi.org/10.1287/mnsc.25.7.649), cautions that common random numbers can also increase variance. M-377 measures selection regret rather than assuming transfer.

## Frozen implementation and reproduction

Implementation `mitsake/scripts/m377_paired_sequential_move_identification.py` SHA-256: `DADE1E601C7A97F926C8F9894B7D6849B81E3500E8E8D522DCF92BC5A25ECD17`. It passed `py_compile`, CLI `--help`, and a deterministic synthetic allocation/tie-break/deadline smoke before registration; no M-376 outcomes were used to tune it.

Frozen dependencies: panel runner `scripts/ex043_macondo_panel.py` `81F93667756AB738555C1847ED38E154941D978E6C828480099D1084E781C730`; M-310 audit `scripts/m310_live_data_audit.py` `719C2135D712CCCE5A6983EA4010F6DC2C3A812DD6DCCFB309C1FC9204B5A124`; candidate audit `scripts/m310_candidate_audit.py` `BF6AF16954FFB99BEBD02AD61E1DED91DACC4FA785228ED4AEEA69DD08163F7A`; native bridge `scrabble_engine/native_bridge.py` `A9AFF60EFFD551B340C77ACDB6B7A661EDA907B1334651431856F210C1964665`; Rust search `scrabble_native/src/search.rs` `221CE104DE535CBA66688D34A200551A1B6A683E7E5AB760BBC1341183368D79`; Rust library `scrabble_native/src/lib.rs` `D2EB36196BDF64494CB93565FBD391EDE30A9DFD9C6B72C71D1EBD45FFBC2941`; loaded CPython extension `4D01767EE1C92EE2B628F941858AB1A85520DD2A680A5CA04E3E6E869A946E9C`; `.tools/macondo-cgp-bot.exe` `AC5ACED7A012E834BDC17396C8F4D0B2846DF1798D6605F2A7EAEC4883B91264`.

Collect from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20266679 --games 40 --experiment-id M-377-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-377_paired_sequential_observation_20266679_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-377_paired_sequential_observation_20266679.jsonl --include-search-rack-in-turns --overwrite --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m310_live_data_audit.py --panel-json ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-377_paired_sequential_observation_20266679_40games.json --turn-jsonl ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-377_paired_sequential_observation_20266679.jsonl --experiment-id M-377-observation --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266679_M377.json
python scripts\m377_paired_sequential_move_identification.py --panel ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-377_paired_sequential_observation_20266679_40games.json --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-377_paired_sequential_observation_20266679.jsonl --integrity ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20266679_M377.json --output ..\ai-vault-scrabble\AI_Vault\experiments\M-377_paired_sequential_move_identification.json
```

No production defaults, champion, M-301, EX-182 promotion court, or Git history may be changed by this study.
