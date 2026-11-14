# M-360: Pooled empty-bag exact-oracle audit — preregistration

**Date:** 2026-11-07. **Type:** bounded mechanism diagnostic on existing M-352/M-357 observations. No new games, strength test, or production change.

## Question

M-359 found one 11-point exact minimax gap among three empty-bag M-357 states with seven/eight combined rack tiles; the six-tile production-exact subset was correct in all four positions. Determine whether such gaps recur in the disjoint M-352 observation cohort using the same corrected exact-value procedure.

**H1:** A nonzero exact value gap at seven/eight combined rack tiles recurs in the pooled 40-game cohort, indicating a bounded pre-endgame decision opportunity.

**Falsification:** All eligible logged moves have zero exact minimax value gap, or the M-357 gap does not recur in M-352. No outcome justifies raising the production threshold; EX-221 remains a hard known failure for broad threshold expansion.

## Frozen population and calculation

- Use every M-355/M-357 audited position with `bag_count==0` and `len(Mitsake rack)+opponent rack size<=8` from both frozen cohorts. The eligible count is 12: five M-352 and seven M-357.
- Require exact input trace hashes: M-352 `4b9aee48b27f631e9f9f839a754b5fdf3096ec47714d7a8a1233549d6962dc2f`; M-357 `007e5158d41034020cbb8c9341b80e0e6f226c46219c5d532e206aaee989085a`.
- Reconstruct the exact opponent rack as the public unseen multiset; validate selected legal move identity and raw score.
- Solve the root state with Rust exact minimax at `max_rack_tiles=8`. For a forced logged move, apply it. If terminal, compute its score difference directly. Otherwise solve from the child side-to-move (the opponent) and negate its zero-sum score difference to the original mover's perspective. This is necessary because the solver maximizes for its supplied root player.
- Report per-cohort and combined zero/nonzero value gaps, exact move identity, threshold-six value consistency, selected-board exposure, node counts, and wall time. No statistical claim from 12 positions.
- Enforce a 20-minute wall cap. Any missing state or failed invariant makes the audit incomplete; preserve partial diagnostics without inference.

## Reproduction

```powershell
..\ai-vault-scrabble\.venv\Scripts\python.exe scripts\m360_pooled_empty_bag_exact_oracle_audit.py --m352-json ..\ai-vault-scrabble\AI_Vault\experiments\M-355_candidate_board_exposure.json --trace352 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-352_live_collection_replacement_20266279.jsonl --m357-json ..\ai-vault-scrabble\AI_Vault\experiments\M-357_fresh_exposure_replication.json --trace357 ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-357_fresh_exposure_replication_20266299.jsonl --output-json ..\ai-vault-scrabble\AI_Vault\experiments\M-360_pooled_empty_bag_exact_oracle_audit.json --wall-cap-seconds 1200
```
