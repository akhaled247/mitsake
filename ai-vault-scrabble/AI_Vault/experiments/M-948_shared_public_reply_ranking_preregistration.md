# M948 preregistration: shared-public-state ranking and reply-risk diagnostic

## Question and scope

On fresh reachable NWL23 states, how much value does Mitsake's production 12×8 legacy depth-two selection recover relative to static-equity rank 1, and how often does its root support contain an independently selected high-value candidate? The diagnostic also records candidate static-equity rank and opponent max-score reply cost. This is position-level diagnosis, not a competitive match, strength estimate, or promotion trial.

This uses the established Scrabble method of evaluating candidate plays on shared hidden-rack worlds with a two-ply score-and-reply simulation, as described in the Quackle simulation guide and Macondo's SIMMING implementation. Macondo source is behavioral reference only; no code is copied. Mitsake's own production legacy depth-two evaluator supplies all values.

## Fresh positions

Reserve seeds **9481001–9481020** for 20 NWL23/WESPA Greedy-vs-Greedy games. Capture exactly one public state after 12 completed plies per seed; terminate before capture is an integrity failure with no replacement. Keep only the public board, acting rack, unseen multiset, scores, player, and bag/rack sizes. Do not use the actual hidden opponent rack in analysis.

## Candidate and world construction

At each captured position, exhaustively enumerate legal root moves. Record three sets: the production `equity_score_union` 12-candidate search support, the top 12 static-equity moves, and the top 12 immediate-score moves. Evaluate the deduplicated union with the same native legacy depth-two evaluator, `max_score` opponent reply, spread objective, and 48 fixed hidden-rack worlds drawn from the public unseen multiset. All candidates share each world and its evaluator seed.

Use worlds 1–24 to choose the highest-mean candidate in the deduplicated union. Use independent worlds 25–48 as holdout. Compare that discovery-selected candidate, Mitsake's production selected move, static-equity rank 1, and score rank 1 only on the holdout worlds. Report the production root-support coverage of the discovery-selected candidate, its full-legal-list static-equity rank, and mean opponent reply-score cost alongside the holdout spread values.

## Freeze and integrity

Freeze this protocol, runner, fresh public-state JSONL, source/binary hashes, NWL23 hash, and hardware before reading evaluator output. Both evaluation layers use the same rules and lexicon. Production search uses 12 candidates × 8 trials, one native worker, a 6,000 ms cap. Reference candidate evaluation uses 48 shared worlds per position, split 24/24 as above. Every candidate must be legal and unique; production support identities must map exactly to generated legal plays; all worlds must have the acting opponent-rack size and be drawn without replacement from the unseen multiset; every batch cell must be finite and completed. Any failure invalidates the whole position panel; no seed replacement or tuning on this cohort.

## Analysis and interpretation

Primary diagnostic is the mean per-position holdout utility difference (discovery-best union candidate minus production-selected candidate), with a paired-seed two-sided 95% t interval. Also report paired holdout differences versus static-equity rank 1, candidate coverage count with Wilson 95% interval, static-equity ranks, legal move counts, support size, and opponent max-score reply cost. A positive interval would identify a position-level ranking opportunity only; it does not imply competitive strength. No source/default change is authorized by this diagnostic. Any proposed intervention requires a separate fresh preregistered comparison and promotion safeguards.
