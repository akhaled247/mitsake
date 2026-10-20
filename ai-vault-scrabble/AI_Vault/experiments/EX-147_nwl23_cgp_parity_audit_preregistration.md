# EX-147 — NWL23 static CGP parity audit (measure-only)

**Preregistered:** 2026-10-18 (session 71)

## Hypothesis

Before more level-5 ladder panels, **L1 static** (legal move enumeration + top-equity pick) matches Macondo `gen` rank-1 on decision points from our **losses** vs `macondo-level5-prob` (EX-144–146). This is **not** a strength claim.

## Position source

- Replay loss games (`spread_a < 0`) from bench JSON: EX-144, EX-145, EX-146.
- Up to **6** distinct loss seeds × **8** search turns each (cap **48** positions).
- Court during harvest: equity-static ladder (`equity_lead_floor=1e9`, 6×4 depth-1, rust) vs `LEVEL5_PROBABILISTIC`.

## Macondo reference

- `macondo_lua/cgp_gen_from_cgp.lua` — `gen` on CGP (lexicon from CGP line, NWL23).
- Compare: legal move **count** (ours ≥ Macondo gen lines returned), **top-equity** move vs Macondo gen **#1** (placement key).

## Pass / fail thresholds

| Metric | Pass |
| --- | --- |
| Overall position pass rate | ≥ **0.90** |
| Subprocess / parse errors | **0** |
| Move-count failures (ours < Macondo gen count) | ≤ **2** positions |

A position **passes** when: Macondo rank-1 is legal on our board, our move count ≥ Macondo gen count, and top-equity placement matches Macondo rank-1.

## Seeds

**na** — audit replays registered panel seeds from EX-144–146; no new match panel.

## Command

```text
cd ai-vault-scrabble
python scripts/ex147_cgp_parity_audit.py --json-out AI_Vault/experiments/bench-external/EX-147_cgp_parity_audit.json
```

## Non-goals

- No champion default change.
- No ladder clear claim.
