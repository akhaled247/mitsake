---
title: Sparse cross-mask trie-edge iteration diagnostic
audience: agent
agent_load: default
date: 2026-12-07
---

# Preregistration: sparse cross-mask edge iteration

This is one new, local move-generation experiment after the native pruned-trie screen closed **NO_CANDIDATE**. It does not retune any closed candidate. It uses no game, Macondo panel, official seed, or external lexicon transfer.

## Source basis and hypothesis

In `mitsake/scrabble_native/src/movegen.rs`, the empty-square branches of `walk` at the normal and split paths iterate every `trie.edges(node)` entry and test `(mask & (1u32 << letter_idx)) == 0` before rack availability and recursion. The residual walk bucket is the largest component of the M951 call profile; the counter-only branch audit recorded **7,667** empty-cell handling visits versus **1,257** occupied-child lookups (`session_checkpoints/2026-12-06-maxscore-walk-split-sample.md`). The trie edges are sorted by the local serializer (`scrabble_engine/lexicon.py::serialize_trie_for_native`).

Hypothesis: at nodes where a sparse cross-check mask eliminates most outgoing edges, a precomputed per-node edge-letter bitset can enumerate only allowed edges, avoiding the per-edge rejection loop. Preserve the existing slice scan for dense masks, low-degree nodes, and unsorted input. This is a move-generation traversal change, not a contiguous/CSR trie-layout change.

## Candidate boundary

- Precompute per-node outgoing-letter mask and sorted-edge validity when parsing a trie.
- In a separate opt-in diagnostic movegen entry point, use ascending set-bit iteration only when node degree is at least 4, the trie node is strictly letter-sorted, and fewer than half its edges survive the cross mask. Compute the child offset by popcount of lower letter bits.
- Keep the current scan as the control path and use it for every other node. Production/default APIs continue to use the existing path until a later adoption decision.
- No trie compaction, child lookup change, anchor/move-generation pruning, heuristic/search change, or default change is bundled.

## Frozen profile and arms

Use the 20 public predecision states and first-call reply/own-response stage definitions from `session_checkpoints/2026-12-07-m951-movegen-call-profile.md`. Read in-place M951 trace and NWL23 files only. Do not change racks, board, lexicon, RNG, scoring, or stage capture.

- Control: current edge-slice scan.
- Treatment: sparse-mask set-bit enumeration with the fixed degree/sparsity rule above.
- Three paired AB/BA repeats per state and stage, alternating order; 120 paired stage observations total (60 per stage × 2 arms).
- Require exact best-play and move-count parity on every captured reply and own-response call.
- Record stage wall nanoseconds, walk visits, eligible sparse nodes, skipped edge checks, and the treatment's precomputed metadata size. No board, rack, move, word, score, or lexicon content in artifacts.

## Frozen gates

Primary metric: for each of the 20 states, median of paired `reply_total_ns + own_response_total_ns` per arm, then the geometric mean of 20 treatment/control ratios. Require geomean **<=0.90**, paired bootstrap 95% CI upper bound **<1.00**, and worst-state median ratio **<=1.25**. Also report reply-only and own-response-only ratios; neither may have a geomean above **1.00**. Bootstrap resamples the 20 states, B=10,000, seed 0.

Any action/count mismatch invalidates the screen. Any primary gate failure is **NO_CANDIDATE**; do not retune the rule on these states. No strength or game-total claim follows from a movegen profile.

## Validation and boundaries

- Full Rust suite; rebuild native extension; full Mitsake pytest.
- Local profile only; do not run `benchmarks/benchmark.py`, games, or Macondo because the active route defers game panels on this host.
- Preserve prior dirty work. Do not commit or reset on a non-regressing diagnostic profile unless the repo's required Moves/Sec or Win Rate gate is later completed and passes.
- If any required local trace/lexicon is absent, fail closed; do not substitute seeds or states.

## Artifacts

Rust source, opt-in diagnostic bridge and runner; focused tests; JSONL and a results checkpoint. The existing production movegen entry points remain on the control implementation.
