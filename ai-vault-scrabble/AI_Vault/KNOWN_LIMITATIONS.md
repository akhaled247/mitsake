# Known limitations

These are gaps, not open test failures.

- **Rules audit (2026-10-11):** See `RULES_COMPLIANCE_AUDIT_2026-10-11.md`. Mechanical rules on ENABLE are well tested. Tournament procedure is specified in `WESPA_V5_1_TOURNAMENT_GAPS_2026-10-12.md` and is not implemented.
- Lexicon is ENABLE, not CSW. WESPA Rules V5.1 Appendix 2 names Collins Official SCRABBLE Words, 5th edition (2019). This PDF does not name CSW24. A user path can be loaded; the reports still must not call ENABLE a CSW list.
- Blank move generation is checked against an independent window enumerator and hand scores (`tests/test_blank_movegen.py`). That is not a full-board diff against another engine.
- `play_match` stops at 120 turns if the game has not ended. That is a safety guard (D-014), not a WESPA rule. `end_reason="turn_limit"` does not settle racks. Match aggregates omit those games. A legal pass-heavy game can still hit the guard.
- No challenge rule. Illegal words are rejected before they are placed. In a human game a phony can stand if nobody challenges it.
- No game clock, overtime, or forfeit.
- Generator is a trie scan, not a GADDAG. Search at 5×4 (Python): ~17 reply gens/s opening, ~5.7/s crowded. With `SCRABBLE_NATIVE=1` (EX-010): ~160/s opening and ~88/s crowded on same fixtures; root `generate_plays` still Python.
- Native movegen (`scrabble_native`) covers only `generate_plays_max_score`; requires wheel build and `SCRABBLE_NATIVE=1`.
- Heuristic leave values are hand-written placeholders. HY-001 did not show they beat score.
- `SearchAgent` looks one opponent reply deep. It does not resimulate our next draw, and it does not infer the rack from earlier moves. It only uses the unseen multiset.
- Exact endgame solver exists for **bag empty** with **both racks known on `Game`** (`endgame.solve_exact`). Not wired to CLI agents; not used from `PublicView` with hidden rack while tiles remain in the bag. `_legal_actions` includes a voluntary pass after the generated plays (B-003, fixed 2026-10-12). The table key includes `root_player` and `Lexicon.cache_token()` (session 15). It still stores a cutoff value with no bound flag. A full-minimax comparison did not find a wrong root inside one search; that is not a proof for every position. One-ply rollouts also omit playout bonuses. EX-014 preregisters that as HY-015 and does not implement it. The 2026-10-13 addendum is in `SEARCH_OBJECTIVE_AUDIT_2026-10-12.md`.
- Completeness was checked against an independent enumerator on racks of a few tiles and on constructed hooks, not by diffing a full-board move list against Quackle.
- `uniform` random is implemented and unit-level, but it was not the HY-002 opponent. HY-002 used play-biased random.
- One-game JSON summaries used to emit `NaN`. `summarize` now returns null when `n < 2`. The seed-7 demo file was edited to null after the run; the win and the +119 spread were not recomputed.
- No package license has been chosen. ENABLE's own public-domain terms still apply to `lexicons/enable1.txt`.
- Web UI: in-memory sessions only (lost on server restart); no auth (localhost binding only); AI turn is client-triggered via `POST .../ai-turn`; `search` agent can take seconds per move on Python path; session 8 did not include interactive browser QA.
- **Playing strength:** EX-013 (40 games, ENABLE, max_score reply): search vs heuristic 17–23 (`legacy` rollout) / 18–22 (`equity_minus_reply_score`); paired Δspread +2.1 — inconclusive, default unchanged. EX-012 (reply model) separate: inconclusive +10.15. Session 9 (20 games): 9–11. Exact endgame (≤6 tiles) gives a small paired gain vs greedy, not a strategic fix.
- Rollout on the default path still uses `score − max_reply + leave`, not full `equity`, while candidate filtering uses `equity`. EX-013 showed changing only the rollout term rarely alters chosen moves (3/40 games).
- Exact endgame in search is capped at six combined rack tiles; larger empty-bag positions still use rollouts.
