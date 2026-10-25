# EX-196 — SC-RUN results (post–slice C EX-182 rust court)

**Prereg:** `EX-196_nwl23_ex182_throughput_scrun_preregistration.md`  
**Artifact:** `bench-external/EX-196_scrun_20263571_5games.json`  
**Git:** `4818b79`  
**Wall:** ~30.9 min (`1854.4` s)

## Mean spread (95% CI)

**+115.6** (**−21.7** to **+252.9**)

| W-D-L | `classify_prefix_panel` |
| --- | --- |
| 4–0–1 | **ambiguous** |

Per-game spreads (search): `+3`, `−24`, `+286`, `+27`, `+286` (seeds `20263571`–`20263575`).

## STOP / confirm gate

| Rule | Outcome |
| --- | --- |
| SC-RUN mean ≤ **−40** → no 10g | **PASS** (mean **+115.6** > −40) |
| 5g `significant_win` | **No** — ambiguous; CI crosses zero |

**10g confirm:** **run** (owner request, 2026-10-24) — see `EX-196_confirm10_results.md` (mean **−3.1**, 95% CI **−72.6** to **+66.4**, ambiguous).

## Search diagnostics

| Field | EX-196 (5g) | EX-191 (4g, gap 10) |
| --- | ---: | ---: |
| `depth2_cap_hit_fraction` | **0.966** (56/58) | **0.70** (35/50) |
| `mean_search_ms_per_decision` | **10548** | **3764** |

Throughput slice C did **not** reduce cap-hit mass on simming panel vs EX-191 gap court; mean spread **higher** than EX-191 **+21.8** but still **ambiguous** on 5g.

## Baselines (read-only)

| EX | Court | SC-RUN mean (95% CI) |
| --- | --- | --- |
| EX-182 | rust, pre–slice C cite | **+61.3** |
| EX-191 | rust + gap 10.0 | **+21.8** (−98.9 to +142.4) |
| **EX-196** | rust, post–M-132 | **+115.6** (−21.7 to +252.9) |
