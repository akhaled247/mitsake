# M713 post-disposition three-family slate

**Date:** 2026-11-17. M713 Compute streak=1 after M712 Evaluation. Its frozen heldout diagnostic was inconclusive: covariance gating selected shared continuation on all 20 roots and matched paired uniform. Do not retune or repeat this rule. All local roots/seeds are retired.

## Independent investigations

### First-principles theorist

At fixed move-evaluation budget, there are two distinct sources of weakness: a candidate can never win if it is absent from the root support, and a supported move can still be ranked poorly. M713 speaks only to sampling noise after a 12-move set was fixed. Root action support therefore remains an independent bottleneck worth measuring directly against strong-engine choices.

### Adversarial critic

An action-coverage gain can be a false improvement if it adds weak moves, forces an opponent-profile favorite into Mitsake's shortlist, or consumes more search work. M588's coverage gain and M612's descriptor-cell miss show both promise and risk. Any new support selector needs heldout observed-action coverage plus a frozen one-ply regret and runtime guard, with profile-specific reporting.

### Cross-domain researcher and source audit

M704 established a meaningful transfer lead: profile-specific Macondo action maps improved confirmation log likelihood over a shared map by +0.37708 nats/play, mostly from HASTY; SIMMING's individual interval included zero. M705 then showed that this better action prediction did not transfer uniformly into rack-composition Brier. This creates a concrete unanswered question at the action-support interface, rather than just another rack-posterior update.

The 1978 Nemhauser-Wolsey-Fisher result gives a greedy approximation guarantee for monotone submodular maximization under a cardinality constraint. Profile-robust max-min coverage is multiobjective and does not inherit that guarantee automatically; the Scrabble selector must be evaluated directly. Source: [paper PDF](https://thibaut.horel.org/submodularity/papers/nemhauser1978.pdf), DOI [10.1007/BF01588971](https://doi.org/10.1007/BF01588971). No source code is reused.

The BestBot author describes five-ply Monte Carlo, Welch t-test pruning, learned leave values, a win-probability model, and parallel simulation; this is useful engineering context, but those claims are not independently reproduced here ([BestBot algorithm notes](https://blog.woogles.io/posts/2025-05-04-the-mathematics-and-algorithms-behind-bestbot/)). The Word Freak site reports one April 2026 win over BestBot, while its own match note says details were still forthcoming ([match note](https://www.wordfreak.ai/updates/word-freak-beats-bestbot)). Its public engine repository is MIT-licensed and describes Rust GADDAG plus neural/hybrid evaluators, but the repository has only one commit and the self-reported match lacks a reproducible panel. Treat Word Freak as a possible future opponent to independently audit, not as established strength evidence or a source to copy ([repository](https://github.com/RoundsForSquares/wordfreak-engine)).

### Algorithm inventor

Test a **profile-robust probability-mass portfolio**: given the same fixed root slots, select moves to maximize the minimum captured action probability across frozen HASTY and SIMMING choice distributions, subject to an equity-quality floor and an always-retained top-equity anchor. Unlike fixed descriptor cells, the objective is probability mass under observed choice models; unlike maximin feature distance, it spends no extra search slots. A possible transfer from submodular optimization is a marginal-coverage greedy procedure, but its objective and guarantee must be derived for the chosen profile aggregation before use.

### Experimental scientist

Use development and heldout Macondo observations from fresh games. Freeze profile action distributions using only prior development artifacts; do not fit on candidate test games. Compare the same K legal root moves against the current E4+S8 support. The primary diagnostic should be equal-profile heldout action coverage; mandatory guards should include full-list one-ply equity regret, profile-wise coverage, support legality, and candidate-generation/runtime cost. No action-coverage diagnostic can promote a production move policy.

### Performance engineer

The selector should operate on the existing bounded candidate union and reuse cached move scores/features. First establish parity and per-root cost on seed-free fixtures. If the candidate union itself must widen substantially, reject before Macondo collection unless a bounded generator can preserve the registered EX-182 clock.

## Candidate slate

| Candidate | Primary family | Mechanism and falsifiable prediction | Evidence, information value, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Persistent-rack belief compression by exact future-equivalence classes** | Belief state, rack inference, hidden-information modeling | Quotient compatible hidden racks by their exact legal-action/leave signatures, then propagate posterior mass through the next draw convolution; predict exact posterior parity with lower state count and latency than full rack enumeration. | M680 corrected the old-rack hypergeometric prior but its Macondo collector failed; M697/708 encountered costly posterior updates; M705 profile likelihood did not transfer uniformly. High upside and information value, high implementation and proof burden. |
| **B. Self-play terminal-value model with cross-policy calibration** | Evaluation, utility, and learned value/policy models | Train a frozen board/rack/score/bag value surface on self-play terminal outcomes from multiple policies; predict lower heldout game-cluster log loss than a score/phase baseline without relying only on the logging policy's selected action. | M664 found +0.0141 nats/decision but missed its +0.02 adequacy threshold and lacked counterfactual labels; M657 collection was invalid; Word Freak's self-play claims are not reproducible evidence. High potential, very high compute/data risk. |
| **C. Profile-robust probability-mass root portfolio** | Root candidate generation and action support | At a fixed 12-action budget, use frozen profile-conditioned action distributions to maximize the worst-profile captured probability mass, with an equity floor and top-equity anchor; predict improved heldout coverage without worse one-ply regret or runtime. | M588 gained +4.05pp coverage; M612's fixed descriptor cells undercovered observed choices; M570 showed top-K support loss; M700 broad pools failed compute matching; M689 widening missed runtime. M704 now supplies a confirmed profile-action signal, changing the feasibility evidence. Moderate cost, high value, meaningful forced-weak-move risk. |

## Selection

## Prior-work audit and reselection

The initial Candidate C was rejected before implementation. The frozen M704 HASTY/SIMMING models differ only by positive softmax temperature over the same equity utility. For each profile, this preserves the same action ordering, so a fixed-K mass-maximizing selector returns top-K equity for both profiles. There is no supported mechanism for the claimed cross-profile support gain. The persistent-rack compression candidate is also removed as stated: source inspection finds persistence, draw-conditioned updates, systematic resampling, and rack-swap Metropolis-Hastings rejuvenation already implemented in `opponent_belief.py`, alongside M680/M697/M708 studies.

Select **M714 Candidate B: multi-policy counterfactual action-value distillation**, primary family **Evaluation, utility, and learned value/policy models** (streak 1 after M713 Compute). It differs materially from M664, which learned terminal outcomes from only the logged chosen action and had no alternate-move counterfactual labels. M713's common-world variance finding supplies a candidate label-generation technique, while its null adaptive-gate result rules out reusing that gate as the novelty. The external Word Freak/BestBot accounts motivate the question but remain unverified claims and are not evidence for advancement. First audit self-play/rollout data support and define a small equal-compute diagnostic with independent action-value references; no production/search integration or strength claim until a separate fresh matched-compute panel passes the existing court.
