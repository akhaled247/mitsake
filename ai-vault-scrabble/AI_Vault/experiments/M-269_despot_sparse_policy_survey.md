# M-269 survey — sparse scenario policy search for EX-254

## Evidence from the previous packages

EX-253's root CVaR treatment was active on 96.6% of its confirm decisions but matched the 6,000 ms spread-mean control: -29.9 versus -30.5, with a treatment-control mean difference of +0.6 (approximate 95% Welch CI -61..+62). Do not retune its alpha or sample floor. The next mechanism must change how the engine represents alternative futures rather than summarize the same root trial list differently.

The local ladder already tried full-game terminal rollouts (EX-240), hidden-rack MCCFR (EX-241), root-only ISMCTS replies (EX-242), persistent and action-conditioned rack SMC (EX-243/244), root PUCT (EX-228/229), progressive widening (EX-233), and root CVaR (EX-253). EX-242 was crushed; its tree was limited to the current root, a rack-legal reply, and a counter line. No local trial built a sparse action-observation policy tree over a shared set of complete hidden-state scenarios and penalized policy complexity.

## External mechanism

Somani, Ye, Hsu, and Lee's DESPOT algorithm samples a finite set of latent-state scenarios, constructs a sparse partially observable policy tree from the scenarios, and selects a policy by balancing empirical return against policy size. Its anytime search focuses on policy branches reached by the sampled scenarios. This is a different tree representation from ISMCTS: DESPOT's branches correspond to observable action/reply histories, while each sampled scenario carries a complete hidden state and deterministic continuation.

Primary sources: [Somani et al., *DESPOT: Online POMDP Planning with Regularization*, NeurIPS 2013](https://proceedings.neurips.cc/paper/2013/file/c2aee86157b4a40b78132f1e71a9e6f1-Paper.pdf); [NeurIPS paper page](https://papers.nips.cc/paper_files/paper/2013/hash/c2aee86157b4a40b78132f1e71a9e6f1-Abstract.html). The paper's source and experiments are public; the implementation below will be an original Rust adaptation. No DESPOT source, Macondo GPL source, or external data tables will be copied into the tree.

## EX-254 adaptation

The treatment will sample complete Scrabble scenarios consistent with the public tile ledger: an opponent rack and residual bag order. It will use the same scenario set across the ranked root candidates. For each candidate, a shallow policy tree will include the candidate move, the scenario's max-score legal opponent reply, and one continuation move selected from the observation partition keyed by the public reply and our refill draw. Leaf states are valued with Mitsake's existing static equity. A fixed policy-size penalty of `2.0` spread points per continuation observation branch discourages fitting one move to a single determinization. The action at the current root is taken from the best regularized scenario policy. The score-sacrifice guard remains active.

The package is a DESPOT-inspired sparse policy search, not a reproduction of the paper's full anytime upper/lower-bound solver. Its intended advantage is that worlds with the same public observation share one continuation decision, which should reduce overfitting to hidden rack assignments and spend the exploration budget on consequential reply/draw partitions. The primary outcomes are mean spread against simming and policy-tree coverage. Guardrails require complete scenario accounting and nonzero observation-tree activation; no treatment confirm follows a failed fidelity gate.

## Distinction and risks

EX-242's information-set MCTS screen was crushed. EX-254 therefore does not reuse its availability-adjusted UCB, 512-iteration response tree, or root visitation policy. EX-240 already tested terminal full-game rollouts; EX-254 uses a shallow, observation-conditioned policy tree and static-equity leaves. This distinction is the hypothesis, not evidence that the method will win. Scenario generation, observation-key correctness, and a fixed branch penalty are the main risks. The small five-game treatment screen has a preregistered fidelity gate and cannot clear rung 13.

## Provenance and license

The mechanism is adapted from the NeurIPS 2013 DESPOT paper. The implementation will be original Rust code in Mitsake. Macondo's local source is GPL and will be read only for behavior context; no Macondo code or `winpct.csv` will be copied. The public DESPOT implementation lists multiple license files, including Apache-2.0 and GPL-2.0; no source from that repository will be copied.
