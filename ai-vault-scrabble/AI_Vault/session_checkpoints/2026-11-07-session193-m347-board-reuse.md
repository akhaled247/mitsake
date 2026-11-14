# Session 193 — board-only reuse audit

## Authority and continuity

The active objective remains stronger general play against the Macondo ladder. Rung 13 is still blocked; EX-182 promotion court, champion, and production defaults are unchanged. EX-282's competitive seeds `20266254-20266258` are retired; next fresh seed is `20266259`. M-347/M-348 use only frozen local traces and consume no competitive seeds. No commit or push. Preserve existing user work.

## M-347 result

Preregistered `M-347_board_only_response_reuse_preregistration.md` before extending the diagnostic probe. On the 20 frozen M-335 states (12 candidates, 8 trials, depth 2, 60s cap), board-only duplicates were counted separately from exact board/rack/mask duplicates. One warmup and two alternating paired calls per state.

- 20/20 states completed; action and trial-work parity passed; no caps/errors.
- Paired median probe overhead +0.083%; quality gate passed.
- Exact full-state duplicate rate remained zero. Board-only duplicates were 1.473% median calls, max 5.682%; only 1/20 states reached 5%, none reached 10%. Median was 152 calls and 2.5 board repeats per state.
- M341 existing cross-mask measurements on the same states: 19.743ms median per full decision; per-state cross-mask/post-reply fraction median 2.740%, only 4/20 >=5%, 1/20 >=10%.

Disposition: reject an exact board-to-cross-mask cache for this workload; no code cache or strength panel. The opt-in Rust counter remains as diagnostic infrastructure. Full memo and reproduction: `experiments/M-347_board_only_response_reuse_results.md`; raw JSON: `M-347_board_only_response_reuse.json`.

## Current code and checks

Modified opt-in board-only counter in `mitsake/scrabble_native/src/search.rs`, returned nested diagnostics through `src/lib.rs` / `scrabble_engine/native_bridge.py`, and runner `scripts/m347_board_reuse_audit.py`. The binding's flat tuple reached PyO3's arity limit during the first compile; corrected it by nesting the duplicate counters. `cargo check --release` then passed with existing dead-code warnings, Python compilation passed, and the release wheel built/installed. M347 harness completed and exercised the binding with parity.

## Next hypothesis: M-348

M341 shows own best-response generation dominates post-reply time (93.93% median). M346's correct shadow-bound approach cut traversal nodes but lost wall time. M331 already showed the wide GADDAG was 34.4% faster on its all-move softmax likelihood workload; M334's full root list only gained 4.88%. M348 tests whether direct wide-GADDAG full traversal plus exact best-play reduction beats the trie-specific selective best generator in the repeated response workload. Use the existing deterministic tie comparator so exact action parity is checked, not only score parity.

Preregister the method before code: 20 development M335 and 20 held-out M334 boards; draw a small frozen deterministic set of seven-tile racks from each state's unseen multiset; benchmark paired native trie best vs direct wide-GADDAG best; include build/memory costs; require exact action/count parity, >=10% median latency reduction on each set, and no p90 regression before considering any integration or strength work. Keep diagnostic-only and preserve trie default.
