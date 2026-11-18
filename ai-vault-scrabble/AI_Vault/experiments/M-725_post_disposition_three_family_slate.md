# M725 post-disposition three-family slate

**Date:** 2026-11-17. M725 Data/opponent-characterization family streak=1. The profile-posterior hypothesis is untested: the 40-game cohort passed integrity, but the preregistered support floor failed before likelihood scoring. The next substantive experiment must use a different family.

| Candidate | Primary family | Mechanism | Evidence, information value, impact, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Fill-to-12 root candidate support** | Root candidate generation and action support | Compare `equity4_score8_fill12` with `equity_score_union` at equal depth-2 calls on fresh roots and validate selected actions independently. | M724 directly observed only 11 unique legal actions from a nominal native top-12 `equity_score_union` request. Rust/Python already implement fill12. High information value, moderate potential strength impact, moderate cost, uncertain value ranking. |
| **B. Public-information rack posterior** | Belief state, rack inference, hidden-information modeling | Marginalize profile-conditioned action likelihoods over a public rack posterior and test calibration/runtime. | M705 fixed mixture was inconclusive and M708 high-bag runtime failed; M725 true-rack offline model outcomes were never scored. Very high upside, high compute risk and uncertainty. |
| **C. Bounded exact endgame boundary solver** | Search structure and endgame solving | Replace shallow heuristic transition with exact finite-bag play/exchange/pass decisions in a compact late-game regime. | M681-M683 exact/search attempts often failed feasibility, but small-boundary solving remains potentially valuable. High upside and high engineering/runtime cost; uncertain. |

Select **Candidate A as M726**, Root candidate generation/action support (family streak 1). M725's failed support gate is independent evidence from the candidate-count anomaly and does not supply tuning outcomes. M726 tests an existing structurally different support mechanism on new roots, with a fixed native-call budget and independent validation. No production/default/champion/EX-182 change.
