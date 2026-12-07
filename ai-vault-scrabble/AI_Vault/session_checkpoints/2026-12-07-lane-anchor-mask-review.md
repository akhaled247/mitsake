---
title: Per-lane anchor mask covers predicate source review
audience: agent
agent_load: default
date: 2026-12-07
---

# Verdict

**Semantic GO for an isolated later cycle. Not implemented, frozen, preregistered, or benchmarked.** Keep seed `20299015` unreserved.

## Candidate

In `scan_line_inner`, build one 15-bit mask from the current lane's existing `anchor_indexes` and replace each `anchors.contains(&(row, col))` check in `covers()` with a test of the placed cell's lane-index bit. Preserve the explicit empty-board center test. Do not prune starts, change trie traversal, alter placement identity, or combine with another optimization.

## Equivalence argument

- Each placed coordinate comes from `coord(fixed, index, horizontal)` on the current scan lane.
- `MovegenBoardContext::new` constructs each `lane_anchor_indexes` vector by filtering indexes `0..BOARD_SIZE` against the global anchor set. The result is sorted and unique. A mask with bit `i` set exactly when `i` is in that vector has the same membership predicate for every placed tile on that lane.
- Indexes are `0..14`, which fit in a `u16` without using bit 15.
- Keep the empty-board check for `(CENTER, CENTER)` explicitly. In the current board context the only opening anchor is center, but retaining the special case makes the existing rule clear and protects against mismatched inputs.
- Test every newly placed tile with `any()`. Do not impose a leftmost-tile/anchor rule; the prior diagnostic found **162/406** accepted moves whose leftmost placed tile precedes their leftmost covered anchor.
- Through tiles are not in `placed`, so they do not become hook hits. Each direction tests its own lane mask; a square can appear in its horizontal and vertical lane masks.

## Cost hypothesis and limits

After-one-greedy had **2,218** covers evaluations: **406** pass and **1,812** fail. False placement lengths were `{2:378, 3:832, 4:506, 5:96}`, or **5,756** failed HashSet membership checks alone. This is operation-count evidence, not timing. A lane mask fold is O(anchors in the lane), once per `scan_line_inner` call; do not rebuild it inside the start loop or derive it from the global HashSet for every record. Caching it on `MovegenBoardContext` duplicates existing lane-index information and is not expected to improve the cost tradeoff over building the small mask once per lane call.

Expected throughput upside is modest and unmeasured; current profile gives native walk about **986 μs** on this fixture. The mask does not change algorithmic work or legal plays. The current worktree is dirty across native, Python, tests, and benchmark files, HEAD `e72ac1e0` is one commit ahead, and existing frozen ZIPs do not match its compile inputs. First freeze the intended current default as a new baseline, then change exactly one native compile input and produce an ABI-matched candidate bundle.

## Prior experiments and gates

- `scan-line-start-reach` is **FAIL / REVERTED**; do not use the 126-path tile-count bound or prune starts. This mask changes membership representation only.
- `compact-maxscore-dedup` is **FAIL / REVERTED**; it changed play identity dedup after `covers()` passed. This mask is an anchor-membership predicate and does not change keys.
- Do not combine with opening-2LS or search-root-exchanges.
- Minimum focused parity: empty-board center and both orientations; occupied hook lanes; edge indexes 0/14; multiple anchors; through tiles and blanks; after-one-greedy **29/406**; empty `AEINRST` **66/2392**; direct mask-vs-HashSet predicate equivalence; both uncached and cached-context generation paths.
- Any later performance cycle requires full `cargo test`, full Mitsake pytest/native gate, `python3 benchmarks/benchmark.py`, and the fresh paired native pre-screen against a newly frozen baseline. Require identical outcomes/spreads **40/40**, legal-plays/s geometric CI lower bound **>1**, game-wall geometric CI upper bound **<1**; missing metrics fail. Do not promote or change defaults from this internal heuristic court.
