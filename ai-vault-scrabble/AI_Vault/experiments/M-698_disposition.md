# M698 disposition: exact current-search audit infeasible during development

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (substantive streak 1 after M697 Belief). **Disposition:** stop M698 before heldout collection; the registered mechanism hypothesis remains untested.

## Tier 1 and frozen implementation

The fixed-action exact evaluator was added in `mitsake/scrabble_engine/m698_search_audit.py`. It forces one shared root action across all weighted hidden worlds, then delegates the next root decision to the exact observation-consistent solver. Three focused checks compare it with the independently implemented physical-index oracle, reject mixed public roots, and reject non-unit prior mass. The combined M675/M681/M698 focused suite passed **12/12**. A loaded Windows native extension smoke test ran both frozen SearchAgent arms and returned legal moves. The extension SHA-256 was `0b442d982781148bf3f7d6b419cf9a8cb5b0e44f618633d04c96b01f4caf3440`; NWL23 lexicon SHA-256 was `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`.

The implementation freeze is `M-698_implementation_freeze.json` (SHA-256 `2d7f8e2f7d392e0e4b3e684cd66152042faea65c7978262dd9514bd08669154f`). Three transparent pre-value amendments are preserved: amendment 01 fixes an import path after the runner exited before reading values; amendment 02 fixes lexicon metadata lookup after another pre-evaluation exit; amendment 03 fixes a stale freeze-path predicate. Each correction reran the focused tests and froze the corrected source. These are implementation defects, not algorithm outcomes.

## Development-only execution

The public-only collector attempted six source games, 6980201-6980206, and produced 12 sanitized candidate states. All six games completed. The public-only ranking selected six roots, one per source game, in the preregistered descending `hidden_world_count * legal_play_count` order. The first selected root had 70 hidden worlds and 398 legal root plays. Both agent arms completed legally on all six roots; five chose the same action and one differed. These are development feasibility artifacts only.

After the three pre-evaluation runner fixes, the exact evaluator entered the first root but did not complete within the registered 60-second wall limit. A stack sample located the work in observation grouping within `observation_consistent_value`; that grouping can perform substantial work between budget checks. The run was interrupted without writing any action value, regret, clairvoyant value, or partial exact result. The root is classified as a **runtime feasibility failure**. The exact-value output artifact is absent. The runner's internal timer did not interrupt this uninstrumented grouping region, so the elapsed time is not reported as a precise benchmark measurement.

The development minimum was six complete roots. Because one selected root did not complete, the required development feasibility gate was not met. No heldout seed was invoked; the heldout frame 6981001-6981300 was never collected. Do not retry the failed root, fill the cohort from another candidate, extend the source frame, or use development actions as exact-value labels. Retire the complete M698 development and heldout frames under this experiment. All M675/M697 data remained excluded.

## Scientific interpretation and impact

M698 neither supports nor falsifies the claim that depth-2 SearchAgent has more observation-consistent regret than depth-1. The current evidence is that the registered exact all-actions oracle could not satisfy its resource gate on the first complexity-ranked development root, and its wall cap was not enforced through every grouping operation. This is a solver/runtime feasibility failure, not evidence of strategy fusion in Mitsake. The frozen public cohort and agent actions are retained as provenance but are not eligible for later experiments.

No Macondo games or seeds were used. No competitive-strength inference, default change, champion change, EX-182 change, or promotion claim. M698 Search family ends at streak 1. Next substantive work is selected by `M-698_post_disposition_three_family_slate.md`.
