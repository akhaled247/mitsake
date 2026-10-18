# S3-D2 — Rust depth-2 rollout design

**Spec:** `docs/spec/strength-phase-s3.md`  
**Formula family:** EX-017 legacy depth-2 (`move.score − reply + counter + leave₂`).

## Scope (S3)

- Implement `search_choose_depth2` in `scrabble_native/src/search.rs`.
- PyO3 export + `native_search_choose_depth2` in `scrabble_engine/native_bridge.py`.
- `SearchAgent._rust_rollout_eligible` includes `rollout_depth==2` with same kwargs guards as depth-1.
- Parity: `tests/test_rust_depth2_parity.py` (Python vs Rust, opt-in depth-2).
- **No** champion default promotion; strength panel deferred to **EX-050** prereg.

## Cap behavior

- Wall clock cap `rollout_depth_ms_cap` (default 2500 ms) per `choose`, shared across all candidate×trial work.
- On cap or incomplete depth-2 trial: **depth-1 legacy fallback** for that trial (matches `agents._evaluate_depth2`).
- After global cap hit, subsequent trials use depth-1 only.

## Files

| File | Change |
| --- | --- |
| `scrabble_native/src/search.rs` | `search_choose_depth2`, trial helpers |
| `scrabble_native/src/lib.rs` | `search_choose_depth2` pyfunction |
| `scrabble_engine/native_bridge.py` | `native_search_choose_depth2` |
| `scrabble_engine/agents.py` | rust eligibility + dispatch |
| `tests/test_rust_depth2_parity.py` | parity |

## Cross-discipline note (OR)

Depth-2 is a **shallow lookahead** in a POMDP: hidden rack particles → sampled reply → **best** reply (level-1 opponent) → our best rejoinder. Cap converts to **anytime** search: when time runs out, revert to cheaper 1-ply estimator (bias–variance trade).

## Verification

```text
cd ai-vault-scrabble
maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_rust_depth2_parity.py tests/test_rust_search_parity.py -q
```
