# EX-016 — Isolated common random numbers for root candidate comparison (HY-018 follow-up)

Status: **preregistered** 2026-10-13 session 19.

## Hypothesis

With **decision-local** opponent-rack sampling isolated from game RNG and from legacy `SearchAgent.rng`, reusing the same trial-index racks across root candidates (CRN) lowers ranking noise and improves paired spread vs `HeuristicAgent` by at least **8 points** over 40 games, with paired 95% CI lower bound **> 0**, without increasing mean decision wall time by more than **5%** vs the isolated control arm.

This is **not** a retest of EX-015. EX-015 toggled `pair_trial_samples` on the legacy per-agent RNG stream, reshuffling cross-turn consumption; EX-016 requires `--search-isolated-trial-sampling` on **both** arms.

## Mechanism

Per search decision (rollout path):

1. Build top-`candidates` from production equity ranking.
2. `decision_seed = mix(search_seed, decision_index)` (`search_sampling.py`).
3. **Control:** independent racks per `(candidate_id, trial)` via `independent_candidate_trial_rack` (order-independent).
4. **Treatment:** `paired_trial_racks` — one rack per trial index shared by all candidates.
5. Discard decision-local state after `choose()`; do not advance `Game.rng` or legacy `SearchAgent.rng` for isolated draws.

Utility `legacy`, reply `max_score`, `exact_endgame=True`, 6×4, ENABLE, `wespa_double`.

## Arms

| Arm | `isolated_trial_sampling` | `pair_trial_samples` |
| --- | --- | --- |
| Control | `True` (`--search-isolated-trial-sampling`) | `False` |
| Treatment | `True` | `True` (`--search-pair-trial-samples`) |

Production defaults remain `isolated_trial_sampling=False`, `pair_trial_samples=False`.

## Evaluation opponent

`HeuristicAgent` (same as EX-013–015).

## Match protocol

- 40 games, seed base `20261010`, alternate start (even index → agent A).
- `SCRABBLE_NATIVE=1` primary backend.
- Outputs (unique names):
  - `EX-016_search_vs_heuristic_isolated_control_2026-10-13.json`
  - `EX-016_search_vs_heuristic_isolated_treatment_2026-10-13.json`
- Record `agents.py`, `search_sampling.py` SHA-256, `git_head`, snapshot `research_snapshot_EX-016_*`.

## Profile gate (pre-match)

Three-position fixtures (`profile_search_three_positions.py`) for both arms, Python and native; verify equal `opponent_reply_generations` (6×4 per rollout decision) and document `sampling_seconds` / `sample_draws`.

## Sample size and stopping

Fixed **40** paired games; no interim extension or threshold changes.

## Primary metric

Paired spread delta **treatment − control** on `spread_a` (search seat as EX-014/015 pairing). Positive ⇒ treatment wins more spread.

## Secondary metrics

W/D/L, score rate, total wall seconds, wall-time ratio treatment/control, count of games with Δ≠0, mechanism probe (`EX-016_mechanism_probe_2026-10-13.json`): move-choice stability over 40 resample seeds on three fixed positions.

## Statistical analysis

Paired mean Δ, SE, 95% CI (normal approx, same as `benchmark.summarize` pairing script). Games are paired by `pairing_key` only; trajectories diverge after different moves — not state-matched twins.

## Runtime ceiling

Total wall for both arms combined ≤ **700 s** on this machine session; if exceeded, classify **invalid** (do not reinterpret).

## Adoption threshold

Adopt isolated CRN (`pair_trial_samples=True` with `isolated_trial_sampling=True`) only if:

1. Paired mean Δ ≥ **8**
2. 95% CI lower **> 0**
3. Wall ratio treatment/control ≤ **1.05**
4. Full pytest Python + native exit **0**

Otherwise keep production defaults (`pair_trial_samples=False`, `isolated_trial_sampling=False`).

## Invalid-run conditions

Config/hash mismatch vs prereg; overwrite of EX-015 JSON; isolated flag off on either arm; pytest failure; combined wall > ceiling.

## Control verification

Before treatment match, confirm isolated control completes 40 games and reply-generation budget matches treatment on profile fixtures. Legacy EX-015 control spreads are **not** required to match (different sampling stream); document isolated control mean spread in results.
