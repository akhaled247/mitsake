# M724 post-disposition three-family slate

**Date:** 2026-11-17. The latest substantive mechanism family was Compute allocation (M724; family streak 1). The next hypothesis must use a different primary family.

## Independent candidate assessments

| Candidate | Primary family | Mechanism | Evidence, information value, impact, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Online Bayesian opponent-profile mixture** | Data, opponent characterization, empirical behavioral models | Update posterior weights over frozen HASTY/SIMMING action-policy models from the opponent's public move sequence, then score each next action prequentially. | M704 established profile-specific prediction gain (+0.377 nats/play overall; HASTY strong, SIMMING weak). M705's fixed equal-profile rack mixture missed its advancement/guard, suggesting static mixing loses profile information. High information value for future reply modeling; moderate implementation cost; uncertain generalization beyond the two pinned policies. |
| **B. Compact belief-state rack inference** | Belief state, rack inference, hidden-information modeling | Condition the unseen-rack posterior on a small, frozen opponent-policy latent state with strict deadline fallback. | Potentially direct strategic impact, but M705 was inconclusive and M708's high-bag posterior exceeded runtime by a wide margin. High uncertainty and high compute risk. |
| **C. Risk-sensitive move utility by score margin** | Evaluation, utility, learned value or policy models | Use a score-conditioned tail utility to reduce move-selection errors when winning/losing. | M630/M631 did not reach independent confirmation because of feasibility/runtime failures. Possible high impact, but implementation/evaluation cost is high and existing evidence is only descriptive. |

## Selection

Select **Candidate A as M725**, primary family Data/opponent characterization (new substantive streak 1). It isolates whether observed public action sequences identify which already-frozen policy model predicts the opponent, before integrating that posterior into reply search. This directly follows M704's predictive signal and tests an explanation for M705's static-mixture weakness without reopening M704/M705 outcomes or changing their thresholds. M725 uses new seeds and a one-shot heldout cohort. It makes no playing-strength claim.

The alternative opponent-reply integration from M706 is not selected: its local preflight exceeded 1,200ms in 41.25% of calls, so online use needs separate compute work. M725 first tests the lower-cost posterior mechanism at the action-prediction level.
