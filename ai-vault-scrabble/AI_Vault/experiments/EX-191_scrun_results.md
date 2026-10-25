# EX-191 — SC-RUN results (rust + `depth2_equity_gap_max=10.0`)

**Prereg:** `EX-191_nwl23_rust_equity_gap_preregistration.md`  
**Artifact:** `bench-external/EX-191_scrun_20263521_4games.json`  
**Git:** `4818b79`  
**Wall:** ~8.6 min (`513.6` s)

## Mean spread (95% CI)

**+21.8** (**−98.9** to **+142.4**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 2–0–2 | **ambiguous** |

Per-game spreads: `+163`, `−22`, `+70`, `−124` (seeds `20263521`–`20263524`).

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** → no 10g | **PASS** (mean **+21.8** > −40) |
| 4g `significant_win` | **No** — ambiguous; not ladder clear |

**M-127:** **SKIPPED** (owner, 2026-10-23) — 4g **ambiguous**; mean **+21.8** with CI crossing zero; no expected `significant_win` from 10g given EX-182-class variance. Seeds `20263521`–`20263530` **not** consumed for confirm JSON.

## Mechanism notes (rust court)

| Field | Value |
| --- | --- |
| `search_depth2_equity_gap_max` | **10.0** (in JSON) |
| `depth2_cap_hit_fraction` (panel aggregate) | **0.70** (35/50 decisions) |
| `mean_search_ms_per_decision` | **3763.6** |
| Compare **EX-188** (Python gap 10.0) | mean **+84.3**, cap-hit **75.6%**, ~2902 ms/dec |

Rust gap gate **did not** replicate EX-188’s 4g mean lift; variance on 4g dominates (wide CI).

## Baselines (read-only)

| EX | Court | SC-RUN mean (95% CI) |
| --- | --- | --- |
| EX-182 | rust, no gap | **+61.3** (cited EX-185 md) |
| EX-188 | Python, gap 10.0 | **+84.3** (−46.5 to +215.0) |
| **EX-191** | **rust, gap 10.0** | **+21.8** (−98.9 to +142.4) |
