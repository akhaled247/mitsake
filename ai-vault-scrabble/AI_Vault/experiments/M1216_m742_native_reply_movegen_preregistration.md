# M1216 M742 native exact-reply move-generation feasibility

**Class: seedless correctness/performance feasibility diagnostic. No strategic or strength inference.** M1214's uncached tree build and M1215's exact memoized build both exceeded their 120-second parent caps. The Rust extension already exposes `native_list_plays`, which materializes the complete legal move list. This probe tests whether moving each M742 reply enumeration to that exact native interface makes the tree feasible; it does not change cache behavior or tree semantics.

## Fixed route

Use development fixture seed **12160001** (repository search found no prior occurrence), play ten deterministic max-score legal turns using the existing Python generator and `tie_key`, and require at least two legal roots. Before tree construction, compare Python and native complete legal move identities on the first reply state, including score and blank identity; equality is required. Then build the unchanged three-world/two-root/two-reply tree with `native_list_plays` substituted only for reply generation. Finish tree, compile, and both sequence-form solves within a 120-second parent cap. Require finite compiled arrays and primal/dual gap <= 1e-8. Persist aggregate public fixture and timing/count data only; no racks, world assignments, move history, payoffs, policies, or regrets.

If parity fails, stop as a correctness failure. If the cap expires, stop this direct native substitution path. The route tests feasibility, not a wall-time improvement claim and not playing strength. No official match seeds, games, opponent results, or defaults are involved. The fixture seed is retired at invocation.
