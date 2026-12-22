# M1323 — independent complete move-set parity confirmation

## Question and scope

Does Mitsake's production native move generator enumerate the same complete legal action set, with the same placement scores, as the independently implemented Wolges move generator on a fresh bounded cohort? This is a correctness diagnostic. It does not test playing strength and cannot justify a strength claim.

## Frozen method

- Reference: local MIT-licensed Wolges source `d4c31ef`, built locally; private NWL23 word graph remains on this machine. No lexicon data or traces containing lexicon words are transferred or committed.
- Candidate: current Mitsake native `list_plays` plus the production exchange enumerator.
- Data: four new deterministic Wolges self-play games, capture seed `2026122208` (development-only; not an official match seed). Select at most five states per game, the earliest state at or after plies 0, 3, 7, 12, and 18 for which bag count is at least seven. This yields at most 20 states. Use only the acting rack for the comparison.
- Wolges exports each board orientation in its horizontal-only move-list format. Run the same state and its exact board transpose through Wolges, transpose coordinates back, then union and deduplicate by newly placed square, assigned letter, and physical blank identity. Exchange identity is the sorted physical rack multiset.
- Compare full move counts, canonical identities, and scores. Require no exporter cap (`top=100000` and no state may return 100,000 entries in either orientation). Wolges score comes from its emitted move score; native score is its returned score. Invalid Wolges notation, a legality failure, an exporter cap, or any set/score difference is a discrepancy and stops the confirmation for independent adjudication. No outcome labels or game results enter selection or analysis.

## Decision rule

Exact parity on every selected state closes this bounded diagnostic with no source change and no strength claim. A reproducible discrepancy is preserved and adjudicated against the separate legal/scoring rules implementation before any repair. No sample enlargement or criterion change follows the results.

## Exploratory evidence motivating confirmation

An earlier, non-confirmatory 20-state screen from four other deterministic development games found 14,437 actions per engine, with exact identity and score agreement. It included two acting racks with blanks and twelve states containing a played blank. The independent confirmation uses a distinct capture seed and is evaluated separately.
