# EX-008 (preregistered): Native move-generation prototype

Status: **completed (session 6)** — see `EX-008_native_movegen_results.md`.

## Motivation (measured)

After EX-007 + EX-009, crowded 5×4 search ~3.44 s (~5.8 reply gens/s). Profile (`profile_crowded_after_greedy_2026-10-10_session4_top40.txt`, post–EX-007) still shows **trie `walk` ~4 s tottime** and **~59k `placement_score_total` calls** per decision. Python micro-opts are yielding diminishing returns; ~9× gap to provisional 50 reply gens/s remains.

## Scope (minimal)

One exported function, Python reference unchanged:

```text
max_play_score(board_bytes, rack_counts[27], cross_masks, trie_handle) -> (max_score: int, count: int)
```

- **Board:** 15×15 cell encoding (letter + blank flag), immutable for one call.
- **Rack:** length-27 int array (matches `moves._rack_counts`).
- **Cross masks:** precomputed per empty cell per direction for the board fingerprint (reuse `BoardGenContext` logic in Python for prototype; native may accept mask table).
- **Trie:** serialized ENABLE trie (sorted edges per node, terminal flag) loaded once.
- **Output:** must match `generate_plays_max_score` on fixed fixtures (opening, `after_one_greedy_opening`, tiny lexicon tests).

## Validation gate

1. All existing `pytest` pass with optional env flag `SCRABBLE_NATIVE=1` routing only `generate_plays_max_score` (not root list gen initially).
2. Property test: 100 random racks on 3 saved JSON boards — max score and count equal Python.
3. Benchmark: ≥1.5× wall time on crowded reply-only microbench (20× `generate_plays_max_score` on saved position).

## Integration preference

- **Rust + PyO3/maturin** on Windows: single extension module, GIL released during walk.
- **Go:** cgo or subprocess IPC — higher glue cost on Windows; defer unless Rust blocked.

## Non-goals

Full GADDAG, CSW24, replacing `generate_plays` list API, or CLI changes in first prototype.

## Unblock

User installs Rust toolchain; then implement EX-008 phase 1 per this doc.
