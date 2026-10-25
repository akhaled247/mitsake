# M-171 — Owner decision: undefer GADDAG

**Date:** 2026-10-24  
**Phase:** `S-TIER-B-POMDP-CORE`  
**Supersedes for this LOOP:** M-111 **DEFER** (S-ENGINE-CORE-V2) — owner explicitly requests GADDAG work despite D-003/D-008 profile gates.

## Label

**GO** — implement GADDAG spike track **M-187** → **M-188** in this phase. M-111 evidence (cap-hit > root gen on trace) remains **cited risk**; success = measured root-gen speedup on **crowded midgame** fixtures without breaking move parity.

## Scope (slice 1)

| In | Out |
| --- | --- |
| Rust GADDAG build/load from existing NWL23 kwg pipeline | Default lexicon / champion court flip |
| `generate_plays` parity on ≥1 crowded fixture vs Python trie | Full depth-2 court promotion |
| Vault profile: `root_gen_seconds` / wall on midgame fixture | EX-### strength panel for GADDAG alone |

## Touch points (indicative)

- `scrabble_native/` — new `gaddag` module or extend `movegen.rs`
- KWG → GADDAG artifact path per `STRENGTH_CROSS_DISCIPLINE_NOTES.md` / existing kwg tooling
- `tests/` — enumerator parity vs `scrabble_engine.moves.generate_plays`

## Discipline

- No combined knob with EX-200/201 reply or EG work in same task.
- Preregister **EX-203** only if a measurable throughput hypothesis needs a panel (optional; default = engineering + profile only).
