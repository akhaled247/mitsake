# EX-115 — NWL23 formal rung 1: `max_equity` reply after EX-114 equity alignment

## Hypothesis

EX-101–104 `max_equity` prefixes were run with exposure-penalized static equity. After **EX-114** (NWL23 Macondo-aligned `equity()`), opponent-model rollout bias toward equity replies should pair with consistent root ranking (level-k / robust MDP reply model).

**Single knob:** `reply_eval=max_equity` (champion otherwise unchanged).

## Panel

| Field | Value |
| --- | --- |
| Opponent | `macondo-hasty-cgp` |
| Seeds | `20262631` … `20262640` |
| `SCRABBLE_ENGINE` | `rust` |

## Gate

**significant_win** → formal rung 1 **CLEARED**.
