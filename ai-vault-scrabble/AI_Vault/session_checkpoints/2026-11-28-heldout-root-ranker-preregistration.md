# Held-out synthetic root-ranker confirmation (2026-11-28)

## Scope

Compare the old deadline-aware repeated-equity comparator with cached-equity-key ranking through Mitsake's normal Rust `SearchAgent.choose` entry point. This is an asset-free position-quality and work-allocation diagnostic. It cannot establish game strength or Macondo superiority.

## Frozen fixtures

All word lists are generated in memory as every length-2 through length-4 string over the stated alphabet. Boards and racks are fixed here; all three fixtures are retained regardless of their outcomes.

| ID | Alphabet | Board tiles | Rack |
|---|---|---|---|
| H1 | `AEIRST` | `EAT` horizontal, row 7, columns 6–8 | `AEIRST?` |
| H2 | `AEILNRS` | `AIR` vertical, rows 6–8, column 7 | `AEINRS?` |
| H3 | `AEIRST` | `REST` horizontal, row 7, columns 5–8 | `AEILRS?` |

No NWL23, Macondo lexical asset, game trace, or prior root-support audit position is read. Fixture legal moves and exact static-equity top are computed outside timed calls only for legality and descriptive regret.

## Arms and budget

- **Control:** `search_cached_equity_rank_keys=False`; deadline-aware comparator recalculates equity in comparisons.
- **Treatment:** `search_cached_equity_rank_keys=True`; static equity is computed once per generated root and reused.
- Both arms use same fixture, paired seed `900001`–`900005`, alternating call order by seed, Rust engine, 12 candidates, 8 trials/candidate, `equity_score_union`, depth 2, static-equity reply evaluator, 500ms total decision deadline, and 125ms reserve. Other settings match `profile_deadline_fallback_synthetic.py`.
- Five seeds per fixture; 15 paired comparisons total. No exclusions or optional stopping. A pair is retained if one arm returns a fallback; illegal/missing actions are correctness failures, not exclusions.

## Outcomes

Primary diagnostic: paired difference in returned move's exact static equity (treatment minus control), computed after each timed call using the same synthetic fixture. Report per-fixture differences and the pooled mean/median; do not treat 15 pairs as independent game outcomes.

Secondary: end-to-end decision wall time, ranking time, generated root count, completed full depth-2 trials, cap hit, deadline overrun, move legality, exact-equity-top agreement, and static-equity regret from the exhaustive synthetic legal-move top. Report fixture-level summaries and all paired values.

No pass/fail strength gate is attached. Do not tune on results or alter defaults/champion. If cached ranking allocates more work but has no static-equity benefit, retain the result without a strength claim. Any later strength test requires a fresh authorized game cohort and existing promotion safeguards.
