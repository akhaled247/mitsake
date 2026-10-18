# EX-048 — OSS baseline remeasure (post-R1 rust champion)

Status: **preregistered** before prefix.

## Hypothesis

Default **rust** champion (`SCRABBLE_ENGINE=rust`, D-R1-3) may improve Macondo HASTY prefix spread vs EX-043 (−4.9 at git `4ee5c1e`). This id **remeasures** only — no SearchAgent kwargs change.

## Protocol

EX-043 CGP bot-format; Macondo v0.13.8; ENABLE1; gen rank 1; 10-game prefix; kill if mean spread ≤ 0.

## Seeds

| `base_seed` | `games` | Seeds |
| --- | --- | --- |
| `20261851` | 10 | `20261851` … `20261860` |

Registered in `docs/plan/benchmark-seeds.md`.

## Stages

| Stage | Seeds | Games |
| --- | --- | --- |
| Prefix | `20261851` … `20261860` | 10 |
| Main (if prefix mean > 0) | `20261871` … `20261890` | 20 |

## Success (north star check)

Prefix mean spread **> 0** → run main 20. **SC-2** claim if main mean spread **> 0** with artifact JSON + results md.
