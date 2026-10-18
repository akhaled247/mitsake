# EX-071 — Trials 8 vs champion 4 (depth-1, heuristic panel)

Status: **preregistered** before probe.

## Hypothesis (Lane 1 / P2-ENGINE-STRENGTH)

Monte Carlo rollout value in a hidden-rack POMDP has variance ∝ 1/√N for N independent trials (standard MC theory). Raising **trials 4→8** with fixed candidates=6 and depth-1 reduces estimator noise without deepening the tree; paired Δspread vs control should improve P0-style panels if variance—not bias—limits strength.

**Cross-discipline note:** Analogous to increasing particle count in SMC or more rollouts in MCTS leaf evaluation; we test one knob only (no `pair_trial_samples` change; closed per D-017–D-018).

## Baseline (control arm)

Champion search: `candidates=6`, `trials=4`, `exact_endgame=True`, `reply_eval=max_score`, `rollout_utility=legacy`, `rollout_depth=1`, guard on, sampling flags false.

## Treatment (single intervention)

| Parameter | Control | Treatment |
| --- | --- | --- |
| `trials` | 4 | **8** |

All other search kwargs identical.

## Seeds

Registered in `docs/plan/benchmark-seeds.md`:

| Stage | `base_seed` | `games` | Game seeds |
| --- | --- | --- | --- |
| SC-RUN probe | `20262131` | 4 | `20262131` … `20262134` |
| Prefix | `20262131` | 10 | `20262131` … `20262140` |
| Main | `20262131` | 40 | `20262131` … `20262170` |

Not on forbidden list; distinct from P0 `20261601`, EX-044 `20261721`, S4 Macondo blocks.

## Protocol

Paired on identical `(game_seed, starting seat)`. Agent A = `search`, B = `heuristic`. Engine: **`SCRABBLE_ENGINE=rust`**.

| Stage | Gate |
| --- | --- |
| Probe | Conservative 40-game wall ≤ **1200 s** (EX-027 CV rule) or **STOP_AT_RUNTIME_GATE** |
| Prefix | Paired mean Δspread **≥ +5.0** to continue to main; **≤ 0** → SC-INT reject |
| Main | Only if prefix passes |

## Runtime estimator

`point = 10 × (control_probe_wall + treatment_probe_wall)`; CV on eight per-game walls; if CV > 0.15 then `conservative = point × (1 + CV)`.

## Adoption (main only)

1. Paired mean Δspread with **95% CI lower > 0**
2. Mean improvement ≥ **+8.0** vs control arm on main (SC-1 alignment)
3. Pytest green; `CHAMPION_REGISTRY` + `DECISION_LOG` if promoted

**No default change** without (1)–(2).

## Runner

`scripts/ex071_trials8.py` — stages `probe`, `prefix`, `main`.
