# M822 disposition: conservation-aware bagless greedy leaf

**Outcome: registered directional hypothesis falsified; no strength inference or promotion.** The implementation is correctness-feasible but materially more expensive on this cohort.

## Integrity and implementation

- Reimplemented Macondo v0.13.9's root-player greedy leaf conservation adjustment independently in Rust. The flag is false by default and constrained to the existing Rust bagless route, width24, and one worker. Candidate width and all production/panel defaults remain unchanged.
- Release extension build passed. Two focused native tests passed for duplicate/blank stuck-score arithmetic, zero/partial/full stuck score, truncating penalty arithmetic, zero-penalty parity, and cached/uncached score parity. All 10 focused Python bagless/configuration tests passed. M822 preflight passed without search or Macondo calls.
- Captured eight eligible states from seeds 8220101-8220109; seed 8220105 was ineligible. All 16 Mitsake actions and eight Macondo references were legal and preserved the tile invariant. Both arms completed on all states, reached the same median depth, and had zero fallbacks.
- The pre-registered implementation cache retained exact stuck/total score pairs per state, capped at 65,536 entries. The reference is the pinned Macondo v0.13.9 `SIMMING_BOT`, a policy reference rather than an exact oracle.

## Frozen diagnostic result

At width24, conservation-off and conservation-on each matched Macondo on 6/8 positions. The registered minimum improvement was +1; observed delta was 0. Median completed depth was 6 in both arms and fallbacks were 0/0. The directional gate therefore failed.

All eight captured root opponent racks had zero stuck face value under an independent post-run Python legal-play scan. The two arms selected identical root actions on all eight states. This is descriptive diagnosis, not a modified analysis set or a revised threshold.

Treatment cost was higher: median wall time was 4.649s vs 2.358s; geometric paired wall ratio was 1.475. Median process CPU was 4.523s vs 2.273s; geometric paired CPU ratio was 1.468. Decision nodes differed because altered leaf values changed pruning, including one 3.4x node increase. The sample is too small for a strength claim, but it rejects this unoptimized integration at the registered budget.

## Interpretation and next experiment

The hypothesis that conservation-aware leaves improve local Macondo action agreement on this fresh eight-state cohort is falsified. This does not establish that the underlying heuristic is generally harmful: every root opponent rack had zero stuck score, and the treatment made no root-action changes. The large and variable CPU overhead points to repeated full opponent-rack move generation at greedy leaves as the next mechanism to isolate.

Pinned Macondo source implements a cross-set single-tile playability scan. If every positive-score opponent rack face has a legal one-tile placement, it returns stuck fraction zero without generating all rack moves. If any face lacks such a placement, it falls back to full move generation, preserving cases where a face may be playable only as part of a longer word. This exactness-preserving early exit is a promising efficiency hypothesis for M823. Test its equivalence against exhaustive legal-placement face coverage, then compare full-generation and fast-path conservation search on fresh local states. Keep both routes opt-in and preserve the M822 implementation as the control.

The optimization mechanism is documented in the pinned primary source at [`heuristics.go` on Macondo commit 8a2a24b](https://github.com/domino14/macondo/blob/8a2a24b89445e52162b37ff850e2c1f944fca797/endgame/negamax/heuristics.go). Macondo/MAGPIE code is GPL-3.0; Mitsake's code is an independent implementation, with no source copied. Repository-local pinned source and commit provenance are recorded in the M822 preregistration and source freeze.

No official seed, cloud transfer, full-game match, champion change, default change, or promotion occurred. The M796 full-panel host restriction and M815 cloud-rights boundary remain in force.

Artifacts and reproduction: `external_runs/M822/`; from `mitsake/`, run `scripts/m822_conservation_leaf_screen.py --preflight`, then `scripts/m822_conservation_leaf_screen.py` once. Do not reuse the captured cohort for confirmatory evaluation.
