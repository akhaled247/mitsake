# M723 post-disposition three-family slate

**Date:** 2026-11-17. M723 Search-structure streak=2. The all-legal screening hypothesis remains untested; its 9,856-call full path exceeded 180 seconds. The next substantive experiment must use a different primary family.

## Independent investigations

### First-principles theorist

M722 proved that a broad fixed support can be feasible on one 191-move root, but its first target root failed parity. M723 repaired parity and then hit the clock cap. The evidence now isolates a real bottleneck: spending thousands of calls to screen all legal moves is not robustly feasible. The current top-12 shortlist remains an information constraint, but brute-force broadening is not the immediate route.

### Adversarial critic

Do not call M723 a strategic failure or lower its call budget until it passes. The next experiment should avoid selecting the winner from an uncorrected noisy maximum. It should retain common-world comparisons, give every supported move a minimum sample, and reserve independent validation. Any apparent advantage from variable sample counts must survive fresh validation.

### Cross-domain researcher

Fixed-budget best-arm identification offers a transfer: Successive Halving allocates a small initial sample to all alternatives, eliminates the weakest, and spends later budgets only on survivors. Jamieson et al. describe Successive Halving as a fixed-budget identification method in stochastic optimization (PMLR 2016, https://proceedings.mlr.press/v51/jamieson16.html). M717's Box Thirding transfer to Scrabble top-64 actions was inconclusive and worse by point estimate, so M724 uses a distinct staged-elimination schedule on a 12-action support. No source code is copied.

### Algorithm inventor

M724 uses four paired stages on the identical top-12 support: sample 4 worlds/action and keep 6; add 8 worlds/action and keep 3; add 16 worlds/action and keep 2; add 24 worlds/action and choose between the last two. The treatment spends 192 native calls total. A fixed 16-world/action control also spends 192 calls. Each stage shares physical rack/evaluator worlds among its active actions; the final selected moves are compared on 128 independent common worlds.

### Experimental scientist

The primary outcome is the paired terminal-free depth-2 validation-value difference between the treatment and fixed-allocation selected actions, equal-weighted by fresh root. Control for adaptive selection bias with a validation stream independent of all four treatment stages and the control's 16 discovery worlds. Bootstrap by root, freeze the entire candidate schedule, and do not tune the schedule after opening results.

### Performance engineer

M723's 9,856-call workload exceeded 180s, while M721's 1,536-call roots took 21.7-35.0s. M724's 640 calls/root (192 per discovery arm plus 256 validation) should take only a small fraction of the cap, but one full seed-free root must prove it. The key risk is noisy staged elimination, not runtime.

## Candidate slate

| Candidate | Primary family | Mechanism | Information value, strength impact, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Paired successive halving on root moves** | Compute allocation, sampling, and metareasoning | At equal 192-call discovery cost, progressively eliminate root actions after 4/12/28/52 accumulated worlds instead of allocating 16 worlds uniformly to all 12. | Directly targets the runtime and wasted-sampling bottleneck; moderate-to-high upside, low expected cost, moderate uncertainty. Prior M516 provides an efficiency stepping stone, while M717 cautions that early elimination can discard the best move. |
| **B. Latent-profile Bayesian rack belief** | Belief state, rack inference, and hidden-information modeling | Update a posterior over frozen opponent profiles from public actions, then mix profile-conditioned rack likelihoods online rather than using a fixed equal-profile mixture. | High strategic upside from hidden-rack inference; M704 predictive likelihood transferred well for HASTY but weakly for SIMMING, M705 rack Brier was inconclusive, and M697/M708 raise runtime risk. |
| **C. Compact opponent-policy reply selection** | Opponent action or reply policy | Sample replies from a frozen profile-conditioned action model using bounded native support, compared at equal clocks with max-score and uniform controls. | High strategic relevance; M706's original integration missed the 1.2s gate in 41.25% of calls, so a feasibility redesign is necessary before strength evidence. |

## Selection

Select **Candidate A as M724**, Compute-allocation family (streak 1). M723's failure gives direct evidence that broadening candidate support by brute force is too expensive; M516's fixed-root paired racing showed a 42.97% reduction in candidate-world evaluations at zero measured regret on its narrow fixture set, though M517 did not provide valid competitive confirmation. M724 tests a different mechanism: staged root-action elimination under a fixed call budget. It uses fresh roots and independent validation. After M723's two Search experiments, this changes the family as required.

## External source note

Jamieson et al., *Non-stochastic Best Arm Identification and Hyperparameter Optimization*, PMLR 2016 (`https://proceedings.mlr.press/v51/jamieson16.html`): Successive Halving uses a fixed overall budget, repeatedly allocates samples to a subset, and removes low-performing candidates. Original setting is hyperparameter optimization, not Scrabble; M724's small four-stage schedule, paired rack worlds, legal actions, and depth-2 value target are a new transfer. No code copied.
