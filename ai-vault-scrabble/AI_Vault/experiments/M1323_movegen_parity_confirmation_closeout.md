# M1323 — independent complete move-set parity confirmation

**Result: bounded exact parity; no source change and no strength claim.**

The frozen confirmation used 19 eligible states from four Wolges self-play games at development capture seed `2026122208` (one of 20 target slots had no qualifying state). Mitsake native and Wolges each enumerated 8,221 actions. Canonical sets matched on every state: zero missing actions, zero extra actions, and zero score mismatches. Counts ranged from 176 to 1,033 actions per state. No state reached the 100,000-entry exporter cap.

Wolges' replay exporter emits horizontal placements only. For each state, the audit also generated its exact transposed board, exported that orientation, transposed coordinates back, and deduplicated the union by newly placed square, assigned letter, and blank identity. Exchange multisets were canonicalized separately. The comparison checked the move score emitted by Wolges against the native score and compared actions against Mitsake's native generator plus exchange enumerator.

Eight confirmation boards contained a played blank. No confirmation acting rack contained a blank, so the registered cohort alone does not exercise assignment of a newly played blank. A separate one-position synthetic blank-rack check (`AEIN?ST`, empty board) was run as supplementary evidence: 20,755 actions on each side, zero missing/extra actions and zero score mismatches; 19,770 native plays placed the rack blank with explicit assigned-letter identity. This supplemental fixture is not folded into the 19-state confirmation count.

An earlier exploratory screen, kept separate from the confirmation, covered 20 states from four other development games and also found exact identity and score parity across 14,437 actions. It included two acting racks with blanks. The fresh confirmation and supplementary fixture reproduced the result on a different capture seed.

## Provenance and limits

- Mitsake tree: `21d0db5b3085d5ba69d80044dbe95b62f87d5eac`.
- Wolges source: local MIT-licensed revision `d4c31ef`; local `movegentest.exe` SHA-256 `528FAE8545097929F10C05E437C8982D09CB44EA3829B8396FDD600B22550A5D`.
- Private local NWL23 word-list SHA-256 `FE303B9BEE29CFE56415913E8C16BDC7C457631297BB1B74D242B16461DD540B`; the lexicon, word-bearing traces, and move exports remain outside the repository.
- The confirmation is a bounded development diagnostic over four deterministic self-play games. It does not establish parity on every legal board/rack, validate other lexicons, or measure playing strength. No discrepancies were found to adjudicate and no engine source or official match seed changed.
