# M705 post-disposition three-family research slate

**Date:** 2026-11-17. M705's Belief-family advancement gate failed; the aggregate result is inconclusive and the uniform guard missed. The family streak is Belief=1 after M704 Data. M705 seeds and labels are retired and excluded from any follow-up tuning.

## Independent sequential investigations

### A. First-principles theorist

The observed action is an intermediate variable. Better `P(action | rack, board, profile)` likelihood can coexist with a worse marginal estimate of rack composition because posterior quality also depends on the tile prior, replacement draws, finite particles, and the scoring target. The more decision-proximal question is whether using the frozen action model to predict an opponent reply changes our own move choice beneficially. This should be tested as a separate causal intervention with equal wall-clock search budgets.

### B. Adversarial critic

M705's HASTY and SIMMING outcomes point in opposite directions, and both treatment arms miss the uniform guard. A profile-conditioned reply model could exploit the labels used to fit M704, assume the test opponent profile is known, or spend more time per sampled reply. Guard against these with fresh Macondo games, frozen development maps, per-profile results, a shared-T4 comparator, the current max-score comparator, balanced seats, identical move/time budgets, and an explicit runtime gate. If the model only wins against the profile it was fitted to, report that narrow scope.

### C. Cross-domain researcher and external transfer

Richards and Amir's Scrabble model combines a tile-count prior with action likelihood to infer racks and biases simulation; its original deterministic best-play likelihood and Quackle/TWL06 setting are not equivalent to M704's profile-conditioned softmax. Macondo's implementation notes describe generating legal moves, ranking by equity, and searching a selected set. Together these motivate a narrow transfer: reuse a calibrated action-choice distribution as the simulated reply policy, and measure the downstream decision result rather than assume the likelihood gain is strategic value. Ge et al.'s safe/robust exploitation work in imperfect-information games warns that model error and worst-case behavior matter; M706 should preserve current max-score as a control and report each pinned opponent separately. No external code is copied.

Sources:

- Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007: https://ijcai.org/proceedings/2007/239
- Macondo implementation notes: https://domino14.github.io/macondo/howitworks.html
- Ge et al., *Safe and Robust Subgame Exploitation in Imperfect Information Games*, ICML/PMLR 2024: https://proceedings.mlr.press/v235/ge24b.html

### D. Algorithm inventor

For each hidden rack sampled by the existing depth-2 rollout, generate the legal opponent reply set and sample a move according to a full-action static-equity softmax using the frozen profile/phase temperature. Compare (1) current deterministic `max_score`, (2) shared T4/T4 softmax, and (3) profile maps: HASTY T2/T2, SIMMING T6/T6 (high/low bag phases). Keep candidate generation, number of trials, root actions, and per-decision clock fixed. Known profile is a controlled experimental input, not a claim that Mitsake can infer an unknown Macondo profile online.

### E. Experimental scientist

First establish exact action-probability parity with the M704 scorer for small legal move sets, phase-boundary tests, deterministic RNG replay, and unchanged legality. Then benchmark treatment and controls on fresh development roots under the same decision clock and verify completion/latency. Only after those gates, run a preregistered paired Macondo screen with held-out seeds reserved before outcomes. Primary metric is paired spread; monitor overruns, completed trials, action changes, and both profiles. An exploratory screen can reject futility or runtime risk but cannot promote a default; any confirm uses the existing promotion court and its unchanged gates.

### F. Performance engineer

`_opponent_reply_after_our_move` already has all-legal equity-softmax modes, while deterministic `max_score` uses best-only native generation. The main risk is move-generation and normalization overhead reducing the number of root rollouts within the same clock. Reuse the streaming native path if it is mathematically identical, add per-reply cost counters, and stop early if the fixed decision-clock feasibility gate fails. Do not compare equal simulation counts while allowing one arm extra CPU.

## Candidate comparison

| Candidate | Primary family | Hypothesis and expected value | Evidence / cost / uncertainty |
|---|---|---|---|
| **A. Frozen profile action models as sampled depth-2 reply policies** | Opponent action or reply policy | A profile-conditioned sampled reply may make Mitsake's root ranking more accurate against the pinned opponent, improving matched-clock paired spread. | Highest direct strength relevance. M704 supplied independently confirmed action-likelihood heterogeneity; M705 showed that downstream rack inference does not follow automatically, which makes direct decision testing informative. Moderate implementation and panel cost; high compute and model-transfer uncertainty. |
| **B. Public-observation MCTS with shared information-state action statistics** | Search structure and endgame solving | Approximate shared information-set tree search may reduce hidden-world strategy fusion at a fixed clock versus current depth-2 rollouts. | M675's five-root exact fixture found a narrow clairvoyance gap, but M681/M698/M699 exact value cohorts repeatedly failed 60s feasibility and M683 lacked eligible roots. High upside, high implementation/data risk; must first solve sampling feasibility rather than repeat exact-oracle work. |
| **C. Cost-aware root trial allocation from measured action-cost predictors** | Compute allocation, sampling, and metareasoning | Allocate depth-2 trials by predicted marginal cost and uncertainty to improve decision regret per fixed wall clock. | M701 measured low action-cost rank persistence (median Spearman 0.25, exploratory due warm-up deviation); M674 and M691 did not support their tested regret allocators. Useful high-information mechanism test, but prior evidence lowers near-term expected strength and implementation must avoid repeating those estimators. |

## Selection and next experiment

Select **A: M706, Opponent action or reply policy**. It has the strongest present evidence-to-information ratio and tests the missing causal link from a predictive behavior model to move quality. M704's maps are frozen inputs, not refit. M705 labels are not reused. M706 will have its own preregistration, development/runtime feasibility gates, fresh seed map beginning no earlier than 20296618, equal wall-clock budgets, and a confirmation plan before any results are seen. First inspect M704 model serialization and depth-2 API/configuration, then write the exact compute/latency protocol and focused probability-parity tests. No production defaults, champion, EX-182, or promotion gate changes.
