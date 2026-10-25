# M-128 — EX-182 guardrail vs `macondo-hasty-cgp` (4g)

**Prereg:** `M-128_hasty_cgp_guardrail_preregistration.md`  
**Artifact:** `bench-external/M-128_guardrail_hasty_cgp_20263541_4games.json`  
**Git:** `4818b79`  
**Wall:** ~3.3 min (`199.8` s)

## Mean spread (95% CI)

**−19.8** (**−110.8** to **+71.3**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 2–0–2 | **ambiguous** |

Per-game spreads: `+72`, `−90`, `+48`, `−109` (seeds `20263541`–`20263544`).

## Guardrail verdict

| Check | Result |
| --- | --- |
| Mean ≤ **−40** (crushed) | **No** (−19.8 > −40) |
| vs **EX-190** SC-RUN (trials=10, same opponent) | EX-190 mean **−18.0** (−93.5 to +57.5) — same ballpark |
| Rust M-120 tree regression on promotion opponent | **Not crushed** on 4g; high variance |

## Search diagnostics (EX-182 court, rust)

| Field | Value |
| --- | --- |
| `depth2_cap_hit_fraction` | **0.833** |
| `mean_search_ms_per_decision` | **4093.5** |
| `search_depth2_equity_gap_max` | **null** (baseline EX-182 kwargs) |

**Note:** Guardrail documents regression risk only; does **not** clear rung 13 or change champion defaults.
