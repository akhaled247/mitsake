# EX-045 — Bounded depth-2 rollout on rust search path (planned)

Status: **preregistered** before any EX-045 profile, probe, prefix, or main match.

## Hypothesis (HY-045)

After **R1** (default `SCRABBLE_ENGINE=rust`, D-R1-3), bounded **depth-2** rollout (`rollout_depth=2`, `rollout_depth_ms_cap=2500`, `generate_plays_best` path per EX-018) improves **paired** match spread of `SearchAgent` vs `HeuristicAgent` on a **new held-out seed block** relative to the current champion depth-1 control, without changing reply model, simulation budget, or guard. EX-017 failed profile on pre-R1 native ratio; this id re-tests **profile + SC-RUN on rust** only. Not a rerun of EX-044 (simulation budget) or EX-036 (`max_equity`).

## Engine

- **Required:** `SCRABBLE_ENGINE=rust` for profile, probe, prefix, and main.
- Record `search_engine` / `movegen_backend` in every JSON artifact.
- Opt-out `SCRABBLE_ENGINE=python` is **out of scope** for gates in this id.

## Baseline (control arm)

Champion search (unchanged vs `CHAMPION_REGISTRY`):

- `candidates=6`, `trials=4`, `exact_endgame=True`, `reply_eval="max_score"`, `rollout_utility="legacy"`, `rollout_depth=1`, `rollout_depth_ms_cap=2500`, `pair_trial_samples=False`, `isolated_trial_sampling=False`, `reject_score_sacrifice_override=True`.
- Opponent: `heuristic`.
- Lexicon: ENABLE. Endgame: `wespa_double`.

## Treatment (single intervention)

Held fixed vs control except:

| Parameter | Control | Treatment |
| --- | --- | --- |
| `rollout_depth` | 1 | **2** |

No change to `candidates`, `trials`, `reply_eval`, `rollout_utility`, `rollout_depth_ms_cap`, guard, or sampling flags.

## Seeds

Register in `docs/plan/benchmark-seeds.md` — block **EX-045**:

| Stage | `base_seed` | `games` | Game seeds |
| --- | --- | --- | --- |
| Profile | — | 3 fixtures | `scripts/profile_search_three_positions.py` (no match seeds) |
| Runtime probe | `20261761` | 4 | `20261761` … `20261764` |
| Prefix | `20261761` | 10 | `20261761` … `20261770` |
| Main | `20261761` | 40 | `20261761` … `20261800` |

Not overlapping forbidden list, P0 `20261601+`, EX-042/043 Macondo blocks, or EX-044 `20261721+`.

## Protocol

Paired on identical `(game_seed, starting seat)`. Agent A is always `search`; agent B is `heuristic`. Compare control vs treatment arms (two `play_series_recorded` runs per stage).

| Stage | Gate |
| --- | --- |
| Profile (rust) | Treatment Σ wall / control Σ wall on three fixtures ≤ **2.05** (SC1-PROFILE) or **STOP_AT_PROFILE_GATE** — no probe/prefix/main |
| Runtime probe | Project 40-game combined wall ≤ **1200 s** (SC-RUN) or **STOP_AT_RUNTIME_GATE** — no prefix strength claim |
| Prefix 10 (SC-INT) | If paired mean Δspread (treatment − control) **≤ 0**, **REJECT** — skip main and OSS path from this id |
| Prefix continue | If paired mean Δspread **< +5.0**, **STOP** — no main (fast path not met) |
| Main 40 | Only if prefix continue rule passes |

## Profile gate (SC1-PROFILE)

Run `scripts/profile_search_three_positions.py` (or successor wired in `scripts/ex045_depth2_rust.py`) on **both** arms with `SCRABBLE_ENGINE=rust`, identical fixtures, `candidates=6`, `trials=4`, control `rollout_depth=1` vs treatment `rollout_depth=2`, cap **2500 ms**.

- **Ratio** = (treatment total wall) / (control total wall) across the three fixtures.
- **Pass:** ratio ≤ **2.05**.
- **Fail:** disposition **STOP_AT_PROFILE_GATE**; do not run probe for strength.

Record in `EX-045_depth2_rust_profile_results.md` + JSON under `AI_Vault/experiments/`.

## Runtime estimator (probe)

Same family as EX-027 / EX-044:

- `point = 10 × (control_probe_wall + treatment_probe_wall)` where wall is `total_wall_seconds` from each 4-game arm.
- CV = sample coefficient of variation of the **eight** per-game walls from both arms. If CV > **0.15**, `conservative = point × (1 + CV)`; else `conservative = point`.
- **Hard stop:** if `conservative > 1200`, disposition **STOP_AT_RUNTIME_GATE**; do not run prefix for strength.

Probe spreads are timing-sample fields only when stopped at runtime gate.

**Note:** Single-arm rust champion 40-game wall ≈ **1423 s** (R1-25) already exceeds 1200 s; SC-RUN here applies to **combined control + treatment probe projection** (incremental cost of depth-2), same estimator family as EX-044 — not a license to raise the vault ceiling.

## Success criteria (adoption)

Align with vault SC-1 bar on **main** (if run):

1. Paired mean Δspread with **95% CI lower bound > 0** on main.
2. Mean improvement ≥ **+8.0** on main sample vs control arm.
3. Full pytest green at git `HEAD`; no illegal moves.

**No default promotion** without (1)–(2) and `CHAMPION_REGISTRY` + `DECISION_LOG`.

## Fast path

Prefix may authorize **main** without a new prereg if paired Δspread ≥ **+5.0** and profile + runtime gates passed. **No default promotion** from prefix alone.

## Runner

`scripts/ex045_depth2_rust.py` — stages `profile`, `probe`, `prefix`, `main`.

## Experiment ID

`EX-045` / `HY-045` — status **planned** until profile gate.
