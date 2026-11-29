# Held-out one-pass root ranker confirmation (2026-11-28)

## Objective

Evaluate the integrated cached, one-pass `equity_score_union` ranker against the prior repeated-equity comparator on fresh synthetic boards, using the normal Rust `SearchAgent.choose` path and equal total decision budgets. This is a static-equity and search-work diagnostic, not a game-strength test.

## Frozen fixtures

Each lexicon is generated in memory as all words of length 2–4 over its listed alphabet. Boards are fixed before running; retain all positions regardless of results.

| ID | Alphabet | Board word and placement | Rack |
|---|---|---|---|
| H4 | `AEIRST` | `TEAR`, horizontal row 7, columns 5–8 | `AEIRST?` |
| H5 | `AEILNRS` | `RISE`, vertical rows 5–8, column 7 | `AEINRS?` |
| H6 | `AEIRST` | `STIR`, horizontal row 7, columns 5–8 | `AEIRST?` |

No NWL23, Macondo lexical asset, game trace, or match game seed is used. Exhaustive synthetic legal moves and exact static-equity top are computed outside timed calls for action legality and descriptive static-equity regret.

## Arms

- Control uses the deadline-aware comparator that recomputes equity for comparisons (`search_cached_equity_rank_keys=False`).
- Treatment uses the default cached-key one-pass ranker: one bounded scan updates both equity and score top-K supports before forming the stable union.
- Same fixture and per-pair internal RNG seed IDs **910001–910005**; alternating arm order by seed.
- Both use Rust, 12 candidates, 8 trials/candidate, depth 2, `equity_score_union`, static-equity reply evaluation, 500ms total decision deadline and 125ms reserve. Other parameters match `compare_root_rankers_heldout_synthetic.py`.
- 15 pairs total, no exclusions or optional stopping. Any illegal/missing move is a correctness failure and remains reported.

## Outcomes

Primary diagnostic: paired treatment-minus-control exact static equity of selected move. Secondary: static-equity regret from the exhaustive synthetic legal top, exact-top agreement, completed full depth-2 trials, generated legal root count, ranking time, end-to-end wall time, cap hits, deadline overrun, and legality. Report per fixture and paired values. No pass/fail strength threshold; do not tune on results or alter defaults/champion. These constructed positions cannot establish game win rate, performance against Macondo, or total-game thinking time. A strength claim still requires fresh authorized competition under existing promotion safeguards.
