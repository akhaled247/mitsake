# EX-008 results: Native `generate_plays_max_score` prototype

Status: **completed (session 6)** — parity gate passed; benchmark gate passed.

## Toolchain

| Tool | Version |
| --- | --- |
| rustc | 1.99.0 (b940084d7 2026-09-28) |
| cargo | 1.99.0 (5f94df478 2026-08-27) |
| Python | 3.13.14 |
| PyO3 | 0.22.6 (via maturin 1.x build) |

Install: `rustup` already present under `%USERPROFILE%\.cargo\bin` (winget package reported installed). Wheel built with `python -m maturin build --release -o dist_native` and `pip install dist_native/scrabble_engine-*.whl`.

## Interface (Python ↔ Rust)

| Input | Encoding |
| --- | --- |
| Board | 225 bytes: `0` empty; else `(ord(letter)-64) \| 0x80` if played blank |
| Rack | 27× int counts (A–Z + blank index 26), same as `moves._rack_counts` |
| Cross masks | 450× uint32: row-major cell, then H mask, V mask; from `BoardGenContext.cross_mask` |
| Trie | DFS-packed nodes: `u32` count, per node `terminal u8`, `n_edges u8`, edges `(letter_idx u8, child u32 LE)` |

Output: `(max_score: int, count: int)` matching `PlaySearchSummary`.

Routing: `SCRABBLE_NATIVE=1` env → `moves.generate_plays_max_score` calls `native_bridge.native_max_play_score`. Trie reloads when lexicon `(name, path)` changes (fixes first-wins bug with small in-memory lexicons in tests).

## Validation

| Gate | Result |
| --- | --- |
| `pytest` (no env) | 49 passed (45 core + 4 native parity) |
| `pytest` with `SCRABBLE_NATIVE=1` | 49 passed |
| Fixtures: opening, after_one_greedy, empty board | max score + count = full `generate_plays` |
| Property: 100 random racks × 3 boards (opening, crowded, empty), seed 808 | all matched |

## Benchmark (preregistered crowded reply microbench)

Command:

```text
set PYTHONPATH=.
python scripts/benchmark_native_reply.py
```

Position: `build_after_one_greedy_opening(sample_opening.json)`. 20× `generate_plays_max_score` per outer run, 5 outer means, 3 warmup. Legal plays per sampled rack: **354**.

| Path | ms/call | gens/s |
| --- | ---: | ---: |
| Python reference | 29.97 | 33.37 |
| Native (`SCRABBLE_NATIVE=1`, includes pack + PyO3) | 1.34 | 747.00 |
| Pack board + cross masks only (Python) | ~0.13 | — |

Speedup (Python/native end-to-end per call): **~22.4×** (gate ≥1.5×: **PASS**).

Trie init (ENABLE serialize + `init_trie`): ~0.15 s one-time per process/lexicon (not in per-call table).

## Limitations

- Only `generate_plays_max_score` is native; root `generate_plays` list API unchanged.
- Cross masks still computed in Python each call (dominant glue cost at ~0.35 ms vs ~1.34 ms total native path).
- Requires built wheel / `maturin develop` on Windows; not wired into default CI.
- No playing-strength claim; performance only.

## Decision

Safe to use for opponent reply evaluation when extension is installed and `SCRABBLE_NATIVE=1` is set. Default remains Python until opt-in.

## Session 7 follow-up (EX-010)

Full `SearchAgent` benchmark (not isolated reply gen): crowded position ~15× wall-time reduction with identical move and `opponent_legal_moves_total`. See `EX-010_native_full_search_validation.md`.
