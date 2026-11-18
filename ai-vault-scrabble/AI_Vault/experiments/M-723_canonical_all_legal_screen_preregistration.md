# M723 preregistration: canonical-order equal-call all-legal screening

**Date:** 2026-11-17. **Primary family:** Search structure (consecutive streak 2 after M722). **Class:** fresh public-root paired move-selection diagnostic. M723 does not reuse M722 seeds, roots, values, or source data. No strength or promotion claim.

## Hypothesis

With equal discovery compute, screening all legal moves shallowly selects an action with higher independent shared-world depth-2 value than spending the same number of calls deeply on the top-12 equity shortlist.

M722 did not test this hypothesis: the first target root failed an integrity gate before value evaluation. M723 preserves the mechanism and all numeric criteria; it corrects the full-list ordering contract and records each parity subcondition independently.

## Arms and compute

- Broad treatment: all `L` legal moves in frozen Rust `equity_score_union` order, exactly 4,800 calls/root, allocated as floor(4800/L) worlds per action; remainder calls go to the first actions in that Rust order. Choose highest discovery mean; lowest Rust-list index breaks ties.
- Shortlist control: first 12 unique Rust `equity_score_union` actions, 400 shared discovery worlds/action (4,800 calls). Choose highest mean; lowest index breaks ties.
- Both arms use identical physical opponent-rack draws and evaluator seeds for each shared discovery world index.
- Validate each arm's discovery-selected action on the same 128 new independent worlds, 256 calls total. Evaluator: frozen native depth-2 `legal_state` / `max_score`.
- Total: **9,856 native calls/root**. No call-budget changes from M722 amendment 01.

## Correctness and parity contract

Use the native Rust full candidate list as the canonical broad-arm order and remainder tie-break order. Before value calls, separately verify and record: (1) Python and native legal-action sets are identical; (2) native full list contains every legal action exactly once; (3) native top-12 `equity_score_union` call exactly equals the first 12 actions of the native full list; (4) the control has 12 unique legal actions; (5) root inventory and unseen-tile counts are valid. Any failure stops before value calls and retires the complete new source frame. Do not require Python and Rust to order all cross-language equal-score actions identically; Python full ordering is not used by either experimental arm.

Before native evaluation, build and JSON-validate the complete result row, including all actions, per-action budgets, choice slots, world IDs, output arrays, runtime/call fields, and null placeholders. Verify discovery and validation world IDs are disjoint, streams are unique across roots, board is immutable, and all values are finite.

## Roots, seeds, and resource limits

Use the M722-frozen Rust SearchAgent configuration with alternating Greedy/Random source opponents and alternating seat/profile. Capture only the first qualifying public root: turns 8-40, bag 1-80, rack size 7, opponent rack nonempty, 12-300 legal actions. Never serialize the hidden opponent rack, ordered bag, or private agent state.

- Seed-free fixture frame: **7230001-7230020**, first eligible root only. No value calls during fixture selection; stop if no eligible root, with no replacement. 600s fixture-scan cap, 512MiB parent-monitored RSS.
- Fresh target frame: **7230201-7230500**, quota 20, minimum 16, maximum 300 source games. Reserve only after corrected Tier1, complete one-root runtime, and source/native/config freeze. No replacement or extension.
- Per-root 180s and 512MiB; full-split 14,400s. One-shot collection/evaluation. Any integrity or cap failure retires the whole reserved frame; no retry on those seeds.

## Outcome and decision rules

Primary: root-equal mean of broad-selected minus shortlist-selected validation value. Positive favors broad screening. Use 10,000 root-cluster percentile-bootstrap replicates, seed 7230901. Advance the diagnostic only with at least 16 roots, mean >= +1.0 point/root, and 95% interval lower >0. Evidence against requires at least 16 roots and interval upper <0; otherwise inconclusive. Report per-root paired values, choice indices, support membership, legal counts, runtime, and uncertainty. No repeated looks or criterion changes.

This diagnostic is not whole-game strength, opponent-independent performance, Macondo ladder evidence, or authorization to change defaults, champion, or EX-182. The Search family reaches streak 2; the next substantive hypothesis after M723 must come from a different family.
