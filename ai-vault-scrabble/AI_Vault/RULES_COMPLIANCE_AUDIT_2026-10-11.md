# Rules compliance audit — 2026-10-11

Auditor: Cursor agent session (rules-compliance task).  
Scope: `ai-vault-scrabble/scrabble_engine` (+ `scrabble_native`, `web/`, CLI).  
Git: dirty `master`, uncommitted work preserved; no code resets.  
Long-term target: WESPA tournament mechanics + **CSW24** word source. **This engine loads ENABLE, not CSW24.**

## 1. Executive summary

| Area | Assessment |
| --- | --- |
| Board geometry, placement, connectivity, cross-words | **Strong** — centralized in `rules.score_placements`; covered by `test_scoring.py`, `test_moves.py` (brute parity), `test_game.py` |
| Scoring (premiums, blanks, bingo, multi-word) | **Strong** — hand-derived fixtures in `test_scoring.py`; premiums-on-new-tiles-only verified |
| Rack / bag / exchange / pass / tile conservation | **Strong** — `tiles.py`, `game.py`; WESPA exchange draw order tested |
| WESPA endgame (`wespa_double`, `transfer`, six zeros) | **Implemented and tested** — matches WESPA V5.1 §5.1.4(a), §5.2 as coded in D-004 |
| Challenge / clock / resignation / adjudication procedure | **Not implemented** (documented D-005, D-006) — engine adjudicates words before placement |
| CSW24 lexicon | **Not in repo** (D-002) — mechanical compliance ≠ tournament word validity |
| Native max-score movegen | **Parity verified** when `scrabble_native` installed (`test_native_max_score.py`) |
| Web / API information privacy | **Adequate for localhost** — `public_state` hides opponent rack and bag order |
| Tournament readiness | **No** — missing challenge mode, clock, CSW24, resignation, and full director procedures |

**Overall:** Suitable as a **research engine with WESPA-aligned core mechanics on ENABLE**. Not tournament-ready for WESPA-rated human play without challenge/clock/official lexicon and procedural layers.

## 2. Governing ruleset and authoritative sources

| ID | Source | Version / date | URL | What it governs in this audit |
| --- | --- | --- | --- | --- |
| R-08 | WESPA Game Rules | V5.1, issued 14 Nov 2021 | https://wespa.org/docs/Rules-V5.1.pdf | Exchange (≥7 in bag), six zero-score turns, play-out adjustment §5.1.4, challenge procedure (referenced, not implemented), timer mandatory §1.4 |
| R-08 App.1 | Mattel Standard Rules (via WESPA PDF) | © Mattel 2006 | same PDF | 15×15 board, premiums, bingo +50 after multipliers, blank scoring, placement connectivity |
| R-08 App.2 | Official word source | CSW 2019 edition named in PDF | same PDF | WESPA mandates official Collins list; **project uses ENABLE** (R-09) |
| R-09 | ENABLE / `enable1.txt` | public domain per R-09 | `lexicons/enable1.txt` | Development lexicon only |
| R-10 | CSW24 (secondary) | Jan 2025 per R-10 | Collins tools / Wikipedia in R-10 | **Not downloaded or vendored** |
| D-004 | Project decision | — | `DECISION_LOG.md` | Default `wespa_double`; `transfer` option; six zeros; exchange min bag 7 |
| D-005 | Project decision | — | `DECISION_LOG.md` | Pre-placement adjudication; no phony-on-board challenge flow |

**Ambiguities / variations noted**

- WESPA §1.1(b)(ii): games under WESPA rules **do not** end on two consecutive passes (Mattel App.1 allows that). Engine uses **six consecutive zero-score turns** (§5.2), not double-pass — **correct for WESPA default**.
- §5.2 includes zero-score turns from **successful challenges**; with D-005, challenges are absent — behavior is consistent with engine-vs-engine, not full human procedure.
- §5.1.4(a)(i) vs (ii): engine implements both via `endgame_mode`.
- Turn element order (§3.1.1: score announcement and timer before draw): **not modeled**; state updates remain draw-after-play, which matches game outcome for legal play.

## 3. Compliance matrix

