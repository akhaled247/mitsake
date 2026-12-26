# M1357 closeout — bag-empty compute safety

**Disposition: advance to a bounded budget-transfer feasibility screen; no strength inference.**

On 16 fresh outcome-blind bag-empty public roots outside exact dispatch, replacing 12×8 depth-two capfill (1,200 ms cap) with champion-like 6×4 depth one changed 6 actions and saved a median 1,076.64 ms (mean 1,077.78 ms). All decisions stayed under 2,050 ms. The preregistered threshold of at least four changed actions and 100 ms median savings passed.

The six changed fixed actions were each continued against the one physically determined opponent rack using pinned Macondo Zig v1.0.8 `go auto`, 2,000 ms per decision. All 12 terminal games replayed successfully. Cheap-minus-expensive W/D/L transitions were zero on every root; mean match-point delta was 0.000 (cluster 95% CI [0,0]). Mean spread delta was −3.3125 (95% CI [−14.375,+3.75]), an imprecise negative point estimate. The registered safety gate passed, but this small one-world-per-root sample does not establish general bag-empty equivalence or playing strength.

No engine source or default changed. The next screen tests whether a fixed portion of the measured savings can buy useful additional early/midgame depth-two work while respecting a 2,000 ms decision cap and an explicit game-total budget. Raw evidence: `M1357_action_screen.json`, `M1357_terminal.json`, `M1357_terminal_progress.jsonl`; preregistration and source freeze are adjacent.
