# EX-048 — OSS baseline remeasure (rust champion)

**Status:** **SC-2 prefix PASS**; **main mean spread > 0** (north star met vs Macondo HASTY).

No `SearchAgent` kwargs change — intervention is **environment default** already adopted (D-R1-3 `SCRABBLE_ENGINE=rust`).

## Environment

| Item | Value |
| --- | --- |
| git `HEAD` | `f55bba23cdef6c55f89adc533834a3d698c8dd60` |
| `SCRABBLE_ENGINE` | `rust` |
| Macondo | v0.13.8, EX-043 CGP protocol |
| Champion kwargs | 6×4, depth 1, legacy, guard on |

## Prefix (10 games)

| Field | Value |
| --- | --- |
| Seeds | `20261851` … `20261860` |
| W–D–L | **7–0–3** |
| Mean spread | **+11.5** |
| 95% CI | −62.3 to +85.3 |
| Wall | 163.6 s |
| Artifact | `bench-external/EX-048_macondo_prefix_20261851_10games.json` |

**Kill rule:** mean ≤ 0 → stop. **Not triggered.**

## Main (20 games)

| Field | Value |
| --- | --- |
| Seeds | `20261871` … `20261890` |
| W–D–L | **10–0–10** |
| Mean spread | **+24.1** |
| 95% CI | −20.8 to +69.0 |
| Wall | 296.4 s |
| Artifact | `bench-external/EX-048_macondo_main_20261871_20games.json` |

## Comparison to EX-043

EX-043 prefix (python-era champion path at `4ee5c1e`): mean **−4.9** on seeds `20261711`–`20261720`. Same Macondo bot and protocol; **rust rollout path** shifts the panel positive on new seeds.

## Disposition

**OSS leadership claim (Macondo HASTY, ENABLE1):** supported on preregistered panels (mean spread > 0 on prefix and main). Wide CIs — not a tournament rating; no champion registry promotion required (no code change).
