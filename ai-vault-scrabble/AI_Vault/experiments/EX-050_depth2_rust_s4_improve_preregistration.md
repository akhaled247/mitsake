# EX-050 — S4 Track B: rust depth-2 vs depth-1 (heuristic panel)

Status: **preregistered** before run (`S4-CLIMB-IMPROVE` B-1).

## Trigger

EX-060 vs `macondo-level5-prob` returned **ambiguous** (mean **+3.8**, CI crosses 0). Per S4 spec, treat as **stuck** → first improvement lever (**D-S4-B-APPROVE**).

## Hypothesis

Rust depth-2 rollout (`rollout_depth=2`, `rollout_depth_ms_cap=1200` ms) improves paired Δspread vs champion depth-1 on heuristic panel without exceeding SC-RUN **1200 s** conservative 40-game estimate.

## Protocol

Same arms as **EX-047** (rust path, `ex047_depth2_cap_rust.py` probe stage):

| Arm | Settings |
| --- | --- |
| Control | depth-1, cap 2500 ms, 6×4, legacy |
| Treatment | depth-2, cap **1200** ms, 6×4, legacy |

Engine: `SCRABBLE_ENGINE=rust`. Agents: search vs heuristic.

## Seeds

| Stage | `base_seed` | `games` |
| --- | --- | --- |
| SC-RUN probe | `20262101` | 4 |

## Gates

| Gate | Rule |
| --- | --- |
| SC-RUN | Conservative 40-game wall ≤ **1200 s** |
| Prefix (if SC-RUN pass) | Paired mean Δ ≥ **+5** vs control (EX-047 family) |
| Adoption | `CHAMPION_REGISTRY` bar; default **NO_ADOPT** |

## Non-goals

- Ladder panel on depth-2 without passing SC-RUN
- Changing forbidden seeds or post-hoc cap edits
