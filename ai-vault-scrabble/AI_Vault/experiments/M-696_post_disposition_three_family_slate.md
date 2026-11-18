# M696 post-disposition three-family slate

**Date:** 2026-11-17. M696 met its registered evidence-against-transfer interval criterion on fresh profiles, with a disclosed pair of post-collection scorer schema repairs. The frozen model was strongly negative against HASTY and positive against SIMMING. Its two traces are retired and will not be used for fitting, development, or confirmation. M695 was Opponent action/reply policy and M696 was Data/opponent characterization, so both family streaks are one.

## Independent perspectives

### A. First-principles theorist

The actionable unknown is a joint latent variable: hidden rack composition and the opponent's action policy. Public play updates both. A coherent belief is

`P(rack, style | public history, observed action) ∝ P(rack | public history) P(style | history) P(action | public state, rack, style)`.

The simplification is conditional independence of prior rack and style before seeing the action; rack refill must still use the full physical multiset and actual draw chronology. An action likelihood can be informative about rack only under an opponent-policy model, and policy uncertainty must not be collapsed to a falsely precise point estimate.

### B. Adversarial critic

M696 shows a single action temperature can be confidently wrong for a distinct profile. M615's equal-prior three-archetype predictor did not clear its development advancement gate (+0.00979 nats/play vs +0.02); M642's leave-weighted rack likelihood was statistically inconclusive and effectively near zero on its Brier comparison. A new mixture may simply add variance, or infer style from rack quality and board context rather than policy. The decisive counterexample is two policies that make different moves for strategic reasons while holding rack and public state fixed; the posterior must not confuse public context with style. Never use perfect-information post-mortem labels as a substitute for hidden-information action value: PIPMA's authors explicitly describe cases where an imperfect-information-optimal move is a perfect-information mistake.

### C. Cross-domain researcher

Richards and Amir's Scrabble method uses Bayesian evidence from prior plays to bias hidden-rack simulation; its simplifying assumption is that the action likelihood meaningfully distinguishes racks, and its published Quackle-era strength result does not validate current Mitsake models. Ganzfried and Sandholm's Bayesian exploitation method maintains uncertainty over opponent strategies, but its tractable update exploits a structured poker setting; hidden private information requires marginalizing latent states and can be expensive. Transfer the joint marginalization principle, not the poker equilibrium machinery. The IJCAI PIPMA work offers a useful diagnostic caution, not a Scrabble oracle.

### D. Algorithm inventor

Candidate mechanism: keep a compact population over `(rack world, policy style)` particles. Reweight each particle by the probability of the observed legal action under that style and rack, then apply the exact physical tile transition/refill. Search rollouts draw a single joint particle so the same hidden world controls both rack availability and opponent response. Add a robust prior floor so one early action cannot collapse the style posterior. This differs from M615's posterior over three fixed policies alone and from M642's rack-only leave likelihood.

**Repository overlap audit:** `opponent_belief.py` already stores a per-rack `style_log_posterior` and marginalizes the currently supported scalar leave coefficients; this is not a blank-slate joint posterior. M697 must test a substantive extension to distinct action-policy likelihood families (score-only and equity-based choices) and their profile uncertainty. Reimplementing the existing leave-coefficient vector would be a duplicate and is out of scope.

### E. Experimental scientist

Start with an independent exact tiny-state oracle and synthetic agents whose policy style is known and can be held fixed while the rack varies. Measure joint rack-composition Brier/log score and posterior calibration on fresh local trajectories, with train/development and held-out trajectories split by source game. Include a deliberately adversarial context-confounding condition. Require exact posterior parity on enumerable cases, tile conservation, hidden-label isolation, and a strict per-update latency bound before considering any Macondo labels. Predictive calibration is a prerequisite, not a strength claim; later move-value or match testing needs a separate registration.

### F. Performance engineer

M676's exact low-bag update exceeded its 2s hard cap at 5.16s when many rack/refill branches required repeated full legal-play materialization. M679's shared-super-rack likelihood kernel was much faster on its narrow 27-state comparison, but M680's full Macondo collection failed on a CGP helper panic before prediction. Keep the first experiment local and bounded; use the verified streaming/shared-super-rack kernel only after exact parity. Measure tail latency by support size and fail closed rather than expanding the model when a call times out.

