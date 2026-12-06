---
title: Fused word-score FFI index guard + score-only crosses
audience: agent
agent_load: default
date: 2026-12-06
---

# 2026-12-06 fused-word-score director follow-up (`score.rs` only)

## Decision

Same unbenchmarked fused-word-score candidate. Reject placed `letter_idx >= 26` before `face_value` / `b'A' + idx` (ordinary and blank). Score-only `evaluate_placement::<false>` does not push a crossed-word collection. Cross face bytes: one `Vec` with exact known capacity. **No seed, prereg, zip, match, commit, defaults.**

## Tests

`cargo test --lib score::` in `mitsake/scrabble_native`: **8 passed**, 0 failed, 136 filtered. Includes `invalid_placed_letter_index_rejects_both_entry_points`.

## Next

Full cargo + full pytest, then reserve **20298635**. Do not reuse `20298311`–`20298634`.
