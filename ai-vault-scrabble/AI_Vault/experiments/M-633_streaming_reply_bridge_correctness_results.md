# M633 results: streamed reply bridge repair and phase sampler

**Date:** 2026-11-14. **Primary family:** runtime/correctness infrastructure; not a substantive-family count. **Disposition:** correctness gates pass; registered runtime feasibility gate fails. No competitive panel, seed block, strength claim, default, or champion change.

## Implementation

`equity_softmax_stream` now sends its stream marker only in the native mode argument and forwards the configured positive numeric `depth2_reply_tau` unchanged. A separate opt-in `equity_softmax_phase_stream` sends an internal phase sentinel. Rust projects the public reply bag as `pre_root_bag - min(root_tiles_placed, pre_root_bag)` and selects T6 at projected bag counts >=10, otherwise T4. The Python depth-2 fallback follows the same fixed and phase-conditioned temperature semantics. The mode is available through the Macondo panel and match-evaluation CLIs; it remains opt-in.

## Correctness gates

- Python exact native-argument checks passed for fixed stream, phase stream, and full-support modes. Fixed stream with configured T2.75 maps to `(sys.maxsize, 2.75)`; phase mode maps to `(sys.maxsize, -1.0)`; full-support mode retains its independent full-support marker and T4.
- Rust public-bag projection tests passed at 20-3=17 (T6), 13-3=10 (T6), 12-3=9 (T4), exhausted bag (T4), and numeric-temperature pass-through.
- The frozen distribution rerun passed for fixed T4, fixed T6, phase-selected high-bag T6, and phase-selected low-bag T4: 100,000 seeded samples per condition, empirical total variation <=0.02, legal full-support count and action membership, and deterministic fixed-seed replay.
- Release-extension integration smoke completed 28 full depth-2 trials in each fixed-stream and phase-stream mode; both returned legal root moves.
- Focused Python tests passed (2/2); Rust boundary test passed (1/1); Python compilation passed. The four-condition Rust distribution test passed (1/1, 227.05s on the frozen rerun).

The initially run sampler check preceded its formal freeze and is classified as development-only. Its protocol deviation and the prospective frozen rerun were recorded in `M-633_protocol_deviation_amendment.md`. Only the post-freeze rerun is used above.

## Runtime gate

The registered M603 protocol uses the same 12 fixtures, five warmups per method, 30 alternating paired repetitions, per-fixture medians, and the original gate: median stream/full ratio <=0.75 and at least 8/12 fixtures faster. The exact T4 harness was copied byte-for-byte from the frozen M603 harness with only the output filename changed. Integrity audit confirms that transformation and all fixture legal-move counts.

| Measure | M603 historical | M633 frozen T4 | Gate |
|---|---:|---:|---:|
| Median stream/full ratio | 0.77652 | 0.76633 | <=0.75 |
| Median runtime reduction | 22.35% | 23.37% | >=25% implied by ratio |
| Fixtures faster | 12/12 | 12/12 | >=8/12 |
| Runtime gate | Fail | **Fail** | Both conditions required |

The augmented descriptive run measured a median T6/full ratio of 0.76987, with all 12 fixtures faster. Because T6 samples were interleaved after paired T4/full-support calls, this is descriptive only. It is not used to determine the registered gate. The exact T4-only replay is decisive and remains below the 25% reduction requirement.

## Interpretation and next action

The source bridge is now temperature-correct, and the categorical sampler matches its specified full-support distribution in the deterministic fixtures. The sampler reduced median runtime by 23.37% on the M603 cohort, but missed the frozen 25% threshold. This is a performance-feasibility failure, not a probability-correctness failure. Under the preregistration, no M634 competitive strength panel may run using this stream treatment. Do not weaken the runtime threshold or reuse M602/M603/M632 outcomes.

The result suggests the streaming sampler is reliably faster on this cohort but its gain is too small for the registered transfer study. Route new substantive work through a fresh three-family slate; preserve the confirmed M632 phase-choice model as an action-prediction finding only. The phase-stream option remains experimental and must not become a production default.

## Frozen artifacts and reproduction

- Implementation freeze: `M-633_implementation_freeze.json` (9 inputs; SHA-256 `bfb85ffd70c1abd87fdac3552d4d41276b26c52729b4cbfa46ed3018e5c77285`).
- Runtime freeze: `M-633_runtime_freeze.json` (6 inputs; SHA-256 `ea33c8ed46a4713b05310f0fc5cf80a7d0ad900246835c413e739599f6eee55b`); includes the installed release extension.
- Runtime output: `M-633_runtime_t4_results.json`; descriptive augmented output: `M-633_runtime_results.json`.
- Integrity audit: `M-633_runtime_integrity_audit.json` (11/11 checks passed).

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_rust_union_candidate_parity.py -k "native_stream_reply_policy_arguments or phase_stream_reply_mode_is_native_eligible" -q
cargo test --manifest-path scrabble_native/Cargo.toml phase_temperature_uses_projected_public_bag_boundary --lib
cargo test --manifest-path scrabble_native/Cargo.toml streaming_softmax_matches_full_support_probabilities --lib
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe scripts/m633_runtime_freeze.py
.\.venv\Scripts\python.exe scripts/m633_streaming_reply_microbench_t4.py
.\.venv\Scripts\python.exe scripts/m633_audit.py
```

No files under the historical M603 fixture, script, or result paths were overwritten.
