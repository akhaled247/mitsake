# M-176 — Go/no-go: PV / progressive deepening

**Decision:** **GO** (2026-10-24)

## Label

**GO** — implement **`search_depth2_pv_candidate_first`** in **M-177**: when **> 0**, reorder root candidates so the placement matching the **previous ply’s chosen move** (same `placement_key`) is evaluated first in the depth-2 trial loops (rust + Python). Total trial budget unchanged; improves cap-path behavior when consecutive plies revisit similar board lines.

## Touch points

- `scrabble_engine/agents.py` — store `_last_chosen_placement_key`; reorder `ranked` before trials
- `scrabble_native/src/search.rs` — optional `pv_placement_key` tuple compare on `ranked`
- `native_bridge.py`, `lib.rs` PyO3

## NO-GO alternatives (this slice)

- Wall-clock progressive deepening across plies (needs clock state)
- Extra trials on close equity gaps (EX-199 falsified trial rebalance on spread)

## EX-201

Frozen EX-200 engineering + **`search_depth2_pv_candidate_first=1`** (single knob).
