# M865 preregistration: quality-diversity discovery of support-regret roots

**Primary family:** Root candidate generation and action support. **Stage:** local-only exploratory diagnostic; no competitive strength claim. This follows M864's documented same-family rationale: M740 never evaluated its QD mechanism because one stochastic fixture was infeasible; M819/M821 later found narrow root-support omissions. No M740 root, source frame, outcome, or seed is reused.

## Hypothesis and causal mechanism

Among legal reachable low-bag public roots, retaining the highest pilot support-regret root within each fixed structural descriptor cell will yield a repertoire with greater exact champion-action regret than descriptor-matched random held-out roots. MAP-Elites is useful here only if it finds high-regret states across more than one structural niche rather than repeatedly selecting a single global failure type.

The treatment is the fixed M740 descriptor-and-archive mechanism, evaluated on fresh roots with a new bounded source protocol. This is a test of *counterexample discovery quality*, not an intervention that changes Mitsake's chosen move. A positive diagnostic does not show these roots occur often or that fixing them improves match strength.

## Frozen eligibility, descriptors, and source partitions

A root must have a valid local `PublicView`, exactly 1 or 2 bag tiles, both racks of size 7, 2-32 distinct physical hidden rack/bag worlds under the exact unseen-tile enumerator, and 12-120 legal plays from the full generator. Eligibility is computed before any value search. Do not widen these ranges after observing feasibility.

Use the fixed 24-cell descriptor from M740: bag count {1,2}; hidden-world count {2-8,9-32}; legal-play count {12-32,33-64,65-120}; board occupancy {<=35,>35}. Save only seed/game/turn identity, eligibility, and descriptor during source feasibility; do not save racks, board snapshots, actions, pilot values, or regrets until feasibility passes.

- **Feasibility frame:** deterministic local game seeds 8651001-8651264, one fixed Greedy-vs-Greedy policy and current local default lexicon. Scan each game once. Stop after all 256 seeds or when 16 descriptor cells each have at least one eligible root in both the even-seed and odd-seed partitions. No root value calculation. Hard wall cap: 900 seconds. If the criterion is not met or the cap is reached, close M865 as a source-feasibility/resource failure; do not expand or replace the frame.
- **Source frame (only if feasibility passes):** fresh local seeds 8652001-8653200. Split by the frozen even/odd seed assignment into development and held-out partitions. Capture the first eligible root per `(seed, game, turn)` and stop when 16 common descriptor cells have at least two development and two held-out roots, or the frame exhausts. No reuse of feasibility roots. If fewer than 16 common cells meet quotas, stop without value analysis.
- These are local deterministic simulator labels, not official/Macondo benchmark seeds. Collision-audit them against `docs/plan/benchmark-seeds.md` and prior vault reservations before execution. No network/cloud transfer.

## Pilot selection, oracle, and fixed work

Within each qualified cell, use the first two development roots in lexical `(seed, game, turn)` order. Compute the frozen 8-world pilot on `equity_score_union` top-12 support plus the champion action if absent. Pilot regret is the best pilot action mean minus the champion-action pilot mean. MAP-Elites retains the root with greatest pilot regret per cell; exact ties resolve to ascending identity.

Choose one held-out root per qualified cell uniformly from that cell's first two eligible held-out roots using a frozen local PRNG seed `86508601`; choice may use only identity and descriptor. Freeze the complete elite/control identity manifest and hashes before exact values are opened.

For each selected root, compute observation-consistent two-root-decision terminal spread under the frozen Greedy opponent and exact physical hidden rack/bag support. Compute unrestricted exact value and exact value with the registered champion's first action fixed; regret is their nonnegative difference. Validate each result with the independent physical-tile-index enumerator. Record expansions, elapsed CPU/wall, RSS, and timeout for every call. Per exact value cap: 120 seconds, 250,000 expansions, 2 GiB RSS. There are 16 development elites plus 16 held-out controls, each requiring two exact values: maximum 7,680 seconds. Aggregate cap including source/pilot is 10,000 seconds. Any parity error, timeout, cap breach, illegal action, incomplete pair, or missing result stops analysis and retires the used frame.

## Primary analysis and falsification

Primary paired difference is `development MAP-Elites elite exact regret - descriptor-matched held-out random exact regret`, equally weighted by cell. Bootstrap occupied descriptor cells 20,000 times with frozen seed `86508602`; report percentile 95% interval. Advancement requires all 16 registered cell pairs valid, mean difference >=0.50 spread points, and 95% lower endpoint >0. If the upper endpoint <=0, evidence is adverse for this discovery process in this source regime; otherwise classify the result as inconclusive. Report cell coverage, regret distribution, max/median descriptors, oracle work, and all integrity evidence. Do not select a new subset after seeing values.

Mandatory falsifiers: feasibility-frame quota failure; less than 16 source cells with 2+ roots per split; QD elite regret not exceeding controls by the registered statistical gate; source leak or held-out pilot use; exact-oracle parity failure; or any resource/integrity cap breach. Feasibility failure is not evidence against QD. No threshold, split, seed, descriptor, or policy changes after any result.

## Prior evidence and limits

M740's QD archive implementation passed its focused quota/archive/secrecy tests, but its one-shot seed yielded no eligible low-bag root; its mechanism was never evaluated. M819 found two of eight cached Macondo references outside width-12 candidate support, and M821 found width-24 reference agreement 7/8 versus 6/8 at width-12, with CPU ratio 1.256. These are narrow candidate-support observations, not exact regret or strength evidence. M830's Pareto support changed candidate membership but not actions on six roots and cost 3.40x; M865 does not repeat that support rule. M740, M819, M821, and M830 roots/data are excluded from all M865 measurements.

External transfer source: Mouret & Clune, *Illuminating Search Spaces by Mapping Elites* (2015), https://arxiv.org/abs/1504.04909. The archive retains a high-quality candidate per behavioral descriptor. Published robotics results do not validate these Scrabble descriptors, the pilot regret proxy, or the exact-regret test. No source code is copied.

## Freeze-first execution

Implement an isolated M865 collector/runner, independent input/oracle audit, and tests. Execution is staged: **freeze v01** covers the feasibility-only module/runner/tests and every dependency; run its focused tests, then invoke the feasibility frame once. Only if it passes, implement the already specified source/pilot/exact pipeline without changing any table, thresholds, partitions, seed ranges, or metrics; **freeze v02** must include the current champion identity/config, local lexicon/native extension, complete source and tests before running its focused tests or touching source-frame seeds. Source-frame and oracle stages may start only after v02 tests pass. Each stage is one-shot, writes durable output once, and stops on first integrity or resource failure. No production default, champion, Macondo panel, or promotion threshold changes.
