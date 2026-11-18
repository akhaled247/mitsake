# M721 post-disposition three-family slate

**Date:** 2026-11-17. M721 Data-family streak=1. Pairwise ranker transfer was inconclusive and leaned toward equity on the observed point estimate. Do not tune or reuse M721 data.

## Independent investigations

### First-principles theorist

The current root decision procedure first limits the legal action set, then spends its simulation budget on that set. That is a structural assumption: a move omitted by the equity shortlist cannot be recovered by deeper or more accurate evaluation of shortlisted moves. M721's fixed top-12 comparison cannot test this omission because its reference also contains only those 12 actions.

### Adversarial critic

An all-legal action scan can appear to win simply because it takes a maximum over more noisy estimates. Any discovery-stage winner must therefore be evaluated on independent worlds; otherwise winner's curse makes broad support look better by construction. Use equal total discovery calls and a separate common-world validation stream.

### Cross-domain researcher

Best-arm identification and racing methods allocate samples across arms, while screening methods spend a shallow budget broadly before validating finalists. The transferable mechanism is a compute-matched broad-first search: all legal actions receive a small common-world screen, while the incumbent procedure spends the same calls deeply on its equity shortlist. This is a concrete search-allocation contrast, not an analogy to MCTS alone.

### Algorithm inventor

M722 Candidate A replaces shortlist-first evaluation with equal-budget all-legal screening, then commits one additional independent validation batch to the selected action from each policy. It preserves the current move generator and evaluator; only the placement of the fixed simulation budget changes.

### Experimental scientist

Use fresh public SearchAgent roots, equal per-root discovery calls, common hidden-rack worlds within each arm, and disjoint validation worlds. Select each arm's move using discovery values only. Compare the two frozen selected moves on shared validation worlds and bootstrap by root. A large discovery-stage winner that disappears in validation falsifies the claimed search benefit as selection noise.

### Performance engineer

M721 runtime was 1,536 calls in 21.66s on 225 legal moves, about 14ms/call. A 4,800-call screen plus two 128-world validation samples is projected below 100s for typical 225-move roots, under the proposed 180s per-root cap. The 300-move eligibility ceiling is the main tail-risk; a one-root seed-free probe gates collection.

## Candidate slate

| Candidate | Family | Falsifiable mechanism | Information / cost |
| --- | --- | --- | --- |
| **A. Equal-call all-legal screen, then independent validation** | Search structure | Broad shallow screening over every legal play selects a better move than spending the same discovery calls on the top-12 equity shortlist. | Direct test of the candidate-pruning assumption; high upside, moderate-to-high runtime, manageable with bounded roots. |
| **B. Compressed public-observation subgame search** | Search structure | Merge determinizations by public observation and share action statistics to avoid strategy fusion at a bounded Scrabble decision cost. | High architectural upside; M718 toy semantics passed, but its adapter hit the 6s cap before diagnostics. Requires a redesigned compressed representation and new feasibility test. |
| **C. Sequential paired-world best-arm allocation** | Compute allocation | Spend calls only when uncertainty could change the current equity leader, reducing simple regret versus fixed allocation at equal calls. | Moderate cost and useful metareasoning evidence; M720 found the equity leader already optimal on its Random-vs-Greedy cohort, so new SearchAgent roots are essential. |

## Selection

Select **Candidate A as M722**, Search-structure family, streak=1. It targets a potentially fundamental weakness that M721 did not measure: pruning actions before simulation. Its matched-call and independent-validation design directly controls the main statistical artifact. M718 remains a separate untested Scrabble feasibility hypothesis; M720/M721 roots and values are excluded.

## External source notes

- Macondo official documentation, current docs (`https://domino14.github.io/macondo/howitworks.html`): generates all legal moves, orders by equity, then simulates a small leading set (about 15) with sampled opponent racks and draws. Transfer: shortlist-first is an established practical tradeoff; M722 tests whether equal compute should instead buy broad screening in mitsake. Original setting is Macondo's heuristic simulation, not this fixed-call diagnostic. No code copied.
- Macondo official changelog, v0.13.0 (2026-04-25; `https://domino14.github.io/macondo/changelog.html`): documents faster Monte Carlo, improved Bayesian inference, and exact pre-endgame work. Transfer: strong engines combine candidate simulation with inference and phase-specific solvers; M722 isolates only support-versus-depth allocation. The changelog's win-rate statements are project-reported and not independently reproduced here.
- Macondo project repository (`https://github.com/domino14/macondo`): source is public, but no source code was copied or adapted. Any future code reuse requires a separate license/provenance review.

These sources motivated the question; they are not evidence that M722 will improve play.