Legend: **PASS** = traced implementation + test evidence; **PARTIAL** = core behavior present, gaps noted; **NOT IMPLEMENTED**; **UNVERIFIED** = not established against authority.

### A. Board geometry and tile placement

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| 15×15 board | App.1 | `board.BOARD_SIZE`, `Board` | `test_tiles_board.py` | PASS |
| Center star (opening cover) | App.1 | `rules._score_placements_inner` + `tiles.CENTER` (7,7) | `test_scoring.py` (center, gap) | PASS |
| H/V words only | App.1 | `_infer_direction`, axis checks | `test_scoring.py`, `test_moves.py` | PASS |
| Main word continuous, no gaps | App.1 | span walk + `gap in the main word` | `test_scoring.py` | PASS |
| All new tiles in valid words (main + crosses) | App.1 | cross loop in `rules.py` | `test_scoring.py` (`test_cross_word_shares_the_new_premium`) | PASS |
| Connected placement | App.1 | `_require_connection_on_nonempty` | `test_scoring.py` (diagonal) | PASS |
| No overwrite of existing tiles | App.1 | occupied-square check | `test_scoring.py` | PASS |
| Multi cross-words in one turn | App.1 | per-placement `_cross_span` | `test_scoring.py`, `test_moves.py` | PASS |
| Board edges | App.1 | `in_bounds` | `test_scoring.py` (off-board via moves) | PASS |
| Blank designation | App.1 §3.8 / App.1 blanks | `Placement.is_blank`, `Tile.token()` lower case | `test_scoring.py`, `test_moves.py` (`test_blank_opening`) | PASS |

### B. Word legality and challenges

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| Lexicon membership for all formed words | App.1 | `lexicon.words` in `rules.py` | `test_scoring.py`, `test_moves.py` | PASS (for loaded lexicon) |
| Normalization A–Z, length 2–15 | Project + Scrabble | `lexicon.Lexicon.add` | `test_lexicon_cross.py` | PASS |
| Invalid play no state mutation | App.1 spirit | `Game._play` scores before `_take_placements` | `test_game.py` **`test_rejected_play_leaves_state_unchanged`** (added this audit), `test_web_api.py` | PASS |
| Challenge / phony on board | WESPA §4.x, App.1 challenge | — | — | **NOT IMPLEMENTED** (D-005) |
| CSW24 validity | WESPA App.2 | ENABLE loader | — | **FAIL** vs target (expected; D-002) |
| Distinction lexicon vs mechanics | — | docs | this report | PASS (documented) |

### C. Scoring

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| Letter/word multipliers | App.1 | `PREMIUMS`, `_score_word` | `test_scoring.py` (HELLO 24, TW/DW stacks) | PASS |
| Premiums only on newly placed tiles | App.1 | `(row,col) in new_squares` | `test_scoring.py` `test_existing_letter_does_not_reuse_premium` | PASS |
| Blank = 0, DW/TW still apply | App.1 | `face_value`, `_score_word` | `test_scoring.py` blank tests | PASS |
| Bingo +50 after multipliers | App.1, R-08 | `BINGO_BONUS` after word totals | `test_scoring.py` RETAINS 64, 78 | PASS |
| Multiple words scored independently | App.1 | loop over placements | `test_cross_word_shares_the_new_premium` (score 8 hand-check) | PASS |
| Endgame rack adjustment | WESPA §5.1.4 | `Game._settle_playout` | `test_game.py` playout modes | PASS |
| Six zeros rack deduction | WESPA §5.2 | `Game._settle_six_zeros` | `test_game.py`, `test_web_api.py` | PASS |

### D. Rack, bag, and turn mechanics

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| 100 tiles, 2 blanks, values | App.1 | `tiles.DISTRIBUTION` | `test_tiles_board.py` | PASS |
| Rack size 7, refill after play | App.1 | `Game._play` → `_draw` | `test_game.py` deal | PASS |
| Tile conservation | Project | `assert_tile_invariant` | `test_game.py` | PASS |
| Exchange if bag ≥ 7, score 0 | WESPA §3.2 | `EXCHANGE_MIN_BAG`, `_exchange` | `test_game.py` | PASS |
| WESPA draw-before-return exchange order | WESPA §3.2.1(f–g) | `_exchange` draw then `bag.extend` | `test_game.py` `test_exchange_draws_before_returning` | PASS |
| Partial draw when bag empty | App.1 | `_draw` breaks on empty bag | UNVERIFIED dedicated test | PARTIAL |
| Pass / zero streak | WESPA §5.2 | `_finish_turn` | `test_game.py`, web test | PASS |
| Turn alternation | App.1 | `_finish_turn` | `test_web_api.py` | PASS |
| Seeded reproducibility | Project | `Game.new(seed)` | `test_game.py` deterministic deal | PASS |

