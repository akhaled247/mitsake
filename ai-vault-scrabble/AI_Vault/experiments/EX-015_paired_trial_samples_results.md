# EX-015 — Paired trial samples results

Status: **inconclusive** (session 18, 2026-10-13). Default `pair_trial_samples=False` unchanged.

## Source

- `git_head`: `5365d37c90b3f7c6a443c2c637227797fca8c586` (dirty tree; treatment not in commit).
- `agents.py` SHA-256: `074d4d8197ff86a51c98ef492f1acb3790334101406175a0f4f426c2dd679bd5`.
- Profile: `profile_search_three_positions_2026-10-13_session18_python.json`, `profile_search_three_positions_2026-10-13_session18_native.json`.
- Snapshot: `research_snapshot_2026-10-13_session18_2026-10-13_152528/`.

## Tests

- `python -m pytest -q --tb=line` exit 0 (two skips).
- `SCRABBLE_NATIVE=1` same command exit 0.

## Match (40 pairs, seed 20261010, native, 6×4, legacy rollout)

| Arm | `pair_trial_samples` | W–D–L | Mean spread | Wall (s) |
| --- | --- | --- | --- | --- |
| Control | false | 17–0–23 | −30.95 | 261.64 |
| Treatment | true | 19–0–21 | −1.00 | 291.52 |

Control spreads match EX-014 control (40/40 identical).

### Paired analysis (treatment − control spread_a)

| n | Games with Δ≠0 | Mean Δ | SE | 95% CI | Wall ratio |
| --- | --- | --- | --- | --- | --- |
| 40 | 40 | +29.95 | 22.11 | −13.38 to +73.28 | 1.114 |

Treatment activates on every search rollout decision (`pair_trial_samples=True` on the search seat only).

## Preregistered adoption

| Criterion | Required | Observed |
| --- | --- | --- |
| Mean paired Δ | ≥ 8 | +29.95 |
| 95% CI lower | > 0 | −13.38 |
| Wall ratio | ≤ 1.05 | 1.114 |

**Not adopted.** CI includes zero; wall-time gate failed. The large point estimate and 40/40 game trajectory changes reflect reshuffled `SearchAgent.rng` consumption across the whole game, not a localized ranking fix — interpret cautiously.

## Decision

**Inconclusive** for strength claims. Mechanism is plausible but evidence is not statistically defensible at n=40 and latency rose ~11%. Do not enable by default (D-017).
