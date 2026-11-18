# M703 post-disposition three-family slate

M703's fixed 0.25 pooled rank selector had a positive heldout point estimate (+0.149 points), but its 95% game-cluster interval began at zero and missed the preregistered +0.25 threshold. Do not tune or reuse its heldout positions. Evaluation streak=2; next substantive work must leave Evaluation.

| Primary family | Hypothesis | Evidence, information value, and uncertainty |
|---|---|---|
| **Data, opponent characterization, empirical behavioral models** | Separate frozen action-choice models for Macondo HASTY and SIMMING improve fresh per-profile next-action log likelihood over one pooled model, with gains reported independently for each profile. | M632 showed an overall predictive signal; M696's cross-profile result diverged sharply (HASTY negative, SIMMING positive), suggesting transfer may hide profile-specific structure. M696 had a post-collection scorer deviation, so this is a new confirmatory collection on fresh seeds, not a strength claim. Moderate cost; medium uncertainty; needs strict profile/seat/game balance. |
| **Belief state, rack inference, hidden-information modeling** | A compact action-conditioned rack posterior improves paired root action value only when its effective sample size passes a frozen threshold, otherwise the uniform composition prior remains active. | M638 had a high-phase predictive pass; M639/M697 exposed runtime problems in larger inference integrations. This isolates decision value with an explicit fallback and fresh legal states. High potential, high compute and oracle uncertainty. |
| **Search structure and endgame solving** | A proof-interval selective continuation expands only root actions whose sound value intervals overlap, reducing wasted exact expansions while retaining a legal incumbent. | M613 reduced generated actions but did not finish exact roots; M698/M699 exact information-set work was infeasible. A sound interval representation is a structural change with high potential and very high implementation risk. |

## Selection

Select **profile-specific behavioral models**. M696 provides direct evidence that the pooled transfer can conceal opposite profile outcomes, while M632 established a candidate predictive signal. M615's online type mixture, M673's reply-choice ensemble, and M695's minimax regret tested different mechanisms and do not answer whether independent fixed profile models generalize within their own profile. Use a fresh, balanced HASTY/SIMMING panel, train only on a development split, and keep confirmation games sealed. Require profile-specific support and equal-game weighting; a gain in one profile cannot mask harm in the other. This is prediction evidence only; no strength inference follows without a later decision-value experiment.

Next unused Macondo seed is 20296458. Do not reserve it until M704 preregistration, CLI/source/runtime freeze, and seed validation are complete.
