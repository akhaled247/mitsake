# EX-257 disposition: incremental contexts in serial depth-2 replies

**Disposition: exact synthetic decision-work speed hypothesis failed.** The frozen treatment preserved output and cache accounting, but its preregistered aggregate timing gate was missed.

## Results

- Focused Rust movegen-context suite: 12 passed, 0 failed, 2 ignored. Max-score/count parity and expected build/reuse counters matched in the controlled benchmark.
- Rebuilt native extension and ran the focused Python integration test: 1 passed. No NWL23 data, official seeds, or external word assets were used.
- The three phase-fixture median treatment/control ratios were 1.0275 opening, 1.0107 midgame, and 1.0069 crowded; geometric mean 1.0150. The preregistered pass threshold was <=0.90. The 0.51-second batch was well inside its 60-second cap.

## Interpretation and action

EX-256's 8.70x isolated context-construction result did not transfer to complete synthetic reply work. Move generation itself dominates this measured schedule, and eager priming adds setup before reply results are known. The result falsifies the registered >=10% complete-work speedup prediction on these fixtures; it does not establish an engine-wide 1.5% slowdown because the timing sample is small and synthetic.

Do not repeat or parameter-tune this treatment on the same mechanism. The eager pre-prime loop was removed from the opt-in search path. The lazy per-board cache remains opt-in; the delta context helper stays available under tests as a reusable, non-production steppingstone. No defaults, champion state, benchmark criteria, or seed ledger changed. This experiment authorizes no realistic timing or strength claim.

## Reproduction

From `mitsake/scrabble_native`:

```powershell
cargo test --lib movegen_context -- --nocapture
cargo test --release --lib benchmark_incremental_context_reply_work -- --ignored --nocapture
```

From `mitsake` after building the extension:

```powershell
.venv/Scripts/python.exe -m maturin develop --release
.venv/Scripts/python.exe -m pytest tests/test_depth2_rollout.py -k movegen_context_cache -q
```

Raw values and conditions are in `EX-257_incremental_context_reply_results.json`; frozen inputs are listed in `EX-257_incremental_context_reply_source_freeze_v01.json`. The source change removing eager pre-priming occurred after the frozen experiment and result capture, as a disposition action; it was then checked with the focused Rust suite and rebuilt Python/native regression.
