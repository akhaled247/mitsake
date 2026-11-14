# M-373: live Scrabble paired-return covariance diagnostic

## Question and hypothesis

M-371 calibrated paired confidence sequences in one bounded iid synthetic model. M-372 showed compute savings over independent-arm CS in that family, especially when candidate returns shared a same-sign factor. M-373 asks whether Mitsake's actual depth-2 return function exhibits useful paired variance reduction when top candidate actions are scored on the same legal hidden-opponent-rack world.

**H1:** On fresh NWL23 empty-bag roots with seven/eight combined rack tiles, the shared-world paired difference between top-12 candidate returns has lower sample variance than the independent-arm variance sum, `Var(X_i-X_j) < Var(X_i)+Var(X_j)`, for most candidate pairs. This is a mechanism/feasibility claim only. No confidence-sequence guarantee is asserted: the return's rigorous support bound is not yet established.

## Fresh observation cohort and provenance

- Reserve seeds `20266519-20266558` for exactly 40 serial observation games against M-357 `macondo-simming`, balanced seats; four-hour collection ceiling, no substitution or retry.
- Use NWL23 Rust panel/telemetry settings used in M-368. Record public actions and the search seat's own rack only. Run M-310 and require exact game/seat/opponent provenance and unseen-multiset checks before offline analysis.
- Select every search turn with empty bag and seven or eight combined rack tiles. Forced-pass roots or roots with fewer than two legal candidates are reported separately and do not enter paired-covariance summaries. Require at least eight complete candidate roots; otherwise report feasibility failure, no widening/replacement.
- This is not a strength panel and does not tune on candidate actions. The diagnostic candidate pool is the deterministic `equity_score_union` top 12; actual hidden rack is never used.
- Seed block is reserved before collection; next fresh strength seed after the block is `20266559`.

## Paired-world audit

- For each selected root, create 64 independently sampled legal opponent racks by uniform sampling without replacement within each rack from the public unseen multiset, with replacement across worlds. Record a deterministic world digest.
- For each of the deterministic `equity_score_union` top `min(12, legal candidate count)` actions (at least two), call the existing fixed-world native `legal_state` endgame diagnostic on each of the 64 sampled racks. With empty bag, the public unseen multiset is exactly the hidden opponent rack; this follows the legal-state continuation from that root move. Verify Rust/Python candidate-order parity, legality and unique actions, and complete 64×candidate-count coverage. Any error/timeout invalidates that root; no partial-root analysis.
- The Python bridge passes the position's public consecutive-zero count into the legal-state evaluator; it does not use hidden rack information. Its optional argument defaults to the `PublicView` value for backward compatibility.
- Primary pair descriptor: fraction of all candidate pairs with positive sample covariance and with paired-to-independent variance ratio `<1`, where `Var_ind = Var(X_i)+Var(X_j)` and `Var_pair = Var(X_i-X_j)`. Report medians and quantiles by root, action-score rank gap, and payoff difference.
- Also report minimum/maximum return, observed span, paired difference ranges, root runtime, and all failures. These are empirical ranges only, not certified bounds and not confidence-sequence evidence.
- For a paired sequence, use identical world indices across actions and verify 64 samples per candidate. No action elimination or move selection is applied.

## Decision and interpretation

- A mechanism signal requires median within-root fraction `Var_pair < Var_ind` above 0.5, with at least eight complete roots and no protocol failure. Otherwise conclude the synthetic variance advantage did not transfer broadly to these Scrabble states or the diagnostic was infeasible; diagnose root-level heterogeneity.
- Report root-level uncertainty by bootstrap over roots (10,000 resamples, seed `3730001`), not by treating 64 worlds or candidate pairs as independent root replicates.
- No use of M-367/M-368 positions for tuning. No confidence-bound stopping, production change, strength claim, candidate promotion, champion/default/EX-182/M-301 change.
- If supported, next work must derive a mathematically valid return bound and test anytime coverage on a distinct Scrabble-world generator before any adaptive elimination implementation.

## Caps and reproduction

M-373 effort cap: eight hours from preregistration timestamp. Collection at most four hours; M-310 plus selection and analysis at most two hours. If a cap prevents a complete cohort, record incomplete; do not infer from partial matches. No source code copied.

Collection command from `mitsake/`:

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20266519 --games 40 --experiment-id M-373-observation --macondo-opponent macondo-simming --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-373_paired_covariance_observation_20266519_40games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-373_paired_covariance_observation_20266519.jsonl --include-search-rack-in-turns --overwrite --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform
```

Run M-310 against this panel/trace before any offline root selection. The analysis script will be frozen and hashed before it reads the trace.

## Frozen implementation identity

Frozen before collection, 2026-11-08 09:40 UTC. Syntax compilation and analyzer `--help` succeeded. No M-373 trace was read during preparation.

| Component | SHA-256 |
| --- | --- |
| `mitsake/scripts/m373_paired_return_covariance.py` | `AD0923287F5C7699642BE21E362A3D683AA4E388FAD46CE43379F907845DC1B4` |
| `mitsake/scripts/m310_candidate_audit.py` | `BF6AF16954FFB99BEBD02AD61E1DED91DACC4FA785228ED4AEEA69DD08163F7A` |
| `mitsake/scripts/m310_live_data_audit.py` | `719C2135D712CCCE5A6983EA4010F6DC2C3A812DD6DCCFB309C1FC9204B5A124` |
| `mitsake/scrabble_engine/native_bridge.py` | `A9AFF60EFFD551B340C77ACDB6B7A661EDA907B1334651431856F210C1964665` |
| `mitsake/scrabble_native/src/search.rs` | `221CE104DE535CBA66688D34A200551A1B6A683E7E5AB760BBC1341183368D79` |
| `mitsake/scrabble_native/src/lib.rs` | `D2EB36196BDF64494CB93565FBD391EDE30A9DFD9C6B72C71D1EBD45FFBC2941` |
| Loaded `scrabble_native` CPython 3.13 Windows extension | `4D01767EE1C92EE2B628F941858AB1A85520DD2A680A5CA04E3E6E869A946E9C` |

## Post-collection analysis correction

The first analysis invocation read the completed, M-310-passing cohort and failed before writing an output artifact. It raised `IndexError` in the report formatter because it iterated 12 candidate records even when the preregistered candidate pool correctly contained `min(12, legal_count)` moves. NumPy also warned when the mean paired variance ratio had no defined values (all candidate variances zero). No result values were reviewed or retained from the failed invocation, and no roots, worlds, thresholds, metrics, or sampling choices were changed.

Corrected the formatter to iterate the actual candidate count and serialize an undefined all-zero-variance mean as `null`. This implements the already frozen candidate-count rule and makes the report represent the preregistered undefined case. `py_compile` and `--help` pass. The corrected analyzer SHA-256, frozen before the successful rerun, is `38E7355550163F8F19A08E979A7A219B07C7392E98AAACFEE3FED561FE791159`. The original pre-collection hash remains recorded above; the first failed invocation produced no JSON artifact.
