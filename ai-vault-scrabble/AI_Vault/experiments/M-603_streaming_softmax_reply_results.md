# M603 results: streaming full-support softmax replies

**Disposition:** sampling correctness and full-support gates passed; preregistered runtime gate failed under the benchmark's frozen median-of-position-ratios calculation. Retain the implementation as an opt-in diagnostic candidate. No strength claim, policy confirmation, or default change.

## Frozen design and integrity

M603 replaced the full-support `topk(..., usize::MAX)` collector with an online weighted-reservoir draw over static-equity T4. It keeps one selected reply while scanning each unique legal action. Twelve board/rack fixtures were derived from fixed turns in the frozen M602 control panel and seeded rack draws. Fixture SHA-256: `1b0eaa03ab177f2d6378c721ba298b6afe537ee2b31c63aae521a18cccc172b3`; source panel SHA-256 is recorded in the fixture JSON. Both methods returned the same complete legal-action counts, from 127 to 4,211 per position. Each performed one static-equity evaluation per unique legal move; measured retained reply storage was N for the collector and one for streaming.

The sampler's 100,000-draw test on a deterministic small lexicon compared observed selection frequencies with the independently calculated full-support T4 probabilities. Total variation was at most the preregistered 0.02 threshold. Tests also verified seeded determinism, legal action membership, full support, and no-play behavior. A native depth-2 integration test confirmed the opt-in mode reaches Rust search and returns a legal root move.

## Runtime screen

Each of the 12 positions had five warm-ups and 30 alternating repetitions per method. All 12 position medians favored streaming. The registered per-position median ratio was **0.7765**, a **22.35%** reduction, with a median of per-position ratios used by the frozen harness. The criterion required at least 25%; it therefore **failed**. The pooled median over all individual samples was 16.7369ms for the collector and 12.5439ms for streaming (25.05% lower), and is reported as a secondary descriptive statistic only. It does not replace the preregistered gate.

The test shows that streaming removes the growing sorted reply vector and cuts retained reply storage sharply. Runtime gains were largest on many-move positions, but modest on some small positions; the initial hypothesis that the registered overall reduction would reach 25% was not confirmed. No strength panel is justified by M603.

## Verification

- `cargo test --release softmax_stream_tests -- --nocapture`: 2 targeted tests passed.
- `cargo test --release streaming_softmax_matches_full_support_probabilities -- --nocapture`: passed, 100,000 draws, 5.09 seconds.
- Native depth-2 integration test: passed.
- Full Python suite reached 100%; one repository-route assertion failed because the active task id was written as `M603` instead of `M-603`. Correcting the route made that exact test pass on rerun. No sampler assertion failed.
- Full Rust suite: `cargo test --release` passed, 84 tests. The first run lacked `PYTHONHOME` and the embedded interpreter could not import `encodings`; rerunning with `PYTHONHOME` set to the venv interpreter's `sys.base_prefix` resolved the environment issue.

## Reproduction

From `mitsake/`, with the release extension built:

```powershell
& .\.venv\Scripts\python.exe scripts/m603_make_fixtures.py
& .\.venv\Scripts\python.exe scripts/m603_streaming_reply_microbench.py
```

The fixture generator recreates the archived 12 fixture JSON from the preserved M602 source panel. For the Rust correctness checks, run from `mitsake/scrabble_native/`:

```powershell
cargo test --release softmax_stream_tests -- --nocapture
cargo test --release streaming_softmax_matches_full_support_probabilities -- --nocapture
```

Raw per-repetition timings are in `M-603_microbench_results.json`; fixture provenance is in `M-603_reply_fixtures.json`; the preregistration is preserved separately. Do not reinterpret the pooled statistic as passing the frozen gate. Next isolate response-model calibration from hidden-rack state assumptions before spending another competitive panel.
