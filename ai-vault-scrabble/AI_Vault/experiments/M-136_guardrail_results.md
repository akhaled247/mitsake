# M-136 — EX-182 guardrail vs `macondo-hasty-cgp` (5g, post–slice C)

**Prereg:** `M-136_hasty_cgp_guardrail_preregistration.md`  
**Artifact:** `bench-external/M-136_guardrail_hasty_cgp_20263576_5games.json`  
**Git:** `4818b79`  
**Wall:** ~7.2 min (`431.3` s)

## Mean spread (95% CI)

**+47.6** (**−12.8** to **+108.0**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 3–0–2 | **ambiguous** |

Per-game spreads: `+36`, `−16`, `+113`, `−20`, `+125` (seeds `20263576`–`20263580`).

## Guardrail verdict

| Check | Result |
| --- | --- |
| Mean ≤ **−40** (crushed) | **No** (+47.6 > −40) |
| vs **M-128** 4g guardrail | M-128 mean **−19.8** — post–slice C **improved** on 5g (high variance) |

## Search diagnostics

| Field | Value |
| --- | --- |
| `depth2_cap_hit_fraction` | **0.814** (48/59) |
| `mean_search_ms_per_decision` | **7236** |

No promotion-rung regression signal on guardrail opponent.
