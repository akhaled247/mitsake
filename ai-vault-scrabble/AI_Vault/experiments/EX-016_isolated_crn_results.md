# EX-016 — Isolated CRN results

Status: **reject** (session 19, 2026-10-13). Production defaults unchanged.

## Source

- `git_head`: `5365d37c90b3f7c6a443c2c637227797fca8c586` (dirty tree).
- `agents.py` SHA-256: `ff577f1ed45c49d44d73b3bb4d8c58898ad6570cdd28c00c040afd56220c9d62`.
- `search_sampling.py` SHA-256: `e568891e5cd2e55e5288ec91e06a89bb5dab09544c140a31179e02999eb4f6d1`.
- Snapshot: `research_snapshot_EX-016_2026-10-13_154541/`.
- Prereg: `EX-016_isolated_crn_preregistration.md`.

## Tests (pre-match gate)

- `python -m pytest -q --tb=line` exit **0** (2 skips).
- `SCRABBLE_NATIVE=1` same command exit **0**.

## Profile (three positions, 6×4, isolated on both arms)

| Backend | Arm | Σ wall (3 pos) | Σ sampling | Σ reply gens |
| --- | --- | --- | --- | --- |
| Python | control | 3.82 s | 0.006 s | 72 |
| Python | treatment (CRN) | 2.74 s | 0.0007 s | 72 |
| Native | control | 2.03 s | 0.005 s | 72 |
| Native | treatment | 2.23 s | 0.0008 s | 72 |

Artifacts: `profile_EX-016_isolated_control_2026-10-13_{python,native}.json`, `profile_EX-016_isolated_treatment_2026-10-13_{python,native}.json`. Reply generations equal; CRN only reduces `sample_draws` (4 vs 24).

## Match (40 games, seed 20261010, native, isolated both arms)

| Arm | `pair_trial_samples` | W–D–L | Mean spread | Wall (s) |
| --- | --- | --- | --- | --- |
| Isolated control | false | 17–1–22 | +1.60 | 501.83 |
| Isolated treatment (CRN) | true | 23–0–17 | −0.65 | 449.86 |

JSON: `EX-016_search_vs_heuristic_isolated_control_2026-10-13.json`, `EX-016_search_vs_heuristic_isolated_treatment_2026-10-13.json`.

### Paired analysis (treatment − control `spread_a`)

| n | Δ≠0 | Mean Δ | SE | 95% CI | Wall ratio |
| --- | --- | --- | --- | --- | --- |
| 40 | 39 | −2.25 | 16.72 | −35.03 to +30.53 | 0.896 |

Positive Δ would favor treatment; observed mean is negative.

## Mechanism (`EX-016_mechanism_probe_2026-10-13.json`, 40 resample seeds)

| Position | Control unique choices | Treatment unique choices |
| --- | --- | --- |
| opening_seed7 | 6 | 3 |
| after_one_greedy_opening | 5 | 2 |
| empty_bag_8_rack_tiles | 1 | 1 |

CRN reduced move-choice dispersion under resampled seeds on two midgame fixtures but did not stabilize to a single choice; endgame fixture already stable.

## Preregistered adoption

| Criterion | Required | Observed |
| --- | --- | --- |
| Mean paired Δ | ≥ 8 | −2.25 |
| 95% CI lower | > 0 | −35.03 |
| Wall ratio | ≤ 1.05 | 0.896 |
| Pytest | pass | pass |
| Combined wall | ≤ 700 s | **951.68 s** (invalid per runtime ceiling) |

## Deviations

- Combined match wall exceeded preregistered 700 s ceiling (machine/session slower than budget); strength conclusions already fail adoption gates.

## Interpretation

- **EX-015 confound:** legacy `pair_trial_samples` drew from `SearchAgent.rng`, consuming fewer shuffles per decision than control and desynchronizing the shared agent RNG stream from move 1; paired games were not comparable as a localized ranking tweak.
- **Isolated control** is a different search policy than legacy EX-014/015 control (order-independent decision-local draws); mean spread +1.6 vs legacy −30.95 is not a CRN effect.
- **Isolated CRN** did not improve paired spread; mechanism probe shows modest reduction in choice multiplicity only.

## Decision

**Reject** isolated CRN for default or opt-in priority (D-018). Do not enable `pair_trial_samples` without isolated sampling; keep both flags false in production.
