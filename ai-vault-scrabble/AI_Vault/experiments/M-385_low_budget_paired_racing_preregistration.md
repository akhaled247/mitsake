# M-385 — low-budget paired racing diagnostic

## Question and hypothesis

M-377 found lower holdout regret for paired sequential halving than independent uniform allocation at 384 discovery evaluations per root. M-384 confirmed that paired96 and uniform96 have similar elapsed cost, while paired144 costs about 1.46 times as much. M-385 tests whether the candidate-selection benefit survives when the racing schedule is cut to the same 96-evaluation budget as uniform allocation.

**H1:** At 96 discovery evaluations/root, paired sequential halving yields lower independent holdout simple regret than independent uniform allocation. Paired uniform and independent sequential arms are included to distinguish common-world coupling from elimination.

This is an exploratory move-identification diagnostic on reused M-377 development positions. It does not establish generalization to new positions, competitive strength, or production value.

## Cohort, provenance, and reuse

Use the 40 earliest eligible public roots selected by the frozen M-377 filter from `M-377_paired_sequential_observation_20266679.jsonl`: one search-seat position per game, bag count 1–20, both racks totaling 14 tiles. Require the existing M-310 audit (`M-310_live_data_audit_20266679_M377.json`) to pass with 515/515 unseen checks and zero privacy violations. Reconstruct roots from the board, Mitsake's own rack, public scores, bag count, and public unseen counts. Never read an opponent rack or future draw order.

These positions were previously used by M-377 and M-384, so this is **development reuse**, not independent confirmation. Ignore M-377's chosen candidates, candidate estimates, holdout regrets, and M-377/M-380 game outcomes. Use new, separately labeled discovery and holdout RNG streams. No game seeds are reserved or consumed.

## Four equal-budget algorithms

Every method evaluates 12 identical legal roots using exactly 96 native candidate-world calls:

1. **Independent uniform:** 8 independently drawn worlds per candidate.
2. **Paired uniform:** 8 shared public-conditional worlds across all candidates.
3. **Independent sequential halving:** stages with active counts `(12, 6, 3, 2)` and rounds `(2, 4, 8, 12)`; independently draw worlds per candidate, then retain `ceil(active/2)` by sample mean, ties by original candidate index.
4. **Paired sequential halving:** the same 96-call stage schedule, with each active set evaluated on a common world per round.

The racing schedule spends 24 evaluations at each stage (`12×2`, `6×4`, `3×8`, `2×12`). All methods use the same 12-candidate `equity_score_union` pool, NWL23, uniform public unseen-rack sampling, the fixed M-377 depth-2 evaluator, and new deterministic streams derived from M-385 labels.

For each root, evaluate the 12 candidates on 256 fresh common holdout worlds, independent of every discovery stream. The holdout oracle is the highest mean among these 12 candidates; report each method's selected candidate and holdout simple regret. This finite-sample oracle is noisy and not game-theoretic.

## Endpoints, caps, and decision rule

Primary contrast: paired sequential minus independent uniform holdout regret, averaged over complete roots. Use 10,000 bootstrap resamples of roots, seed `3850001`. Reuse M-377's already registered diagnostic signal rule without weakening it: mean contrast at most -2 points and bootstrap 95% upper endpoint below zero. Paired-vs-independent uniform and sequential-vs-uniform comparisons are descriptive secondary results.

Cap each root at 240 seconds and total analysis at three hours. A timeout invalidates that root across all arms; no retries or root replacement. Require at least 30 complete roots; otherwise classify as underpowered/design-incomplete. Verify 12-root Rust/Python order parity, legality, finite values, exactly 96 discovery evaluations per method, independent holdout streams, and no root/seed overlap between discovery and holdout. Preserve all failures.

Even a positive result only supports this low-budget selection mechanism on reused development roots. Any competitive strength claim requires a separate preregistration and fresh allowed game seeds beginning at `20266819`. No candidate promotion or default change.

## Execution integrity

Freeze the M-377 source trace and audit, selector/diagnostic/analyzer scripts, M-383 instrumentation and release extension, NWL23 lexicon, and this protocol before the first root evaluation. Persist raw root-level results and stream hashes. No game outcomes or Macondo hidden information are inputs to the analysis.
