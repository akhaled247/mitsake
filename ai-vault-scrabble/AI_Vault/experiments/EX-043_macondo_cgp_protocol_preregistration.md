# EX-043 — Macondo CGP protocol fix + SC-2 prefix retry

## Hypothesis (HY-043)

EX-042 under-reported strength because CGP violated Macondo’s bot contract: opponent rack was visible. With `ToCGP(formatForBot)` semantics (on-turn rack first, **empty** opponent rack, scores relative to on-turn), rank-1 gen moves apply legally on our board and prefix mean spread improves vs EX-042.

## Intervention (single)

CGP export only (`scrabble_engine/macondo_cgp.py` + move parsing). Same champion search kwargs and Macondo **HASTY** (gen rank-1..10 legal fallback). No engine default changes.

## Opponent

| Field | Value |
| --- | --- |
| Engine | Macondo v0.13.8 |
| Pin | `14c080b57608` / release v0.13.8 |
| Bot | HASTY (`gen` top plays, same as EX-042) |
| Lexicon | ENABLE1.kwg from `enable1.txt` |

## Seeds

| Stage | Games | Seeds |
| --- | --- | --- |
| Compatibility smoke | 3 | `20261701` … `20261703` (new block; register in `benchmark-seeds.md`) |
| Prefix | 10 | `20261711` … `20261720` |

**Kill (prefix):** mean spread ≤ 0 → STOP; no 20-game main.

**Success (SC-2 prefix gate):** mean spread > 0 on 10-game prefix + artifact JSON.

## Compatibility gate (before prefix claim)

On smoke seeds, ≥ **95%** of Macondo turns must accept rank-1 gen move without trying rank > 1 (measured by `scripts/validate_macondo_cgp_compat.py`).

## References

- Macondo `Game.ToCGP(formatForBot)` — opponent rack cleared; on-turn player listed first (`game.go` v0.13.8).
- Macondo `NewFromSnapshot` — player to move is rack/score index 0.

## Experiment ID

`EX-043` — status planned until smoke + prefix JSON exist.
