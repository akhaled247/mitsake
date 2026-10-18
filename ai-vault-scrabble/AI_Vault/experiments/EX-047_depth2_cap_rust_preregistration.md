# EX-047 — Depth-2 with lowered ms cap (treatment only) on rust path (planned)

Status: **preregistered** before any EX-047 profile, probe, prefix, or main match.

## Hypothesis (HY-047)

After **EX-045** stopped at SC-RUN with depth-2 at the champion cap (2500 ms), **lowering `rollout_depth_ms_cap` on the depth-2 arm only** to **1200 ms** reduces paired-probe wall enough to pass SC-RUN while preserving enough second-ply signal to improve paired spread vs depth-1 control on a **new seed block**. Control remains champion depth-1 at **2500 ms**. Not a rerun of EX-045 (same cap on both arms) or EX-044.

## Engine

- **Required:** `SCRABBLE_ENGINE=rust` for profile, probe, prefix, and main.
- Depth-2 rollout executes on the **Python** search path (rust fast path is depth-1 only).

## Baseline (control arm)

Champion search (unchanged vs `CHAMPION_REGISTRY`):

- `candidates=6`, `trials=4`, `exact_endgame=True`, `reply_eval="max_score"`, `rollout_utility="legacy"`, `rollout_depth=1`, `rollout_depth_ms_cap=2500`, guard on, sampling flags false.

## Treatment (single intervention)

| Parameter | Control | Treatment |
| --- | --- | --- |
| `rollout_depth` | 1 | **2** |
| `rollout_depth_ms_cap` | 2500 | **1200** |

## Seeds

Register in `docs/plan/benchmark-seeds.md` — block **EX-047**:

| Stage | `base_seed` | `games` | Game seeds |
| --- | --- | --- | --- |
| Profile | — | 3 fixtures | `profile_search_three_positions.py` |
| Runtime probe | `20261801` | 4 | `20261801` … `20261804` |
| Prefix | `20261801` | 10 | `20261801` … `20261810` |
| Main | `20261801` | 40 | `20261801` … `20261840` |

## Protocol

Same gates as EX-045 family: profile ratio ≤ **2.05**, SC-RUN conservative ≤ **1200 s**, prefix kill if paired Δ ≤ 0, continue to main if Δ ≥ **+5.0**.

## Runtime estimator (probe)

Identical to EX-045 / EX-044: `point = 10 × (control_probe_wall + treatment_probe_wall)`; CV inflation when CV > 0.15.

## OSS note

Internal heuristic panel is a **mechanism gate** for this id. **North star** for the broader initiative: Macondo prefix mean spread **> 0** (mitsake vs OSS). A separate `EX-###` runs OSS only after internal prefix continue or adoption per `strength-toward-sc2.md`.
