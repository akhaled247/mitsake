# EX-232 preregistration: incremental cross-mask maintenance

## Hypothesis

Rust depth-2 sampled trials currently rebuild all 450 cross-mask entries after simulated placements. Each placement changes only cross checks for empty squares in the same row or column as a newly placed tile. Updating those affected entries should reduce per-trial work under the fixed 1,200 ms cap, allowing more complete trials without changing move values or policy.

## Single primary intervention

Add opt-in `search_incremental_cross_masks=true` for the Rust depth-2 trial kernel. After a simulated placement, update the prior cross-mask vector in place: clear entries for occupied squares and recompute only entries in affected rows and columns. Passes leave masks unchanged. Keep full `pack_cross_masks` recomputation for the control court and as the parity oracle in tests.

Do not change candidate generation, reply selection, rollout depth, world sampling, objective, allocator, time cap, exact endgame threshold, or score-sacrifice guard. Record mask entries recomputed, completed depth-2 trials, depth-1 fallbacks, cap hits, and elapsed search time. Before the panel, require exact equality with full recomputation across multiple legal boards and placements, including multi-tile placements, blanks, and crossing words.

## Seeds and gates

- Registered before preregistration and implementation: screen `20264181`–`20264185`; eligible confirm `20264181`–`20264200`; hasty-cgp guardrail `20264201`–`20264205`.
- Run the full pre-change and post-change pytest gates, focused parity tests, Rust tests, and release build before any strength panel. Never run a full pytest concurrently with a Macondo panel.
- Crushed screen: mean spread `<= -40` or score rate `<= .15`; no confirm if crushed. Otherwise run the full 20-game confirm on the registered start seed.
- Clear requires mean spread `>= +8` and 95% CI lower `>0`; significant loss requires mean `<= -8` and CI upper `<0`; otherwise ambiguous and no promotion.
- Run same-seed timelines for each completed panel. Record exact CLI, JSON revision and dirty-tree status, spread and 95% CI, score rate, cap-hit, trial and mask-update diagnostics, and loss patterns. A panel timeout consumes its seed block.

## Provenance

Transfer from Gordon, [*A Faster Scrabble Move Generation Algorithm*](https://doi.org/10.1002/spe.4380240205), and Appel and Jacobson, [*The World's Fastest Scrabble Program*](https://doi.org/10.1145/42411.42420). Both describe cross-check sets as a move-generation pruning mechanism. The incremental updater is an original optimization; no source code or data tables are copied.
