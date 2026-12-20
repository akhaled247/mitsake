# M1217 M742 native exact-reply move-generation feasibility

**Class: seedless correctness/performance feasibility diagnostic. No strategic or strength inference.** M1214 and M1215 exceeded the 120-second parent cap; M1216 did not reach parity because its harness resolved the progress directory incorrectly. The harness path is fixed. This probe tests existing Rust `native_list_plays`, which enumerates the complete legal move list, as an exact substitute for Python reply generation.

Use fresh development seed **12170001**, ten deterministic max-score legal turns, and at least two legal root actions. Compare complete Python and native legal move identities (placements, blank identity, and score) on the first reply state. If equal, build the unchanged M742 three-world/two-root/two-reply tree with native reply generation and require tree build, compile, and both sequence-form solves within 120 seconds. Require finite compiled arrays and primal/dual gap <= 1e-8. Persist only public fixture digest and aggregate timings/counts. No racks, world assignments, move history, payoffs, policies, or regrets.

Parity failure is a correctness failure; timeout closes the direct substitution path. This measures feasibility only, not strength. The seed is retired on invocation. No official match seeds, game outcomes, external panels, or defaults are involved.