### E. Endgame and tournament procedure

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| End when rack empty after play | App.1 | `_finish_turn` → `_settle_playout` | `test_game.py` | PASS |
| `wespa_double` = +2× opponent rack | WESPA §5.1.4(a)(i) | `ENDGAME_DOUBLE` | `test_game.py` | PASS |
| `transfer` mode | §5.1.4(a)(ii) | `ENDGAME_TRANSFER` | `test_game.py` | PASS |
| Exact endgame solver | Project | `endgame.solve_exact` | `test_endgame.py`, `test_search_endgame.py` | PASS (uses `Game.apply`) |
| Clock / overtime | WESPA §1.4, §5.3 | — | — | NOT IMPLEMENTED |
| Challenge on play-out hold | WESPA §5.1.2 | — | — | NOT IMPLEMENTED |
| Resignation §5.7 | WESPA | — | — | NOT IMPLEMENTED |

### F. State integrity, API, UI, privacy

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| Atomic illegal rejection | — | `Game.apply`, web handlers | `test_rejected_play_leaves_state_unchanged`, web invalid play | PASS |
| JSON save/load | Project | `Game.to_dict` / `from_dict` | `test_game.py` roundtrip | PASS |
| Public view hides opponent rack | — | `PublicView`, `web_state.public_state` | `test_game.py`, `test_web_api.py` | PASS |
| Agents use same `Game.apply` | — | `agents` → `Move` | `test_agents.py` smoke | PARTIAL |
| Game over rejects play | — | `apply` guard | web tests | PASS |

### G. Move generation and AI consistency

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| Generated plays legal | — | `moves.generate_plays` → `score_placements` | `test_moves.py` brute `assert_same` | PASS (non-blank brute) |
| Max-score / count parity | — | `generate_plays_max_score` | `test_max_score_generation.py`, `test_native_max_score.py` | PASS |
| Native/Python parity | EX-008/010 | `native_bridge`, `SCRABBLE_NATIVE=1` | `test_native_max_score.py` | PASS (extension installed) |
| Search/heuristics override legality | — | agents call `generate_plays` / `apply` | — | PASS (no bypass found) |
| Blank exhaustive oracle | — | brute in `test_moves.py` skips blanks | `test_blank_opening` only | PARTIAL |

### H. CLI and product behavior

| Req | Authority | Code path | Tests | Result |
| --- | --- | --- | --- | --- |
| CLI endgame flags | README | `cli.py` | `test_cli.py` | PARTIAL (smoke) |
| Web API legality | — | `web_server.py` | `test_web_api.py` | PASS |
| Docs vs backend | README | matches `game.py` | manual | PASS |
| Tournament features in UI | — | no challenge UI | — | NOT IMPLEMENTED |

## 4. Findings (ranked)

### Critical

None identified. No traced path allows illegal words on the board or silent score corruption under normal `Game.apply` / `score_placements` use.

### High

| ID | Finding | Impact | Evidence | Recommendation |
| --- | --- | --- | --- | --- |
| H-01 | **ENABLE ≠ CSW24** | Plays valid in engine may be phonies in WESPA; CSW words may be missing | D-002, `lexicon.load_wordlist` → `enable1.txt`, R-10 | User-supplied licensed CSW path; separate compliance test suite on that file |
| H-02 | **No challenge procedure** | Human tournament flow (phony stands, challenge penalties, §5.2 challenge zeros) absent | D-005, no `challenge` in codebase | Optional `challenge_mode` for human UI; keep adjudicated mode for AI |
| H-03 | **Not tournament procedure complete** | No clock, resignation, director rules | WESPA §1.4, §5.3, §5.7; `KNOWN_LIMITATIONS.md` | Document scope; add only if product goal includes rated play |

