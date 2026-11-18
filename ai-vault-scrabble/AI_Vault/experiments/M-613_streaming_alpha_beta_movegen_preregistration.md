# M-613 preregistration: alpha-beta cutoffs during legal-move generation

**Date:** 2026-11-14. **Class:** exact-search mechanism diagnostic; no playing-strength claim.

## Primary family and diversity record

- **Primary family:** Search structure and endgame solving.
- **Secondary family:** Runtime and measurement infrastructure.
- This is the first substantive experiment in this family after M612's root-candidate family result; family streak becomes 1 here. M606/M609/M610 are infrastructure-only and do not advance a substantive family streak.

## Evidence and hypothesis

M557's eight bag-empty 12-total-rack-tile branches completed 0/8 at both 2s and 6s; retry1 expanded 104,127–163,127 nodes per branch. Current Rust exact search calls `generate_plays_all`, materializes `Vec<Action>`, sorts the full list, and only then recursively discovers alpha-beta cutoffs. This pays move-generation and allocation cost for siblings that a proven cutoff makes irrelevant.

**Hypothesis:** A streaming exact alpha-beta path that feeds each generated legal action directly to search and aborts GADDAG traversal only after the node's ordinary alpha-beta cutoff will reduce legal actions generated per completed search and improve exact-search completions under the same 6s cap. Any search result that completes must retain the baseline exact minimax value. This is materially different from M421/M422 deadline cancellation (which stopped work at a clock boundary), M431 completed-root incumbent retention, M475 PVS ordering, and M557 full exact-tail feasibility.

The causal mechanism is the removal of full-list materialization and sorting plus legally safe sibling-generation interruption after a cutoff. It does not prune a move before it is generated or evaluated unless alpha-beta has already proved the sibling cannot affect the node value.

## External research and provenance

- Sheppard, “Endgame Play in Scrabble” (2003), describes the empty-bag phase as perfect-information search with high branching and shallow depth: https://doi.org/10.3233/ICG-2003-26302 (opened 2026-11-14).
- Macondo's endgame implementation notes describe alpha-beta over generated moves, sorted response subsets, iterative deepening, transposition tables, and aspiration windows: https://domino14.github.io/macondo/howitworks.html (opened 2026-11-14). This is an author-maintained implementation description, not an independent strength estimate.
- Macondo's v0.13.9 source is GPL-3.0. No code, model, or lexicon data will be copied. The streaming/cutoff mechanism is independently implemented against Mitsake's Rust GADDAG.

## Frozen arms and test procedure

Use the eight exact legal branch states reconstructed by the frozen M557 retry1 runner; these opened development states are not a holdout and cannot support a strength claim. Keep NWL23, board/racks/scores/side to move, exact utility, transposition semantics, deadline, and all other solver behavior fixed.

Compare three arms, each at 6,000ms per branch and two repetitions per state, with arm order rotated across states:

1. **A — baseline:** current full legal-move list, current history ordering, and current exact bounded solver.
2. **B — generator-order list:** fully generate and materialize every legal move, but search in the exact GADDAG emission order. This isolates the effect of removing history sorting from the streaming treatment.
3. **C — streaming cutoff:** emit unique legal moves in the same GADDAG order as B, recurse immediately, and terminate that node's traversal only after the usual alpha-beta condition `alpha >= beta` is established. No wall-clock interruption may be misreported as a complete node or exact root.

Run a separate small exact-oracle fixture set drawn from existing deterministic Rust endgame unit fixtures. Compare completed root utility and optimal-action membership among A, B, C, and an independent exact reference where available. The fixture set and source hashes must be frozen before implementation results are opened. Use no benchmark seeds and do not inspect any sealed test data.

## Metrics and gates

**Correctness is mandatory:**

- On every small exact fixture all three arms must complete and return the same exact root utility; each selected action must be legal and attain that utility.
- Across every M557 branch where two arms complete, root utilities must match exactly. Incomplete searches must remain explicitly incomplete and must never write partial node values as exact transposition entries.
- On non-cutoff generator fixtures, B/C emitted unique action identities must match A's complete legal set exactly. On cutoff fixtures, every emitted action must be legal and traversal must stop only after a recorded valid alpha-beta cutoff.

**Mechanism gate:**

- C must reduce aggregate unique legal actions generated versus B by at least 30% on the M557 branches, or complete at least two more branch-repetitions than B within 6s; and
- C must not be more than 10% slower than B in median elapsed time on branches both complete.

If the correctness gate fails, stop immediately and classify as implementation failure. If correctness passes but both mechanism conditions fail, reject this exact streaming design without a strength panel. A positive mechanism result only licenses a separately preregistered broader endgame evaluation; it does not change defaults or establish playing strength.

## Risks and falsification

- GADDAG emission order may be substantially worse than the baseline history ordering, increasing node count enough to erase generation savings. Arm B isolates this effect.
- Deduplication remains necessary because a placement may be encountered through multiple lanes. C must retain exact stable action identity semantics.
- Callback recursion, deadline interruption, or TT-bound classification could accidentally mark incomplete results exact. Any such case fails the correctness gate.
- Streaming may reduce allocations while leaving movegen scans almost unchanged; the generated-action counter and paired B/C arm falsify the claimed causal path.
- M557's states are an intentionally hard, narrow development cohort. Even a pass is not a general endgame-strength claim.

## Stop rules and production boundary

Two repetitions on all eight states only; no budget increase, state replacement, or additional tuning on these positions after results. Preserve all raw arm outputs, freeze hashes, node/movegen counters, runtime, and reproduction commands. Keep the feature opt-in and disabled by default. No champion, production-default, seed-ledger, or EX-182 change.
