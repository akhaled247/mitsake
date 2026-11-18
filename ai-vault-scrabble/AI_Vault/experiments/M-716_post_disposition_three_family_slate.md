# Post-M716 three-family slate: route M717

**Date:** 2026-11-17. M716's primary Evaluation family ends inconclusive. The interaction model had favorable point estimates against static equity and additive ridge, but the primary confidence and magnitude gates failed. Do not tune on M716 roots, world streams, or values. The next experiment is selected from different families; no choice below can claim Macondo strength without the authoritative competitive court.

## Independent investigations

### First-principles theorist

At a root, compute buys information about action values. The practical decision is the arm with maximal expected terminal utility, while each hidden-rack/evaluator sample has a real native-call cost. Uniformly spending the budget on all actions is wasteful when most actions are clearly inferior; however, arms share world-dependent rewards, so independent-arm confidence formulas can misstate the uncertainty of pairwise differences. A useful target is an anytime allocator whose output is stable under correlated world returns and whose performance is compared at identical calls.

### Adversarial critic

M377 already found a favorable paired-sequential signal against independent sampling; M412's paired knowledge-gradient allocator was worse than paired-sequential; M713's covariance-sign continuation gate always selected the paired method and added no value. A new allocator must not be another covariance-sign switch, knowledge-gradient retune, or sequential-halving restatement. Any adaptive method can overfit early noise, starve the true best action, or exploit a reused final-reference sample. Use independent audit worlds, preserve all arms as eligible, and compare on fresh roots with equal discovery calls.

### Cross-domain researcher

Hwang & Park's ICML 2026 Box Thirding (B3) uses hierarchical ternary comparisons: lift the apparent best arm for more samples, defer the median arm for later comparisons, and discard the weakest. Its stated contribution is anytime best-arm identification when the budget is insufficient to exhaustively sample all arms. It was evaluated on a caption-choice dataset, not correlated Scrabble outcomes, so its guarantee and empirical result do not transfer automatically. The smallest transfer is a faithful B3 selector with common hidden-rack worlds and an independent reference panel. Liu & Bubeck's correlated-arm work further motivates measuring paired action differences, not assuming independent arms. Sources: [B3, PMLR 306 (2026)](https://proceedings.mlr.press/v306/hwang26c.html); [Most Correlated Arms Identification, PMLR 35 (2014)](https://proceedings.mlr.press/v35/liu14.html). No code or weights are copied.

### Algorithm inventor

Candidate A: **data-poor Box Thirding over broad root support**. Freeze 64 top-ranked legal actions and give the selector 32 native calls, so the budget is below the arm count. Faithfully implement B3's source Algorithm 2: randomly introduce arms, then lift the sampled best from a full triple with the prescribed additional calls, defer the median without calls, and discard the weakest. Preserve independent per-arm reward streams to match the source assumptions; measure common-random-number uniform allocation separately.

Candidate B: **deferred-determinization search**. Keep a single public root action across sampled opponent racks, defer hidden-state resolution deeper into a bounded reply tree, and aggregate at the public observation boundary. This targets strategy fusion directly; it is high-upside but risks the exact-search feasibility problems in M683/M698 and overlap with public-observation MCTS work.

Candidate C: **opponent-conditioned public-rack posterior**. Update a compact rack-particle belief using frozen profile-specific action likelihoods, while explicitly separating policy-type and rack uncertainty. M705 showed profile heterogeneity but no overall advancement; M697/M708 found exact or multi-component high-bag inference expensive, so begin with a prediction/runtime feasibility test.

### Experimental scientist

Candidate A has a clean falsifiable contrast: at exactly equal discovery calls and fixed action support, B3 must reduce heldout simple regret versus both uniform common-world allocation and the existing paired-sequential method. Freeze B3 mechanics and the budget before any new roots; the reference must use disjoint hidden-rack/evaluator streams. Bootstrap by root. A positive result on one selected root domain remains only a local action-selection mechanism result.

### Performance engineer

Candidate A is a pure allocation policy over the existing native fixed-world evaluator, with no Rust search changes. It can be profiled on deterministic synthetic reward matrices and one seed-free Scrabble fixture before reserving data. Explicitly count each native call and cap root/split wall time. Candidate B changes search structure and will need worker-level deadline enforcement; Candidate C adds likelihood traversals and is likely runtime-limited on broad-bag roots.

## Candidate slate

| Candidate | Primary family | Mechanism and falsifier | Evidence, information value, impact, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Data-poor Box Thirding** | Compute allocation, sampling, and metareasoning | With 64 candidate arms and 32 native calls, hierarchical lift/defer/discard lowers fresh-root regret against a 32-call equity-top uniform sample. | New ICML 2026 method, directly evaluated in its intended T<N regime. Its source assumes independent arms; M717 preserves independent treatment/control streams and reports CRN separately. No prior Scrabble result tested this algorithm. Moderate cost; high information value; transfer uncertainty is substantial. |
| **B. Deferred-determinization search** | Search structure and endgame solving | Preserve one public action while postponing hidden-state resolution in bounded reply search; falsified by no regret gain at matched calls or infeasible deadlines. | Strategy-fusion target is fundamental and high-upside; M683/M698 show scarce roots and exact-search runtime risks. High implementation and measurement cost. |
| **C. Profile-conditioned rack particle posterior** | Belief state, rack inference, and hidden-information modeling | Action-conditioned likelihoods improve heldout rack prediction over a shared prior without exceeding update-time limits; falsified by no predictive gain or broad-bag latency failure. | M704 profile predictive signal and M705 phase/profile heterogeneity motivate it; M697/M708 caution that exact mixtures are slow. Moderate-high cost and distribution-shift uncertainty. |

## Selection

Select **Candidate A as M717**, primary family **Compute allocation, sampling, and metareasoning** (family streak 1). Its 64-arm/32-call setting matches B3's data-poor screening regime, uses the existing frozen-world evaluator, and permits an exact call-matched test. The critical novelty is the hierarchical best/median/weakest deferment rule, not changing its constants. Before seed reservation, audit the primary algorithm and prior M377/M412/M713 implementations; freeze independent arm streams, equal-call baselines, exact promotion/discard behavior, confidence analysis, and tiered limits. No M716 data or roots may be reused. No default, champion, or EX-182 change.
