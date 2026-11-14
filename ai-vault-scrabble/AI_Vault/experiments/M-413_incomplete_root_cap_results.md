# M-413 incomplete — root deadline exceeded

## Disposition

M413 did not produce a valid primary result. The preregistered analysis required 30 complete roots, exact budgets, and every root under 180 seconds. It stopped during root index 6's holdout evaluation after the 180-second deadline expired. Do not compute a primary contrast from the six completed roots, do not retry or replace this root, and do not claim a policy effect.

The 10-game observation panel on seeds `20267135-20267144` completed and M310 passed all ten games, with 116 unseen-multiset checks and zero exclusions/privacy violations. The entire seed block is retired.

## Verified partial work

- Six roots (indices 0–5) were flushed to the progress journal. Each completed all five methods at exactly 96 candidate-world evaluations and scored choices on 128 holdout worlds. Maximum completed-root runtime was 103.50 seconds.
- Root index 6 completed the five discovery arms (480 candidate evaluations), then timed out during its holdout candidate-vector loop. The partially constructed holdout vector was not flushed; its completed world/candidate count is unknown and must not be inferred.
- The evaluator exception text refers to a 240-second cap inherited from its M-377 helper, but M413 passed an absolute deadline of 180 seconds; the registered 180-second cap is what expired. The message mismatch is preserved as runner diagnostic context.
- No final result JSON or primary statistic exists. The frozen root set, source files, and exact input hashes are preserved.

## Interpretation

The M413 comparison is incomplete and has no evidence for or against independent-start KG. This is a feasibility failure under the chosen 180-second per-root limit, not a falsification of the algorithm. M412's adverse primary result and its retrospective covariance diagnosis remain separate findings.

The next run needs a fresh seed block and a root cap supported by historical M386's 240-second cap, preregistered before collection. Keep the same 96-evaluation arms and the same 128 holdout worlds; do not reuse M413 positions. Preserve the exact Macondo configuration, M310 audit, game-cluster inference, and EX-182 promotion gates.

## Artifacts

- Preregistration: `M-413_independent_stream_knowledge_gradient_preregistration.md`
- Pre-collection source freeze: `M-413_implementation_freeze.json`
- Post-audit root freeze: `M-413_analysis_freeze.json`
- Observation panel, trace, and audit: `bench-external/M-413_observation_20267135_10games.json`, `traces/M-413_observation_20267135.jsonl`, `M-310_live_data_audit_20267135_M413.json`
- Partial progress and explicit timeout record: `M-413_independent_stream_knowledge_gradient_results.json.progress.jsonl`
- Runner: `mitsake/scripts/m413_independent_stream_knowledge_gradient.py`

The six completed roots remain exploratory partial data. Any new cohort must use new seed IDs and a new preregistration/output path.
