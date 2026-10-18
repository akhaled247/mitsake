# EX-050 — S4 Track B depth-2 (heuristic panel)

**Status:** **COMPLETE** — SC-RUN **PASS**; prefix **FAIL**; **NO_ADOPT**.

## SC-RUN (4 games, `20262101`+)

| Field | Value |
| --- | --- |
| Conservative 40-game est. | **279.6 s** (≤ 1200 s) |
| Paired Δspread (probe) | **+35.0** (wide CI; n=4) |
| Artifact | `EX-050_depth2_rust_probe_20262101_4games.json` |

Rust depth-2 @ 1200 ms is **cheap enough** for paired study (contrast EX-047 STOP on older cost model).

## Prefix (10 games, `20262111`+)

| Field | Value |
| --- | --- |
| Paired mean Δspread | **+0.40** (95% CI crosses 0) |
| Prefix gate (≥ +5) | **FAIL** |
| Artifact | `EX-050_depth2_rust_prefix_20262111_10games.json` |

## Disposition

- **NO_ADOPT** — depth-2 does not beat heuristic prefix bar; champion depth-1 unchanged.
- Ladder improvement used **EX-069** (depth-2 **ladder-only** kwargs), not registry promotion.
