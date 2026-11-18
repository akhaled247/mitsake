# M622 preregistration: MTD(f) bounded exact endgame search

**Status:** preregistered before M622 implementation and timed outcome collection. **Primary family:** Search structure and endgame solving. **Streak:** follows M621 Other, so this is a new family in the current sequence. **Secondary family:** runtime measurement only.

## Hypothesis and mechanism

H1: Replacing the current one-pass full-window root alpha-beta driver with an MTD(f) root driver (repeated integer null-window alpha-beta calls, shared lower/upper-bound transposition table, initial value guess 0) will increase exact root completions at a fixed six-second budget on the four selected M621 development states. The causal mechanism is reuse of TT bounds across threshold tests while avoiding a wide-window traversal at the root. The MTD(f) root action is recovered after convergence by checking root children against the exact value with the corresponding integer null window.

The recursive alpha-beta implementation, legal actions, terminal utility, action ordering, TT key/entry policy, and root player remain identical. MTD(f) is diagnostic opt-in only. No default or champion change is authorized by this experiment.

## Frozen baseline, treatment, and data boundary

- Baseline: current native bounded exact solver, root mode 0, one full-window root pass.
- Treatment: same solver with new diagnostic root mode 14 using MTD(f), start guess 0, shared per-call TT and history table, with exact root action recovery.
- Data: M621 development states m621-dev-002, m621-dev-005, m621-dev-007, and m621-dev-008 only. These are the four states for which the already-open M621 development oracle hit its 30,000-call cap. Do not read or evaluate any M621 held-out move/oracle outcomes. M621 held-out results remain sealed.
- Each state/arm receives two independent calls, each capped at 6,000 ms. Arm order is AB then BA within each state. The per-call clock includes legal root generation, convergence passes, and action recovery. No seeds are consumed.

## Correctness fixtures and gates

Before timed states, run small deterministic exact fixtures against the existing independent exhaustive Rust oracle. Include both root-turn polarities, a forced terminal branch, and at least one tied optimum. Baseline and MTD(f) must return the oracle value and a legal action whose oracle value equals the optimum. Any disagreement rejects the implementation and stops timed evaluation.

Primary mechanism endpoint: number of completed exact root calls among eight treatment calls minus eight baseline calls. Advancement requires a difference of at least +2 treatment completions, all completed same-state values to agree, and no illegal selected action. This is a development feasibility gate only, not a strength claim. If fewer than two calls complete in either arm, classify the comparison as low-information and report per-call work without claiming efficacy. If treatment completion gain is below +2, reject this registered useful-throughput hypothesis for this cohort. No thresholds will be altered after outcomes.

Record per-call completion, exact value if complete, legal-action identity, nodes, elapsed time, MTD(f) pass count, and timeout stage. Runtime is deadline-censored and not itself evidence of equal speed. No p-value or playing-strength claim is planned for this four-state feasibility diagnostic.

## Falsification and interpretation

- Correctness failure: implementation/TT-bound or root-action recovery defect; stop timed search.
- Correctness passes but treatment gain <2 completions: registered throughput hypothesis fails on this development cohort; do not retune on these states.
- No completions in both arms: feasibility diagnostic is inconclusive; distinguish insufficient 6s budget from algorithmic benefit, and do not infer a winner.
- MTD(f) gains completions with matching exact values: mechanism feasibility signal only. Independent fresh-state confirmation is required before any broader claim.

## Freeze and resource limits

Before outcomes, freeze preregistration, source-review artifact, cohort and integrity hashes, implementation/source hashes, Rust release binary/build identity, runner hash, fixture list, and this exact schedule. Maximum timed solver time is 96 seconds total (16 calls x 6 seconds); build and fixture correctness are separately recorded. Stop each call at its fixed deadline. No background processes, held-out evaluation, competitive seed use, benchmark threshold/default edits, or champion changes.

## External source

Mechanism, assumptions, domain mismatch, transfer, and provenance are documented in `M-622_external_search_audit.md`, based on Plaat et al. IJCAI 1995 and the later arXiv exposition. No code is copied.
