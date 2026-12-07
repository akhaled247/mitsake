---
title: Opt-in depth-2 search root exchanges (implementation)
audience: agent
agent_load: default
date: 2026-12-06
---

# Search root exchanges (opt-in, default off)

Implemented tagged play/exchange root candidates for native depth-2 only. Champion/`consider_exchanges` unchanged. No seed, match, bundle, or TASK/RESEARCH_LOG update.

## Knob

- `SearchAgent(search_root_exchanges=False)` and env `MITSAKE_SEARCH_ROOT_EXCHANGES=1|true|yes`
- Separate from `consider_exchanges` (both true raises)
- Python engine + flag raises at `choose` (no silent ignore)
- Native court: `rollout_depth=2`, `allocator=uniform`, `transition=legacy`, pool `equity` or `equity_score_union`

## Flow

1. Generate legal plays; if `bag_count >= 7`, enumerate unique exchanged multisets.
2. Rank mixed roots by static equity: plays `score+KLV(leave)-exposure`; exchanges `0+KLV(kept)`. Cap = `candidates` (union pool may exceed, same as plays).
3. Each ranked root gets the same `trials` budget.
4. Exchange trial: sample opponent from unseen; bag = unseen − opponent; draw K from bag without replacement; return exchanged tiles; board/score 0; our rack = kept + drawn; then opponent reply + own response on that world.
5. Chosen exchange returns `Move(kind=exchange)` via `last_depth2_chosen_exchange()` (PyO3 12-tuple limit). Not encoded as empty `ScoredPlacement`.

## Tile accounting

Draw-before-return is exact on the residual bag. No sampling approximation. Legacy depth-2 still does not terminate on six scoreless turns (same as play roots); exchange contributes 0 score and increments consecutive zeros only on real `Game.apply`.

## Tests (focused only)

- Rust `search_root_exchange_tests`: 3 passed (47/63 multisets; bag<7 empty; draw-before-return + conservation).
- Pytest `tests/test_search_root_exchanges.py`: 8 tests in file; plus paired isolation nodes. Latest focused run **11 passed** (exchange file + 3 isolation tests). `test_depth2_search_matches_python_opening` included.

## Frozen-baseline ABI (2026-12-06 follow-up)

`native_search_choose_depth2` calls legacy arity when `agent.search_root_exchanges` is false (no extra bool; never accesses `last_depth2_chosen_exchange`). Feature-true path passes `True` and reads the getter. Spy: `test_native_search_choose_depth2_legacy_abi_skips_exchanges_arg_and_getter`.

## Paired isolation

`--candidate-search-root-exchanges` (default false) sets `MITSAKE_SEARCH_ROOT_EXCHANGES=1` only on candidate isolated match/movegen. Baseline and flag-off pop inherited values. Opening-2LS CLI/env not restored.

## Files

`mitsake/scrabble_native/src/search.rs`, `lib.rs`; `mitsake/scrabble_engine/agents.py`, `native_bridge.py`; `mitsake/tests/test_search_root_exchanges.py`; `benchmarks/paired_engine_benchmark.py`; `mitsake/tests/test_paired_engine_benchmark.py`

Exchange candidates **do** receive the same per-root trial count as plays on this court (`visits == trials` in the 4×1 fixture). No seed, match, commit, or reset.
