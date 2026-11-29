# M799 preregistration: sustained legal state generation for one-bag PEG

**Status:** registered before M799 source freeze and position generation. Local diagnostic only; no competitive seed reservation.

## Selection and causal change

M797's eight unmodified Greedy games captured 0/8 one-bag decision states. M798's single bag-two intervention captured 4/8, including three states reached through the intended legal one-tile action, but missed its frozen minimum of six. Neither experiment ran search. The next step is not a replacement seed block or an algorithm-threshold change: it extends the state-generation intervention earlier and across the whole low-bag interval.

In every game, use GreedyAgent while more than 20 tiles remain in the bag. Once bag count is at most 20 and greater than one, choose the highest-scoring legal one-tile play when available; otherwise use GreedyAgent and record that the intervention could not be applied. Capture the first decision state with exactly one tile in the bag. This remains a legally reachable state, but the intervention deliberately changes its distribution; results are diagnostic-only.

## Hypothesis and search arms

**H-M799 (primary family: Search structure and endgame solving):** The sustained low-bag one-tile policy will yield enough reachable one-bag states to test whether cross-world PEG transposition reuse reduces redundant work while preserving root decisions.

Use eight fixed local seeds 7990001-7990008. Capture and freeze the entire position cohort before search. No selection based on scores, board geometry, or search results; no replacement seeds.

- **Control:** Rust depth-2, 12 candidates, 64 trials, `equity_score_union`, 6,000 ms decision cap, PEG iterative-TT enabled, cross-world sharing disabled.
- **Treatment:** identical settings with cross-world sharing enabled.
- Same frozen public position, arm seed, source, native binary and environment; alternate arm order by seed index.

## Metrics and gates

Record attempts/statuses, intervention application, decision wall/process CPU, cap/fallback, finalist count, completed physical final-draw worlds, PEG nodes, TT/cross-world probes and hits, maximum completed depth, legal action identity, and tile-invariant check.

1. At least six of eight fixed seeds must yield a one-bag position. Otherwise stop before search and classify generator feasibility failure.
2. Treatment must complete all four finalists over every physical unseen-tile draw in at least six positions and record cross-world hits in at least four.
3. On paired positions where both arms complete identical finalist/world sets, actions must match; median treatment/control PEG node ratio must be <=0.75 and median decision-wall ratio <=0.85.
4. Any tile-conservation, legality, source-integrity, or accounting defect stops the experiment.

No inferential strength statistics or playing-strength claim are produced. A mechanism pass only justifies a separate fresh competitive development screen when a suitable host is available. A generator failure leaves the TT hypothesis untested.

## Falsification, resources, and provenance

No cross-world hits or node savings below the frozen gate falsifies the practical reuse mechanism on this diagnostic cohort. A completed paired action mismatch is a correctness failure. An incomplete panel/search or fewer than six states is an operational/feasibility result, not strategic falsification.

Cap position generation at eight games and 600 seconds. Run no more than sixteen 6,000 ms search decisions. No Macondo process, official seed reservation, seed replacement, rerun, or outcome-driven position selection. Local seeds 7990001-7990008 must never be used in official matches. Use Mitsake source and NWL23 only; no external source code or strategy data are copied. M797's unchanged arm helper is reused and frozen by hash.

The runner writes source freeze before generating positions, then atomically freezes all positions before any search. It refuses to overwrite existing M799 artifacts. Reproduction commands will be recorded in the disposition.
