# Known limitations

These are gaps, not open test failures.

- Lexicon is ENABLE, not CSW24. A word the engine plays can be illegal in a WESPA event, and a legal CSW24 word can be missing.
- No challenge rule. Illegal words are rejected before they are placed. In a human game a phony can stand if nobody challenges it.
- No game clock, overtime, or forfeit.
- Generator is a trie scan, not a GADDAG. About 40 ms per position on this CPU. Search is about 10 opponent replies per second at 5×4.
- Heuristic leave values are hand-written placeholders. HY-001 did not show they beat score.
- `SearchAgent` looks one opponent reply deep. It does not resimulate our next draw, and it does not infer the rack from earlier moves. It only uses the unseen multiset.
- Endgame solver does not exist. Going out is scored correctly after the last move; the choice of that move is still one-ply or a short sample.
- Completeness was checked against an independent enumerator on racks of a few tiles and on constructed hooks, not by diffing a full-board move list against Quackle.
- `uniform` random is implemented and unit-level, but it was not the HY-002 opponent. HY-002 used play-biased random.
- One-game JSON summaries used to emit `NaN`. `summarize` now returns null when `n < 2`. The seed-7 demo file was edited to null after the run; the win and the +119 spread were not recomputed.
- No package license has been chosen. ENABLE's own public-domain terms still apply to `lexicons/enable1.txt`.
