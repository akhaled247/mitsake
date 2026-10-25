# M-160 — Go/no-go: clock-smart effort lever

**Decision:** **GO** (2026-10-24)

## Label

**GO** — implement **`search_depth2_trial_rebalance_top_k`** in **M-161**: integer trial counts per root candidate proportional to inverse equity gap among top **`k`** (default **4**), holding total depth-2 trial evaluations fixed at `trials × candidates`.

## Lever

| Piece | Behavior |
| --- | --- |
| **When** | `trial_rebalance_top_k > 0` and `ranked.len() >= 2` |
| **Allocation** | Compute equity for top `min(k, ranked.len())`; weight `w_i = 1 / (gap_to_leader + 1)`; normalize to per-candidate trial integers summing to `trials × n` |
| **Tail** | Candidates below top-k keep **minimum 1** trial each when budget allows |
| **Rust + Python** | Same allocation in `_evaluate_depth2` loop and `search_choose_depth2` |

## Rationale (M-156)

Loss seeds **20263572** (midgame drop ply 12) and **20263577** (ply 5) benefit from extra trials when top candidates are close in equity — without raising ms cap.

## NO-GO alternatives (this slice)

- ms-cap widen; progressive wall-clock deepening across moves (needs clock state)
- Skipping tail candidates entirely (biases means toward −∞)

## Touch points

- `scrabble_native/src/search.rs` — trial loop
- `scrabble_engine/agents.py` — `_evaluate_depth2`
- `native_bridge.py`, `lib.rs` PyO3
