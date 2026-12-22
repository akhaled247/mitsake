# M1292 phase-specific policy substitution

**Disposition: CLOSED / SCREEN GATE FAILED / NO ENGINE CHANGE.** The matched 8-cluster panel completed 16 seat-swapped games per arm against pinned Macondo Zig v1.0.8 `go auto`, using NWL23/WESPA, four workers, and 2,000 ms decision clocks. The hybrid substituted Macondo only for challenger turns with public bag count 14-35.

The independent outcome-blind audit replayed all 32 games: every move was legal, every game terminal, all initial deals matched across arms, phase routing was exact, and game-total clocks reconciled. It counted 45 teacher decisions. The activation gate failed: only 10/16 hybrid games had at least three teacher calls (threshold 12/16).

After the audit passed, outcomes were opened. Both arms went **4-0-12 W-D-L** with mean match points 0.25. Hybrid-minus-control paired-cluster match-point delta was **0.000**, 95% cluster-bootstrap CI **[-0.3125,+0.3125]**; only 3/8 clusters favored hybrid. Mean spread moved +24.0 points, but its 95% interval **[-15.94,+66.94]** crossed zero. Mean challenger game-total thinking time increased from **1.381 s** to **5.457 s**; mean Macondo opponent game-total time was 18.994 s vs 18.393 s.

The registered advancement gate required at least +0.10 match points, at least five positive clusters, and sufficient phase activation; all three failed. The spread signal is too uncertain to override the primary W/D result. No strength gain, teacher transfer, or champion change is established. Do not widen the phase band on these outcomes; that would be a new prospective experiment.

Limits: eight clusters yield low precision. The teacher is the same Macondo configuration as the fixed opponent. The test evaluates a hybrid against Macondo, not stand-alone Mitsake strength. Local Macondo data/model assets are covered by M1244 feasibility evidence, while the M1292 freeze hashes the executable, NWL23, relevant Mitsake sources, and scripts; the `go auto` policy does not consume the separately configured `macondo-tf` model.

Evidence: `M1292_phase_policy_substitution_preregistration.md`, freeze, smoke/audit, result, independent audit, and summary.
