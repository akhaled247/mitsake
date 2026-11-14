# M589 implementation correction discovered by M590

**Date:** 2026-11-13  
**Disposition:** Corrected; focused native/Python correctness gate now passes.

M589?s initial focused test did not force `SCRABBLE_ENGINE=rust`: the test suite?s autouse fixture selected Python mode. Consequently, the original ?both paths? claim was a false positive. M590 then failed at treatment startup because Rust rejected the new `equity4_score8` pool identifier. No M590 treatment games ran.

Added the native Rust ranker branch in `mitsake/scrabble_native/src/search.rs` and rebuilt the release extension. The corrected test explicitly selects Rust mode, compares native ranked candidate IDs against the independently reconstructed expected order, applies the Rust chooser action to a copied game, disables native selection to exercise Python fallback, and checks its legal action and root list. Native parity fixtures cover opening and midgame positions.

**Verification:** `2 passed` using the exact command in `M-589_correction_freeze.json`. This validates implementation behavior only; it does not establish strength. The feature remains opt-in. The correction freeze records relevant source/test/extension hashes.

