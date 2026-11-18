# M699 disposition: paired exact-solver feasibility failed in development

**Date:** 2026-11-17. **Primary family:** Search structure and endgame solving (streak 2 after M698 Search). **Disposition:** stop before heldout; the DAG speed hypothesis is untested.

## Tier 1 and freeze

The isolated M699 solver implements exact probability-normalized memoization over full hidden states and public information keys. The focused M675/M681/M698/M699 suite passed **15/15**; source compilation passed. Tests confirmed exact fixed-action parity against the uncached solver, exact scaling under a common probability-mass multiplier with a cache hit, and separation of distinct hidden rack assignments. A synthetic end-to-end worker smoke produced the same exact spread (4) in both arms. That fixture recorded zero DAG cache hits and is not a Scrabble cohort result. The loaded native extension SHA-256 was `0b442d982781148bf3f7d6b419cf9a8cb5b0e44f618633d04c96b01f4caf3440`; NWL23 lexicon SHA-256 was `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`.

The implementation was frozen before M699 seed use at `M-699_implementation_freeze.json` (SHA-256 `77034b146fe86e465922837e5729f647f6251c8f910a6cf65e17e80c718c61e7`). The paired runner isolated each solver arm with registered wall/RSS monitoring.

## Development-only run

Fresh development source seeds 6990201-6990206 completed. The public collector recorded nine eligible public states; the frozen public ranking selected one lowest-complexity root per source game. The six selected roots had public complexity values 425, 2,392, 2,516, 3,451, 4,577, and 20,280. No hidden source racks, bag order, or outcomes were serialized.

The paired run started, but the uncached control arm for the root at seed 6990205, turn 31 (17 hidden worlds, 148 legal plays) hit its registered 60-second exact wall cap. The worker traceback identifies the uncached M675 observation-grouping recursion. The run had not yet produced a complete split artifact; no partial per-action values are included here. The process was interrupted while it continued without a per-root progress record. Therefore the development gate of six paired complete roots was not met. Heldout seeds 6991001-6991300 were never invoked.

## Scientific interpretation and impact

The work establishes Tier 1 correctness for the memoized solver on synthetic exact fixtures, but no cohort-level cache-hit, expansion-reduction, or value-parity result. The uncached reference remained infeasible under the registered cap on a relatively low-complexity selected root. This is a runtime feasibility failure; it does not falsify the DAG hypothesis because the treatment comparison did not complete. No M699 source frame is reusable; retire development and heldout frames.

No Macondo games/seeds, competitive strength inference, production/default/champion change, EX-182 change, or promotion claim. Search family streak is now two (M698 and M699). The next substantive experiment must use another family and be chosen from the post-M699 three-family slate.
