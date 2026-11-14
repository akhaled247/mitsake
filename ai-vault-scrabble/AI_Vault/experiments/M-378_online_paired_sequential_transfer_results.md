# M-378 screen result — no-go, comparison confounded

## Frozen question and disposition

M-378 compared independent uniform allocation with paired sequential halving, nominally at 12 candidates × 8 trials per decision. The five seed pairs `20266719-20266723` completed in both arms, and both M-310 audits passed. The screen does **not** authorize the conditional confirm. The paired-spread gate alone was +5.0 points (treatment minus control), which is only descriptive at n=5. The registered completed-evaluation parity gate failed by a wide margin.

## Data integrity and outcomes

- Control: 5/5 valid games, mean spread +32.4, 58 unseen-multiset checks passed, zero privacy violations, zero cap hits, 1,408.805s total panel wall time.
- Treatment: 5/5 valid games, mean spread +37.4, 57 unseen-multiset checks passed, zero privacy violations, zero cap hits, 496.476s total panel wall time.
- Paired deltas by seed: `20266719 −82`, `20266720 +77`, `20266721 +91`, `20266722 +5`, `20266723 −66`; mean +5.0.
- The frozen analyzer could not consume the panel JSON: it expects `search_candidates`/`search_trials`, but the runner writes `candidates`/`trials`. This is an analyzer schema defect, preserved without editing the frozen analyzer.
- Applying the preregistered counters directly to each panel's `games_detail`: control 7,784 completed depth-2 trials; treatment 5,376; relative difference 30.94% using the larger total as denominator. Both cap-hit fractions were 0.0. This fails the registered 5% compute-parity requirement and prohibits confirmation.

## Falsification and diagnosis

The screen is an **evaluation failure**, not evidence for or against the playing-strength hypothesis. Source inspection identified a concrete treatment-control mismatch: `rank_search_candidates(..., "equity_score_union")` can return up to 24 distinct moves from the union of the top 12 equity and top 12 score moves. The paired sequential allocator truncates this list to 12 because it is non-`uniform`; the uniform control leaves the union untruncated. Thus the arms did not share a candidate set. Control could spend 8 trials on more than 12 roots while treatment used a 12-root schedule. The command-level `candidates=12` field concealed this difference.

The implementation also froze a paired-analysis script against the wrong top-level panel field names, so its primary gate could not run. Both defects were present before data collection and are retained as negative engineering evidence. Do not patch and reanalyze this cohort as if it were the preregistered comparison. Do not use the +5.0 mean as a strength signal.

## Required follow-up

Register a fresh experiment before code changes or new panel collection. Freeze the same 12-move root list in both arms, use a dedicated experimental uniform allocator that preserves independent worlds while truncating the same equity-score union to 12, instrument per-decision candidate visits and completed world evaluations, and test that both arms consume exactly 96 candidate-world evaluations in deterministic fixtures. Correct and smoke-test the analyzer against real panel schema using synthetic artifacts before collection. Use fresh seeds beginning at `20266744`; the conditional M-378 confirm block `20266724-20266743` is retired unused.

## Artifacts

- Frozen preregistration: `M-378_online_paired_sequential_transfer_preregistration.md` and `.json`.
- Panels: `bench-external/M-378_screen_control_20266719_5games.json`, `bench-external/M-378_screen_treatment_20266719_5games.json`.
- Turn traces: `traces/M-378_screen_control_20266719.jsonl`, `traces/M-378_screen_treatment_20266719.jsonl`.
- Integrity audits: `M-310_live_data_audit_20266719_M378_screen_control.json`, `M-310_live_data_audit_20266719_M378_screen_treatment.json`.
- Raw paired/count diagnostic and input fingerprints: `M-378_screen_pair_diagnostic.json`.
- The frozen analyzer failure is reproducible with its preregistered command; it raises `ValueError: candidate/trial configuration differs from preregistration` before computing outcome gates.
