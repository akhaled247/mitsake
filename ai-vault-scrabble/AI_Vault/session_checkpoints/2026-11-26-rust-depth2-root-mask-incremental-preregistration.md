# Local preregistration: incremental masks for candidate roots (2026-11-26)

## Target
The serial depth-2 path currently calls `pack_cross_masks` independently for every candidate's post-root board before sampling. All candidate boards descend from the same parent. When the existing `incremental_cross_masks` option is enabled, compute parent masks once, clone them per candidate, then use the exact existing `update_cross_masks` updater with that candidate's root placements. Keep the default control path unchanged.

## Correctness gate
Add asset-free native tests comparing every candidate's child mask vector from full recomputation and from parent-mask updates, including blank, crossing, no-placement, and multiple candidate cases as feasible. Verify the normal two-ply trial value remains equal under rebuild, incremental, and combined-context modes. All fixed 15x15 board mask entries must match exactly. Any mismatch rejects the implementation.

## Frozen decision profile
Use existing 45 public M794 predecision positions only, retaining public board/scores/bag/player/rack sizes and synthetic inventory-valid racks. No hidden rack, move outcome, source-game seed, M821 position/outcome, or new seed. Rust, decision seed 0, `equity_score_union`, 12 candidates, 8 trials, depth 2, `score` inner eval, 60,000ms cap, diagnostic timing, nine paired repetitions, alternate order.

## Analysis
Primary: median summed trajectory wall and treatment/control ratio with exact selected-action and completed-work parity. Also report completed full depth-2 trials, fallbacks, cross-mask update counts, and per-position wins. Compare descriptively to prior mask profile `2026-11-26-rust-incremental-cross-masks-all45-9rep.json`; prior and new treatment implementations are different binaries, so that comparison is not a fresh randomized causal estimate. Keep the optimization behind the existing opt-in flag; no default/champion or strength inference.

## Asset boundary
Use configured local NWL23 only in place under current authorization. No cloud transfer.

## Artifact
`2026-11-26-rust-depth2-root-mask-incremental-all45-9rep.json`
