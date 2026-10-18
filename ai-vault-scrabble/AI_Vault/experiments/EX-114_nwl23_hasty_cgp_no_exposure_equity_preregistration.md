# EX-114 — NWL23 formal rung 1: Macondo-aligned static equity (no TW exposure)

## Hypothesis

Macondo `HASTY_BOT` static equity is **score + klv2 leave** without opening triple-word exposure penalty. Our `equity()` subtracted `exposure_penalty` on all lexicons, biasing candidate ranking and rollout vs `BestPlay(HASTY_BOT)` (cf. wrong reward shaping in MDP / misspecified opponent static policy).

**Single knob:** NWL23-only — skip `exposure_penalty` in `equity()` when `lexicon_name` is `nwl23` / `nwl2023`; Rust mirror when `klv2` loaded.

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| Seeds | `20262621` … `20262630` (10 games) |
| Champion kwargs | 6×4, depth 1, `reply_eval=max_score`, `legacy`, rust |
| `SCRABBLE_ENGINE` | `rust` |

## Gate

**significant_win** → formal rung 1 **CLEARED** (ladder court config; not default promotion without adoption EX).

## Disposition rules

- **ambiguous** → no ladder advance; next single-knob EX only
- Do not combine with `max_equity` or depth-2 in this id
