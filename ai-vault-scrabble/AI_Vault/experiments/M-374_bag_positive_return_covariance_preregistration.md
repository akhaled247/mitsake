# M-374: paired-return covariance on bag-positive Scrabble roots

## Question and preregistered hypothesis

M-373 showed that empty-bag states contain no hidden-rack uncertainty: all public unseen tiles are in the opponent's rack. M-374 tests the same mechanism on states where tiles remain in the bag.

**H1:** On fresh NWL23 roots with bag count 1–20 and seven or eight combined rack tiles, evaluating the same legal candidate moves on shared opponent-rack/draw worlds yields lower paired-difference variance than independent-arm variance for a majority of candidate pairs on a majority of roots.

This is a descriptive mechanism study only. It does not test adaptive stopping, confidence-sequence coverage, move choice, or general playing strength. No certified utility bound is asserted.

## Cohort and seed policy

- Collect exactly 40 serial M-357 `macondo-simming` observation games, balanced seats, seeds `20266559-20266598`; four-hour collection ceiling, no substitution or retry.
- Preserve the established NWL23 Rust panel telemetry and M-357 search settings. Record public actions and the search seat's own rack only.
- Run M-310 first. Require exact 40-game seed/index mapping, balanced seats, complete trace coverage, all unseen-multiset checks, and zero privacy violations. Any integrity failure stops analysis; no exclusions or seed replacement.
- The next fresh seed after this block is `20266599`.

## Root selection

- Consider every search-seat turn with bag count 1–20 and combined rack sizes equal to 7 or 8.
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
- Primary summary: median root descriptor across complete roots. Bootstrap the median over roots using 10,000 resamples and seed `3740001`.
- A mechanism signal requires at least eight complete roots and median descriptor `>0.5`, with no protocol failure. Otherwise conclude the M-372 synthetic efficiency signal did not transfer broadly to this bag-positive Scrabble return diagnostic, or classify infeasibility if too few roots/worlds complete. Do not claim a strength change or confidence guarantee.

## Caps, contamination, and reproduction

M-374 effort cap: eight hours from registration. Collection cap: four hours. M-310 plus root selection and analysis cap: two hours. Do not alter thresholds after seeing data. M-373 is used only to correct the empty-bag design; its outcomes, roots, and sampled worlds are not reused for M-374.

Collection command from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20266559 --games 40 --experiment-id M-374-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-374_paired_covariance_observation_20266559_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-374_paired_covariance_observation_20266559.jsonl --include-search-rack-in-turns --overwrite --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
```

Run `scripts/m310_live_data_audit.py` on the panel and trace before root extraction. Then run `python scripts/m374_bag_positive_return_covariance.py` from `mitsake/`; global Python is used because the adjacent AI Vault venv lacks NumPy. No strength, production, champion, EX-182, or M-301 changes are authorized by this diagnostic.

## Frozen implementation identity

Frozen 2026-11-08 12:38 UTC, before any M-374 data collection or analysis. The analyzer compiles and `--help` succeeds. M-373 data were not loaded into this analyzer.

| Component | SHA-256 |
| --- | --- |
| `mitsake/scripts/m374_bag_positive_return_covariance.py` | `38591B9C12C58F46919A8D372E85B08B3B97776DAA0B8851A100CD93DAC975BC` |
| `mitsake/scripts/ex043_macondo_panel.py` | `81F93667756AB738555C1847ED38E154941D978E6C828480099D1084E781C730` |
| `mitsake/scripts/m310_live_data_audit.py` | `719C2135D712CCCE5A6983EA4010F6DC2C3A812DD6DCCFB309C1FC9204B5A124` |
| `mitsake/scripts/m310_candidate_audit.py` | `BF6AF16954FFB99BEBD02AD61E1DED91DACC4FA785228ED4AEEA69DD08163F7A` |
| `mitsake/scrabble_engine/native_bridge.py` | `A9AFF60EFFD551B340C77ACDB6B7A661EDA907B1334651431856F210C1964665` |
| `mitsake/scrabble_native/src/search.rs` | `221CE104DE535CBA66688D34A200551A1B6A683E7E5AB760BBC1341183368D79` |
| `mitsake/scrabble_native/src/lib.rs` | `D2EB36196BDF64494CB93565FBD391EDE30A9DFD9C6B72C71D1EBD45FFBC2941` |
| Loaded `scrabble_native` CPython 3.13 Windows extension | `4D01767EE1C92EE2B628F941858AB1A85520DD2A680A5CA04E3E6E869A946E9C` |
| `.tools/macondo-cgp-bot.exe` | `AC5ACED7A012E834BDC17396C8F4D0B2846DF1798D6605F2A7EAEC4883B91264` |
