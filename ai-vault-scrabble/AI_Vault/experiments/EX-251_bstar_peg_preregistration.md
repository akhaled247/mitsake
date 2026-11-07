# EX-251 preregistration — B*-style best-first PEG allocation

Status: preregistered before implementation; seed blocks registered in the seed ledger.  
Phase task: M-266.  
Mechanism survey: [M-266 B* survey](M-266_best_first_bstar_survey.md).

## Hypothesis

At one-bag PEG decisions, a best-first B*-style scheduler over the four existing finalists and their finite physical-rack worlds will complete more decision-relevant PEG work within the existing 6,000 ms clock than fixed sequential finalist search. It will concentrate effort on unfinished branches whose stage-zero confidence intervals still overlap the incumbent and use refinement only when one finalist's refined value exceeds every rival's preregistered upper bound. If the criterion is not met at the deadline, keep the stage-zero action unchanged.

## Primary intervention

Replace the iterative PEG branch's fixed finalist-by-finalist continuation allocation with an anytime, bound-directed B* scheduler. Retain existing finalist ordering, finite world set, terminal solver, score objective, alpha-beta semantics, and stage-zero selection. The scheduler tracks per-finalist lower/upper aggregate values over completed and uncompleted physical worlds, expands the live finalist/world branch with the greatest potential to resolve the root choice, and can stop when one finalist's conservative lower aggregate exceeds every rival's upper aggregate. On timeout or overlapping bounds, preserve the existing stage-zero choice atomically.

The candidate confidence intervals are ordering/continuation bounds, not formal proofs of population value. The implementation must label them as empirical confidence intervals and must not present them as exact bounds. If the interval construction cannot be validated against exhaustive values on small fixtures, no panel run occurs. EX-250 PVS and EX-248 LMR, aspiration, stochastic sampling, PUCT, sequential halving, win-probability ranking, and all other exploration flags remain off.

## Frozen court

Treatment and independent control use Rust, NWL23, macondo-simming, depth 2, 6,000 ms per decision, 12 candidates, 64 requested trials, equity_score_union, uniform opponent racks, legacy rollout utility and transition, max-score reply evaluation, spread objective, exact endgame threshold 6, score-sacrifice guard enabled, flat clock allocation. Treatment enables the existing one-bag iterative-TT PEG mode; EX-251's primary implementation change replaces its fixed sequential finalist schedule with the B* interval-guided schedule. Control uses the same 6,000 ms court without PEG. Do not tune any setting after observing the screens.

## Seeds and panels

Registered before preregistration and code in docs/plan/benchmark-seeds.md:

- Treatment screen: 20264816–20264820, 5 games.
- Independent control screen: 20264821–20264825, 5 games.
- Treatment exploration confirm: 20264826–20264835, 10 games, conditional.
- Control exploration confirm: 20264836–20264845, 10 games, conditional.
- Hasty guardrail: 20264846–20264850, 5 games, diagnostic only.

Treatment and control blocks are independent and analyzed unpaired. No reserved or consumed block is recyclable. Screen cap: 2 hours per arm. Combined exploration-confirm cap: 4 hours.

## Correctness, activation, and continuation gates

1. Before coding, full pytest passes with the required project venv. If Rust changes, run maturin develop --release using VIRTUAL_ENV=ai-vault-scrabble/.venv; run full pytest after implementation. Never overlap full pytest with a Macondo panel.
2. Add a small exhaustive PEG fixture comparing the B* root choice and completed bound updates with exhaustive finite-world values. Assert completed refinements equal the exhaustive aggregate and confidence intervals are finite/ordered for valid samples. At a forced deadline, assert the unchanged stage-zero action is returned if the incumbent is not separated.
3. Record B* finalist expansions, physical worlds completed, interval/bound updates, proof terminations, deadline fallbacks, invalid-interval detections, elapsed milliseconds, and selection source.
4. Run both 5-game screens. A crushed treatment screen (mean spread ≤−40 or score rate ≤.15) stops EX-251 with no treatment confirm. A non-crushed screen is still not a rung clear.
5. Run the two 10-game exploration confirms only if treatment is non-crushed, at least one legal B* root separation occurred, at least one physical world completed, zero invalid-interval events occurred, and a completed B* result changed the stage-zero selection at least once. Ordinary deadline fallbacks are permitted and counted; they may not use incomplete PEG values for selection.
6. No positive screen or exploration-confirm result alone advances the rung. If formal promotion is warranted, preregister and run the frozen EX-182 significant-win confirm on fresh seeds. Clear requires mean spread ≥+8 and 95% CI lower >0.

## Analysis

For every completed panel, report mean spread, 95% CI, score rate, cap-hit, wall time, B* activations/proofs/worlds/expansions/fallbacks, timing, and 3–5 replay-supported move patterns with nondeterminism caveats. Use same-seed timelines and mirror the B* flag and all court settings. Report treatment-minus-control Welch 95% CI if both confirms complete. If gates fail, document the exact reason and leave rung 13 blocked.

## Effort and provenance

Maximum hypothesis effort: 8 hours. Allow the two registered screens and, only if eligible, the combined 20-game exploration confirm within the policy caps. The concept is adapted from Hans Berliner’s B* best-first proof search and Brian Sheppard’s Scrabble endgame account of Maven; see the survey. No external engine source or data table is copied.

## Amendment 1 — interval semantics (before code)

The implementation target uses the probabilistic B* variant rather than claiming strict proof bounds over unvisited hidden-rack worlds. Freeze the candidate intervals as stage-zero mean +/- 3.5 standard errors (sample standard deviation divided by square root of the candidate's completed stage-zero trial count); fewer than two samples gives an unbounded interval. Choose the unfinished finalist with the greatest upper interval endpoint for full PEG refinement. After a candidate completes all registered physical worlds, replace its interval with that exact finite-world PEG mean. Stop when the best completed PEG value is strictly greater than every remaining finalist's upper endpoint; otherwise continue until the stage-one deadline and return stage zero if no separation occurs. Do not tune 3.5 or change the selection rule after seeing panel results. This is an empirical confidence heuristic inspired by B* probability-based best-first search, not a theorem about the unobserved rack population. Amendment 1 is recorded before implementation; the frozen seeds and remaining gates are unchanged.
