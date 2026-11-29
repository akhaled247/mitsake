# Reduced-budget one-pass ranker comparison (2026-11-28)

## Objective

Test whether the cached one-pass `equity_score_union` path can preserve static-equity move quality with a smaller total decision allowance than the previous repeated-equity comparator. This is an asset-free position-level efficiency diagnostic, not a win-rate or Macondo test.

## Frozen fixtures

Each lexicon is generated in memory as all length-2 through length-4 words over the listed alphabet. All fixtures stay in the analysis regardless of outcomes.

| ID | Alphabet | Board word and placement | Rack |
|---|---|---|---|
| H7 | `AEIRST` | `TIER`, horizontal row 7, columns 5–8 | `AEIRST?` |
| H8 | `AEILNRS` | `RAIL`, vertical rows 5–8, column 7 | `AEILNR?` |
| H9 | `AEILNRS` | `SIRE`, horizontal row 7, columns 5–8 | `AEILRS?` |

No NWL23, Macondo word list, game trace, match result, or game seed is read. Exhaustive synthetic legal moves and exact static-equity top are computed outside timed calls.

## Arms and pairing

- **Control:** old deadline-aware repeated-equity comparator; total decision cap 500ms, reserve 125ms.
- **Treatment:** cached one-pass equity-score-union ranker; total decision cap 400ms, reserve 100ms.
- Both use normal Rust `SearchAgent.choose`, 12 candidates, 8 trials/candidate, depth 2, static-equity reply evaluator, same board/rack and within-pair RNG seed IDs 920001–920005. Alternate arm order by seed.
- Five pairs per fixture, 15 pairs total. No exclusions, stopping, or tuning.

## Outcomes

Primary diagnostic: paired treatment-minus-control returned exact static equity and static-equity regret from the exhaustive synthetic legal top, with a 20% smaller treatment decision cap. Secondary: exact-top agreement, completed full depth-2 trials, root count, ranking time, end-to-end wall, legality, cap hits, and overruns. Report all fixture-level and paired values.

No result here establishes games won or strength. Do not change defaults/champion or infer Macondo performance. Any strength promotion still requires fresh authorized competition under the existing safeguards.
