# EX-027 — Isolated shared-rack results

Disposition: **STOPPED_AT_RUNTIME_GATE** / **NO_ADOPT** (D-027). No 40-pair match. No treatment effect, confidence interval, or strength verdict. Champion defaults unchanged.

Preregistration was written and saved before the profile and before the prefix: `EX-027_isolated_shared_rack_preregistration.md`.

## Source

- Branch `main`, HEAD `bdd88d6c4705e34c7812fda6f9daf55fc2f2c643`, ahead of `origin/main` by 2. Tree was clean at that commit before EX-027 files. It is dirty after this session. No commit and no push.
- `agents.py` sha256 `196f8f0daa6d081674ace0c8753dabc1b75f54c2df781ec858b7bcabaefc709d`
- `search_sampling.py` sha256 `e568891e5cd2e55e5288ec91e06a89bb5dab09544c140a31179e02999eb4f6d1`
- `match_eval.py` sha256 `4015a80a3576395784e2926f57f511095003dee33480eb23b71ad9d9ee989202`
- `decision_trace.py` sha256 `54e5e83c7aea8f1ce83150e778b7dcc3f2d6ad73d40fb11445a000b03067277c`
- `scripts/profile_search_three_positions.py` sha256 `bef6b7cc6ca659a6ee308991b1ca743f5ed5595bebb2f932f551737bfeea4013`
- The earlier session note of HEAD `7991c7a` and a dirty tree was stale. EX-026 is inside `bdd88d6`.

## Sampling isolation

`tests/test_isolated_trial_sampling.py`: 19 passed, exit 0. Existing flags were used. No second sampler was added.

Covered: deterministic independent draws for a fixed decision seed, candidate id, and trial; deterministic shared draws for a fixed decision seed and trial; one multiset per trial across treatment candidates; trial indices that differ; sub-multiset draws of the right length; `SearchAgent.rng` and `Game.rng` unchanged in both isolated modes; legal scored moves and the exact-endgame hook unchanged by the flags; default flags leave the champion path; Python and native traces carry the same sample multisets and each selection matches `champion_selected_index`.

## Tests

- `python -m pytest -q --tb=line` exit 0. 197 collected. The progress line shows 2 skips and no failures.
- `SCRABBLE_NATIVE=1 python -m pytest --tb=line --override-ini addopts= -q` exit 0. **195 passed, 2 skipped**, 80.66 s.

## Profile

Same three fixtures and `choose()` timing as EX-016. Warmup is one untimed `generate_plays` per process. Reported wall is `SearchStats.wall_seconds`. Each arm is its own process. Reply generations are 24 on every fixture. Sample draws are 24 (control) and 4 (treatment). Depth 1. None of the three fixtures is exact-endgame eligible. Lexicon `enable1`, 168551 words.

| Backend | Arm | Σ wall (s) |
| --- | --- | --- |
| Python | control | 3.820 |
| Python | treatment | 2.335 |
| Native | control | 3.051 |
| Native | treatment | 2.192 |

## Prefix

Native, 4 games, seed base **20261310**, both arms isolated, treatment also pairs racks. `truncated_games=0`. `total_wall_seconds`: control **37.163**, treatment **48.731**.

Per-game walls (s): control 14.457, 8.949, 5.087, 8.670; treatment 19.629, 13.280, 5.397, 10.426.

| Estimator | Value |
| --- | --- |
| Combined prefix wall | 85.894 s |
| Point `× 10` | **858.9 s** |
| CV of the 8 game walls | **0.455** |
| Conservative `point × (1 + CV)` because CV > 0.15 | **1250.1 s** |

The conservative figure is above **1200 s**. The 40-pair match did not start.

Prefix W–D–L and spreads stay in the JSON for audit. They are a 4-game timing sample. They are not a paired strength estimate and they are not an adoption result.

## Adoption criteria

| Criterion | Result |
| --- | --- |
| 40 pairs complete | Not run |
| No turn-limit truncations on the match | Not run. Prefix truncations: 0 |
| Paired mean ≥ +8 | No estimate |
| 95% CI lower > 0 | No estimate |
| Combined match wall ≤ 1200 s | Not run. Prefix conservative projection 1250 s fails the stop |
| Pytest both backends | Pass |

## Decision

**No adoption** (D-027). `pair_trial_samples` and `isolated_trial_sampling` stay false. Do not treat the unadjusted 859 s figure as permission to run the match. Do not change trials or candidate count inside this id. Do not reuse seed 20261310 as a later strength sample.

## Artifacts

- `EX-027_isolated_shared_rack_preregistration.md`
- `EX-027_isolated_shared_rack_results.md`
- `profile_EX-027_isolated_control_2026-10-14_python.json`
- `profile_EX-027_isolated_treatment_2026-10-14_python.json`
- `profile_EX-027_isolated_control_2026-10-14_native.json`
- `profile_EX-027_isolated_treatment_2026-10-14_native.json`
- `EX-027_prefix_isolated_control_2026-10-14.json`
- `EX-027_prefix_isolated_treatment_2026-10-14.json`
