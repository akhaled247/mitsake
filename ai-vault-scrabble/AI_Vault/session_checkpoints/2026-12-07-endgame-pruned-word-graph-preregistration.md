---
title: Endgame pruned-word-graph local correctness diagnostic — preregistration
audience: agent
agent_load: default
date: 2026-12-07
---

# Preregistration (before any checker run)

LOOP `NWL23-MACONDO-ELITE` / `POST_M959_DISTINCT_CANDIDATE` remains **ACTIVE**. This is a **local correctness/count diagnostic**, not a keep/revert court, not a game, not Macondo, not a seed reservation. Generator-order, streaming, MTD(f), TT action-order, and PVS remain closed **NO_CANDIDATE**. Compact-key and clone/GIL remain closed. Do not change engine source, defaults, champion, lexicon assets, or process-global native trie state.

## Objective

Independently reimplement (no GPL copy) a **search-time pruned word set** for bag-empty endgame positions: words still formable from **both racks plus the board**. Check that every word emitted by **full-trie legal move generation for both players** is covered. Supersets are allowed. Empty board must **not** prune. Record candidate word counts / estimated trie-byte representation versus the full in-place lexicon. No strength, Moves/Sec, Win Rate, or solve-time claim.

## Why this candidate is still open

Pinned Macondo **v0.13.9** (`8a2a24b89445e52162b37ff850e2c1f944fca797` / `github.com/domino14/macondo@v0.13.9`) `Solver.Init` defaults `prunedKWGOptim = true`; `Solver.Solve` may swap in `wordprune.GeneratePrunedKWG`. Mitsake exact endgame uses the process-global full trie only. Not implemented; not retired. Distinct from closed exact-search **knob** screens.

Macondo comments a typical solve-time cut. **That comment is not an expected local metric and is not a gate.**

## Frozen M951 input-state sources (in-place, read-only)

Same eight bag-empty eligible public states as the 2026-12-07 exact-endgame profile (`session_checkpoints/2026-12-07-exact-endgame-profile.md`):

| trace | turn_index |
| --- | ---: |
| `20298092` | 22 |
| `20298093` | 22 |
| `20298094` | 22 |
| `20298095` | 24 |
| `20298104` | 24 |
| `20298107` | 20 |
| `20298109` | 24 |
| `20298110` | 20 |

Paths: `ai-vault-scrabble/AI_Vault/experiments/M-951/data/<id>/independent_sampling/turns.jsonl` (existing frozen artifacts; do not mutate). Opponent rack is reconstructed only when `bag_count_before == 0` as the unseen remainder after board + acting rack (English 100-tile bag). Fail closed if that reconstruction disagrees with public rack sizes.

## In-place data / trie requirements

- Local Mitsake word list at `mitsake/lexicons/nwl23.txt` for the M951 arm (read in place; **must not leave this machine**; **must not be copied, printed, or uploaded**).
- Python `Lexicon` + `generate_plays` only. **Do not** call `init_trie`, `init_gaddag_from_words`, or otherwise mutate process-global native trie state.
- Fail closed (nonzero / `inputs_ok=false`) if any required trace file or the local word list is missing. Do not treat skip-as-absent as PASS.

## Completeness invariant (frozen)

For each non-empty-board position:

`words(full-trie generate_plays(board, rack0)) ∪ words(full-trie generate_plays(board, rack1)) ⊆ pruned_word_set`

`words(move)` = `main_word` plus `move.words`, length ≥ 2, uppercase. Pass/exchange contribute nothing.

**Allowed supersets:** extra pruned words that are not legal plays are not a failure.

**Empty-board behavior:** `prune_applicable = false`; do not build a pruned set; completeness is not scored (full trie remains the generator lexicon).

## Metrics (descriptive only)

Per position, and synthetic fixture:

- `full_lexicon_word_count`
- `pruned_word_count` (0 / omitted when prune not applicable)
- `pruned_over_full_word_ratio` = pruned / full (undefined when not applicable)
- `full_trie_bytes` / `pruned_trie_bytes` via `serialize_trie_for_native` on **local** Python tries (not installed into native)
- `legal_play_word_count` (union of both players; count only)
- `missing_legal_play_word_count` (count only; **never list the words**)
- `completeness_ok`

No elapsed-solve, Macondo, or ~20% time comparison.

## Stop rules

- Completeness FAIL if `missing_legal_play_word_count > 0` on any scored position.
- Empty-board FAIL if `prune_applicable` is true.
- Missing in-place inputs FAIL closed.
- Do not retune the independent overlay after seeing M951 counts.
- Do not implement engine prune, change defaults, reserve `20299175`, or start a game from this diagnostic.

## Explicit non-claims

No official seed use/reserve. No game. No Macondo process. No benchmark.py. No champion/default change. No NWL23 transfer. No strength or thinking-time claim. Independent algorithm only; do not copy GPL Macondo/MAGPIE sources into the repo.

## Artifacts (to be written only after the focused checker/tests)

- Checker: `mitsake/scrabble_engine/endgame_pruned_word_graph.py`
- CLI: `mitsake/scripts/endgame_pruned_word_graph_checker.py`
- Tests: `mitsake/tests/test_endgame_pruned_word_graph.py`
- Results pointer: `session_checkpoints/2026-12-07-endgame-pruned-word-graph-diagnostic.md` (counts/provenance only)
