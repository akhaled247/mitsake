# EX-049 — Macondo HASTY confirmation panel (S3-MAC)

**Status:** **PASS** — mean spread **> 0**, 95% CI lower **> 0** (**D-049**).

## Environment

| Item | Value |
| --- | --- |
| git `HEAD` (artifact) | `e619cded36b59a82ee01fdfc433e974980f55d6f` |
| `SCRABBLE_ENGINE` | `rust` |
| Macondo | v0.13.8, EX-043 CGP protocol |
| Champion kwargs | 6×4, depth 1, legacy, guard on |

## Panel (40 games)

| Field | Value |
| --- | --- |
| Seeds | `20261901` … `20261940` |
| W–D–L | **32–1–7** |
| Mean spread | **+47.0** |
| 95% CI | **+21.0 to +73.0** |
| Wall | **289.2 s** |
| Artifact | `bench-external/EX-049_macondo_confirm_20261901_40games.json` |

## Disposition

**S3-MAC** success criterion met. Complements EX-048 with tighter CI (lower bound **+21** vs EX-048 main lower **−20.8**). Not a champion promotion event.
