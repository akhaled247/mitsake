---
title: Fused word-score prereg + focused score.rs tests
audience: agent
agent_load: default
date: 2026-12-06
---

# 2026-12-06 fused-word-score (prereg + impl; no reserve)

## Decision

Candidate **fused-word-score** is preregistered and implemented in `mitsake/scrabble_native/src/score.rs` only. Heap `Vec` span/face buffers retained (not a stack-score-spans retry). **No seed ledger write. No TASK edit. No zip. No match. No commit. No defaults.**

## Pre-edit

- `git diff --exit-code -- mitsake/scrabble_native/src/score.rs` **0**; blob `24c078ae407abb454293e36448d1e35f7a4907a4`; SHA-256 `adb08ff30c3a3ecfd0a42b3e58f544cd234b5e608fc6f9212c9d0bbc3a7abbf6` size 12794.
- All 21 `BENCH-scan-line-start-reach-baseline.manifest.json` native_source_inputs match raw working-tree hashes. Tree digest `dc69e1307e7a5c477d4b071856e0c7784568dc183ce3053774f1de18bad251a4`.
- RESEARCH_LOG: no prior fused occupant+score walk. Distinct from stack-score-spans.

## Implementation

- One `occupant_at` per square: placement hit ⇒ `is_new`; board via `cell_letter` ⇒ existing. Premiums only if `is_new`.
- `collect_scored_span` / fused `cross_span` letter+score; `evaluate_placement` shared by `placement_score_total` and `placement_scored_play`.
- Candidate SHA-256 `fa63f7c8b20558bdb1508f21fa51505f426f4f64ec0bca83f36a30e23513f62b` size 16644.

## Tests

`cargo test --lib score::` in `mitsake/scrabble_native` with `PYO3_PYTHON=mitsake/.venv/Scripts/python.exe` and `PYTHONHOME` = that interpreter `sys.base_prefix`: **7 passed**, 0 failed, 136 filtered.

## Seeds (proposed, not reserved)

Paired 40: `20298635`–`20298674`. Root descriptive 40: `20298675`–`20298714`. Reserve only after full cargo + full pytest.

## Next

Full `cargo test`, release maturin, full pytest, then reserve and freeze candidate zip. Do not reuse `20298311`–`20298634`.