## Candidate slate

| Candidate | Primary family | Small falsifiable experiment | Information / potential strength impact | Cost / uncertainty |
|---|---|---|---|---|
| **A. Joint rack-and-style posterior (selected)** | Belief state, rack inference, and hidden-information modeling | On new local trajectories from controlled stochastic policies, compare the joint `(rack, style)` posterior against rack-only and uniform baselines using heldout rack-composition Brier/log score; first require exact tiny-world oracle parity and bounded runtime. | Tests whether style uncertainty repairs action-conditioned tile inference; calibrated hidden racks can directly improve simulated replies and defensive move choice. | High upside. Exact-action enumeration and confounding are risks; local generation avoids the known external helper failure. |
| B. Profile-robust public search | Search structure and endgame solving | On fresh legal states, compare public-information shared-action search using an equal mixture of HASTY-like and SIMMING-like response kernels against one-style determinization search at matched calls; use a small exact reference. | Could prevent style-dependent strategy fusion and improve robust move choice. | M683 search/runtime evidence and exact-reference bottlenecks make feasibility uncertain; reference may not scale. |
| C. Style-versus-move sequential compute allocation | Compute allocation, sampling, and metareasoning | At a fixed rollout budget, compare uniform allocation with an allocator that spends samples first on style identification only when expected root-action ranking can change; validate regret on synthetic matrices with known style. | Could reserve compute for opponent uncertainty only when it affects the move. | M690 was infeasible and M691's VOC policy had substantially worse regret; requires a new valid value-of-information bound. |

## Selection

Select A, primary family Belief state (a change from M696 Data and M695 Opponent). M696 provides a new qualitative reason to represent opponent-style uncertainty, while M615 and M642 warn that a predictor's average log score or a rack-only likelihood can have little practical value. A fresh controlled local study has greater information value than another full-game profile predictor because it can separate rack information from style information, test the exact joint update against a mathematical oracle, and reject the mechanism before Macondo collection. It also addresses M676's computation problem directly through support-stratified tail latency. No M696 action traces or outcomes enter its data.

## External research notes and transfer limits

- Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007: Bayesian inference over possible racks from observed plays, then biasing multi-ply simulation. Assumes a tractable approximate opponent model; reports historical Quackle-era results, not current Mitsake/Macondo evidence. Smallest transfer is exact joint rack/style likelihood on enumerated toy states. [Paper and PDF](https://ijcai.org/proceedings/2007/239).
- Ganzfried & Sandholm, *Bayesian Opponent Exploitation in Imperfect-Information Games*, 2016: maintain a posterior over opponent strategy and respond to its posterior mean; their exact update depends on a structured game and marginalization of hidden private information. Transfer the distribution-over-policies idea; test computational scaling and calibration in Scrabble rather than importing equilibrium assumptions. [Paper](https://arxiv.org/abs/1603.03491).
- Ganzfried & Sandholm, *Game Theory-Based Opponent Modeling in Large Imperfect-Information Games*, AAMAS 2011: infer action frequencies by public-history set and construct a conservative strategy consistent with them before best response. This uses an approximate equilibrium prior and poker abstractions; it suggests a robust-prior floor but is not copied. [Paper](https://www.cs.cmu.edu/~sandholm/opponentModeling.aamas11.pdf).
- Schmid et al., *Real-Time Opponent Modelling in Trick-Taking Card Games*, IJCAI 2011: PIPMA estimates mistake rates from perfect-information post-mortems and adapts after a small number of games, but explicitly assumes perfect-information mistakes align with imperfect-information mistakes and gives a counterexample. Do not use its post-mortem score as the M697 oracle. [Paper](https://www.ijcai.org/Proceedings/11/Papers/110.pdf).

No external code is copied. M697 should preregister a local synthetic/cohort protocol and source freeze before consuming any new local seeds. Predictive success alone cannot trigger production integration or a competitive-strength claim.
