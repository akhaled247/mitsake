# M1366 protocol amendment 02 — tile invariant correction

**Recorded before any valid comparative search result.** Further fixture inspection corrected amendment 01's initial explanation: the open-board fixture removed the 96 occupied cells from the old board but retained only eight rack tiles, so `apply_play` rejected all children because the exact total was eight instead of 100. The initial run did not execute candidate search and supplies no comparative result.

Keep the same 16 states, lexicon, five pairs, parity and node gates. Build the smoke board with 92 occupied cells plus the eight rack tiles, and preserve exactly two blanks, satisfying the engine's current tile invariant. Place the high-density filler far from the center so legal development remains in the open center region. If the candidate still fails to enter recursive search, stop and diagnose without reading node ratios.
