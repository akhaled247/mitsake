# EX-010: Native path full-search validation (session 7)

Status: **completed** — crowded and opening fixed positions; parity via identical moves and reply totals.

## Environment

| Item | Value |
| --- | --- |
| Date | 2026-10-10, session 7 |
| Python | 3.13.14 |
| Lexicon | ENABLE (`lexicons/enable1.txt`) |
| Opening fixture | `AI_Vault/experiments/sample_opening.json` |
| Search budget | seed **0**, **5** candidates × **4** trials (20 opponent reply gens per decision) |
| Native | Prebuilt `scrabble_native` wheel installed; `SCRABBLE_NATIVE=1` |
| rustc in PATH | **No** (wheel only; build toolchain not required for this run) |

## Commands

Full suite (one shot each path):

```text
cd ai-vault-scrabble
python -m pytest -q
set SCRABBLE_NATIVE=1
python -m pytest -q

python -m scrabble_engine.search_benchmark --json-out AI_Vault/experiments/search_benchmark_suite_session7_python_2026-10-10.json

set SCRABBLE_NATIVE=1
python -m scrabble_engine.search_benchmark --json-out AI_Vault/experiments/search_benchmark_suite_session7_native_2026-10-10.json
```

Repeated crowded position (warmup 2, outer 5, same seed/budget):

```text
python -c "<inline: PositionBench after_one_greedy_opening, benchmark_position loop>"
```

Microbench sanity (session 6 reproduction):

```text
set PYTHONPATH=.
python scripts/benchmark_native_reply.py
```

## Tests

| Run | Result |
| --- | --- |
| `pytest` (no env) | **49 passed** |
| `pytest` (`SCRABBLE_NATIVE=1`) | **49 passed** |

## Full-search results — crowded (`after_one_greedy_opening`)

Session 5 Python baseline (EX-009): search wall **3.44 s**, **5.81** reply gens/s, move **`7G FACT 27`**, `opponent_legal_moves_total` **58700**.

| Path | Wall (single suite run) | Reply gens/s | Move | Opp legal total |
| --- | ---: | ---: | --- | ---: |
| Python | 4.18 s | 4.78 | `7G FACT 27` | 58700 |
| Native | 0.22 s | 89.89 | `7G FACT 27` | 58700 |

Repeated runs (5×, after warmup):

| Path | Wall mean ± σ | Reply gens/s mean | Speedup (wall) |
| --- | --- | --- | ---: |
| Python | 3.51 ± 0.13 s | 5.71 | — |
| Native | 0.23 ± 0.01 s | 87.62 | **~15.4×** |

**Correctness:** Same selected move and score; same `opponent_legal_moves_total` and `opponent_legal_moves_max` (19036) as session 5.

## Full-search results — opening (`opening_seed7`)

| Path | Wall (single suite) | Reply gens/s | Move |
| --- | ---: | ---: | --- |
| Python | 1.18 s | 16.89 | `H8 PIBAL 20` |
| Native | 1.30 s | 15.38 | `H8 PIBAL 20` |

Single native run was slightly slower (likely cold trie init in process). Repeated runs (5×, warmup 2):

| Path | Wall mean | Reply gens/s mean | Speedup |
| --- | ---: | ---: | ---: |
| Python | 1.19 s | 16.80 | — |
| Native | 0.13 s | 160.37 | **~9.5×** |

Same move/score in all runs.

## Microbench (isolated reply gen, crowded rack)

| Path | ms/call | gens/s |
| --- | ---: | ---: |
| Python | 31.18 | 32.07 |
| Native | 1.15 | 870.51 |

Speedup ~27× per call; full-search crowded ~15× (root `generate_plays` + Python simulation loop still dominate).

## Conclusion

Native acceleration **transfers to full search** on the preregistered crowded position with **no search-result regression** in this fixture. Opening benefits after warmup. Not a playing-strength claim.

## Artifacts

- `search_benchmark_suite_session7_python_2026-10-10.json`
- `search_benchmark_suite_session7_native_2026-10-10.json`
