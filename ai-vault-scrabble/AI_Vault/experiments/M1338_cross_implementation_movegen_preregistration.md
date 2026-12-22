# M1338 — cross-implementation complete move-generation parity

## Question and source cohort

Does production Rust root move generation disagree with the separate Python move generator on current competitive public states? This is a bounded correctness diagnostic, not a playing-strength comparison. Use only M1331 control turn records that passed the outcome-excluding integrity audit. Read `public_view_before` only; do not read panel outcomes, hidden racks, or actual future bag contents.

Select one deterministic SHA-256-minimum `completed_decision` row with `agent_id=search` per each seed cluster 20303010–20303049. Exclude every M1332 selected `(seed, game_index, turn_index)` and every M1336 selected position. The frozen selection must contain 40 roots from 40 distinct clusters.

## Comparison

On each reconstructed public board and actor rack, enumerate the full Python and native Rust legal play lists. Canonical identity is the sorted tuple of newly placed `(row, col, assigned letter, physical blank flag)` plus exact score. Compare complete identity sets, duplicate counts, and board/rack invariants. Record phase by bag count, board tile count, list sizes and per-side differences. Neither path may truncate candidates.

If a discrepancy occurs, preserve both move records and independently verify each side with an authoritative rule transition or a separately implemented tiny-lexicon oracle before attributing a bug. No engine source change or strength claim follows from this comparison alone.

## Gate

Require source audit integrity and hash match, all 40 frozen roots reconstruct, and both implementations finish full enumeration on every root. A zero-difference result closes the bounded parity hypothesis. A reproduced material discrepancy authorizes only a narrowly scoped fix after independent adjudication and regression coverage; any playing-strength claim requires fresh serious-opponent games.