### Medium

| ID | Finding | Impact | Evidence | Recommendation |
| --- | --- | --- | --- | --- |
| M-01 | `play_match` **120-turn guard** | Rare long games could end with `end_reason="turn_limit"` incorrectly | `game.play_match` guard | Raise cap or remove when `consecutive_zeros` / bag state allows natural end |
| M-02 | **Brute move oracle skips blanks** | Blank movegen less exhaustively proven than letters | `test_moves.brute_map` | Extend brute or property tests for `?` on small lexicons |
| M-03 | **WESPA turn timing** not modeled | No effect on legality; affects clock training | §3.1.1 order | Out of scope unless clock added |

### Low

| ID | Finding | Impact | Evidence | Recommendation |
| --- | --- | --- | --- | --- |
| L-01 | Mattel **double-pass end** not available | Correct for WESPA; NA house rule absent | §1.1(b)(ii) vs App.1 | Optional config if ever needed |
| L-02 | Board orientation / misorientation | Not enforced | §3.1.3 | Low priority |
| L-03 | `save` JSON contains full racks | Save file is full information | `Game.to_dict` | Warn in docs; not exposed via `public_state` |

## 5. Tests run (this audit)

Commands (from `C:\GitHub\scrabble\ai-vault-scrabble`):

```text
python -m pytest -q
set SCRABBLE_NATIVE=1 & python -m pytest -q
python -m pytest tests/test_game.py::test_rejected_play_leaves_state_unchanged -q
```

| Run | Result |
| --- | --- |
| Baseline `pytest -q` | **70 passed**, **1 skipped** (`test_web_api.py::test_exchange_and_pass` when rack lacks blank) |
| `SCRABBLE_NATIVE=1` | **70 passed**, **1 skipped** (same; `scrabble_native` import OK on audit machine) |
| After adding atomicity test | **71 passed**, **1 skipped** (final full run) |

**Skipped / unverified**

- Interactive browser QA (session 8 note).
- Full-board move list vs external engine (Quackle/Macondo).
- CSW24 word coverage (no list in repo).

## 6. Fixes made during audit

| Change | Rationale |
| --- | --- |
| `tests/test_game.py`: `test_rejected_play_leaves_state_unchanged` | Closes evidence gap for atomic rejection at `Game.apply` (matrix B. invalid play) |

No production rule logic changed.

## 7. Mechanical vs CSW24 compliance

| Layer | Status |
| --- | --- |
| Board, placement, scoring, bag, WESPA endgame modes on **ENABLE** | Audited; tests pass |
| Word acceptability under **CSW24** | **Not claimed** — requires official lexicon file user may legally use |
| WESPA **match procedure** (challenge, clock, resignation) | **Not implemented** |

## 8. Prioritized remediation plan

1. **Lexicon:** Add configurable CSW path (user-provided); regression tests that only assert loader stats and spot words, not vendored data.
2. **Human play:** Challenge mode (optional): allow play with post-hoc challenge per WESPA; integrate with §5.2 zero-turn counting.
3. **Tests:** Blank-aware brute or seeded property tests for `generate_plays`; partial-draw with empty bag fixture.
4. **Safety:** Review `play_match` turn cap for correspondence-style games.
5. **Product:** Keep README/vault explicit: research engine, not WESPA match director replacement.

## 9. Code reference index (authoritative paths)

| Concern | Primary modules |
| --- | --- |
| Legality + scoring | `scrabble_engine/rules.py` — `score_placements`, `_score_word` |
| Game state | `scrabble_engine/game.py` — `Game.apply`, `_settle_playout`, `_settle_six_zeros` |
| Movegen | `scrabble_engine/moves.py` — `generate_plays`, `generate_plays_max_score` |
| Board / premiums | `scrabble_engine/board.py`, `scrabble_engine/tiles.py` |
| Lexicon | `scrabble_engine/lexicon.py` |
| Web privacy | `scrabble_engine/web_state.py`, `scrabble_engine/web_server.py` |
| Native | `scrabble_engine/native_bridge.py`, `scrabble_native/src/score.rs` |

---

*Audit complete 2026-10-11. EX-013 `match_eval` processes were not started or stopped during this session.*
