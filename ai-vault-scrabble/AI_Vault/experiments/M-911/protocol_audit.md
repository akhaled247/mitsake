# M911 post-analysis protocol audit

Audit date: 2026-12-01 UTC. This addendum preserves the preregistration and the original one-shot `analysis.json` / `results.md`; it records a source-level mismatch discovered after the 12-cluster analysis.

## Finding

M911 was registered as a 24-root, 96-trial-per-decision comparison. Its frozen `equity_score_union` candidate pool does not cap the merged root list at 24. In `mitsake/scrabble_engine/agents.py`, `_rank_search_candidates` takes up to `candidates` moves from the equity ranking and up to `candidates` from the score ranking, then merges the two lists. The native implementation mirrors that merge in `mitsake/scrabble_native/src/search.rs`. The native search intentionally does not truncate this union for either `depth2_allocator == "uniform"` or `"wide_paired_sequential_halving"`; the latter computes its schedule from `ranked.len()`. Thus `candidates=24` means up to 24 from each ranking and up to 48 distinct roots, not 24 total roots.

The archived decision traces confirm the mismatch: observed support varied from 14 to 48 roots in the uniform arm and 7 to 48 in the treatment arm. The original report aggregates 269 uniform and 282 treatment root-diagnostic decisions. Completed depth-2 trials were 37,393 control and 38,375 treatment, a 1.026 ratio. Therefore the preregistered `[1,1,3,6,12]` schedule applies only when the runtime union has exactly 24 roots; it did not describe most M911 decisions. The registered 96-trial budget and "24-root support" labels are inaccurate.

## Disposition

All 12 clusters did pass the runner's rack/bag pairing and game-integrity checks, and the source/configuration freeze was maintained. However, this does not cure the hypothesis/configuration mismatch. Treat M911's spread and timing estimates as exploratory evidence about the allocator over the wider `equity_score_union` support. Do not treat the registered 24-root gates as confirmatory, do not promote the allocator, and do not reuse these seeds. The original results remain available unchanged for provenance; this audit supersedes their protocol-conformance interpretation.

The original descriptive estimate was treatment minus control -44.1 spread points/game (two-sided 95% t interval [-90.1, +1.9]); the treatment/control geometric thinking-time ratio was 0.983 (one-sided 95% upper 1.048). These numbers characterize the realized wider-support screen only.

## Corrected court for a fresh screen

Keep `equity_score_union` but set the per-ranking width to 12. The merged root set is then capped at 24, with the same root candidates supplied to each allocator on a given position. At 24 roots and four trials/root, the balanced wide-halving schedule `[1,1,3,6,12]` spends 96 candidate-world trials; for smaller runtime unions both arms use the same actual `N * 4` work. Revalidate the native and Python courts, freeze the corrected configuration, reserve entirely fresh seeds, and preregister before launching any game.

## Evidence

- Frozen protocol: `M-911_wide_halving_preregistration.md` (unchanged).
- Frozen source digest: `615305d3d397e8fd164fa837025e8c071810b5bab7d1c5fe5f741202c6b1c531`.
- Original one-shot report digest: `616bb1e498f970a71a874697946e2a0e30289f034461f5c31e3919349ab5b3ae`.
- The per-decision support summaries and analysis digest are recorded in `protocol_audit.json`.
