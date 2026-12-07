---
title: Search-root-exchanges clean hybrid bundles
audience: agent
agent_load: default
date: 2026-12-06
---

# Search-root-exchanges clean candidate packaging

Packaging only. No official seed, match, benchmark, commit, reset, or main-tree source/test edits. Main installed `.pyd` unchanged (`a7950ac75ed617429bfde5f2fc11869a84934c834fb844d52e16ea8931fbceb6`).

## Temp worktree

`C:\Users\abdul\AppData\Local\Temp\scrabble-search-root-exchanges-clean-20261206-175116` detached at `e72ac1e0`.

Ported into temp `search.rs` / `lib.rs` only: SearchRoot, exchange ranking/accounting, court, `search_choose_depth2_with_root_exchanges`, feature bool, TLS getter, PyO3 FFI, focused Rust tests. Ordinary trial path still `generate_plays_best`. Excluded entire dirty `movegen.rs` and profiler wrappers (`best_play_profiled`, `arm_depth2_first_*`, `snapshot_generate_plays_best_profile`, `generate_plays_best_first_*_maybe_profiled`). Python package copied from dirty main (146 files, byte-identical).

## Build

Isolated `maturin build --release` (not `develop`) with venv interpreter. Focused `cargo test --lib search_root_exchange` compiled; the test EXE did not run (`STATUS_DLL_NOT_FOUND` / WindowsApps python DLL).

Candidate `.pyd` contains `last_depth2_chosen_exchange` and `search_root_exchanges`; not `best_play_profiled`.

## Bundles

- Candidate: `experiments/BENCH-search-root-exchanges-clean-candidate.zip` SHA-256 `9b3820eea90137acbd10763dd92d352f8a4d718361979b4afb5e3863bf80a44d` native `8b5eab10e25041031b736a074e6821916aa185ec00f7419c7c2391c91913019f`
- Baseline: `experiments/BENCH-search-root-exchanges-clean-baseline.zip` SHA-256 `c32519fc6eae5b9c55c041ad8e27f0e7424340681dc99e647d50aae00191aac7` native extracted from fused `88bf1b05e0cca275e8f53189afb380cb4ce7cd5bf1b18c3641a074e3c27424ce` pyd `90940981d61945dcff623df9f0176033ee8837e1ea807a43294c5022f3eb6abf`

`validate_engine_bundle` + `require_native_only_bundle_delta`: Python members identical; exactly one native member differs. Baseline sidecar native_source_* copied from fused KEEP sidecar.

HEAD vs fused `search.rs`: fused recorded size 476990 hash `6b9f09c8…`; HEAD LF blob 464632 hash `98507e46…`; HEAD CRLF size 477016 (26 bytes larger than fused recorded size). Not exact source identity. Many other candidate source-input hashes differ from fused because the temp checkout is CRLF while fused sidecar sizes match LF for those files; `movegen.rs` was not a candidate delta.
