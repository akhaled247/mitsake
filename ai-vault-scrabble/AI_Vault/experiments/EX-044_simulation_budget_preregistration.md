# EX-044 — Simulation budget on held-out panel (planned)

Status: **preregistered** before any EX-044 match, prefix, or runtime probe.

## Hypothesis (HY-044)

On a **new held-out seed block**, increasing root simulation budget (`candidates`, `trials`, paired rack reuse across candidates) improves **paired** match spread of `SearchAgent` vs `HeuristicAgent` relative to the current champion budget (6×4, independent trials). Motivation: EX-029/EX-030 showed rank instability under sampling variance; EX-041 guard fixed override harm but P0 mean spread (+4.0) has not cleared the +8 adoption bar. This id does **not** change reply model, rollout utility, or depth.

## Baseline (control arm)

- Champion search: `candidates=6`, `trials=4`, `exact_endgame=True`, `reply_eval="max_score"`, `rollout_utility="legacy"`, `rollout_depth=1`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, `reject_score_sacrifice_override=True` (default).
- Opponent: `heuristic`.
- Lexicon: ENABLE. Endgame: `wespa_double`.

## Treatment (single intervention — budget package)

Held fixed vs control except:

| Parameter | Control | Treatment |
| --- | --- | --- |
| `candidates` | 6 | **8** |
| `trials` | 4 | **6** |
| `pair_trial_samples` | false | **true** |

No change to `reply_eval`, `rollout_utility`, `rollout_depth`, guard, or isolated sampling.

## Seeds

Register in `docs/plan/benchmark-seeds.md` — block **EX-044**:

| Stage | `base_seed` | `games` | Game seeds |
| --- | --- | --- | --- |
| Runtime probe | `20261721` | 4 | `20261721` … `20261724` |
| Prefix | `20261721` | 10 | `20261721` … `20261730` |
| Main | `20261721` | 40 | `20261721` … `20261760` |

Not overlapping forbidden list or prior EX panels (EX-036 `20261641+`, EX-042/043 Macondo blocks, P0 `20261601`).

## Protocol

Paired on identical `(game_seed, starting seat)`. Agent A is always `search`; agent B is `heuristic`. Compare control vs treatment arms (two `play_series_recorded` runs per stage).

| Stage | Gate |
| --- | --- |
| Runtime probe | Project 40-game combined wall ≤ **1200 s** (SC-RUN) or **STOP_AT_RUNTIME_GATE** — no prefix strength claim |
| Prefix 10 | If paired mean Δspread (treatment − control) **&lt; +5.0**, **STOP** — no main |
| Prefix kill (SC-INT) | If paired mean Δspread **≤ 0**, **REJECT** — no OSS path from this id |
| Main 40 | Only if prefix continue rule passes |

Native (`SCRABBLE_NATIVE=1`) preferred; record `movegen_backend` in JSON.

## Runtime estimator (probe)

Same family as EX-027:

- `point = 10 × (control_probe_wall + treatment_probe_wall)` where wall is `total_wall_seconds` from each 4-game arm (cold processes).
- CV = sample coefficient of variation of the **eight** per-game walls from both arms. If CV > **0.15**, `conservative = point × (1 + CV)`; else `conservative = point`.
- **Hard stop:** if `conservative > 1200`, disposition **STOP_AT_RUNTIME_GATE**; do not run prefix for strength.

Probe spreads are timing-sample fields only when stopped at runtime gate.

## Success criteria (adoption)

Align with vault win bar:

1. Paired mean Δspread with **95% CI lower bound &gt; 0** on main (if run).
2. Mean improvement ≥ **+8.0** on main sample vs control arm (SC-1 alignment).
3. Full pytest green at git `HEAD`; no illegal moves.

**No default promotion** without (1)–(2) and `CHAMPION_REGISTRY` + `DECISION_LOG`.

## Fast path

Prefix may authorize **main** without a new prereg if paired Δspread ≥ **+5.0** and runtime gate passed. **No default promotion** from prefix alone.

## Runner

`scripts/ex044_simulation_budget.py` — stages `probe`, `prefix`, `main`.

## Experiment ID

`EX-044` / `HY-044` — status **planned** until runtime probe.
