# M734 post-disposition three-family slate

**Date:** 2026-11-19. M734 was stopped at seed-free Tier 2, primary family Opponent action/reply (streak=1). Its strength hypothesis is unadjudicated. M733's data remain development-only and cannot be reused. Compare three distinct families:

| Candidate | Primary family | Evidence and information value | Potential strength impact | Cost / uncertainty |
|---|---|---|---|---|
| Find champion-action counterexamples with branching- and phase-matched controls | Root candidate generation/action support | M733 showed diagnostic enrichment for static top-equity regret but candidate 0 was not the champion action; post hoc descriptors also showed higher branching in mined roots. A new fresh design can directly measure the registered champion action and match controls on bag and legal-move count. | Medium-high: yields targeted counterexamples and tests whether disagreement identifies poor actual champion choices. | Medium; local native evaluation, but matching quota and representative low-bag generation may fail. Diagnostic only, not match strength. |
| Bounded exact response search on fresh low-bag positions | Search structure/endgame solving | Exact value references could reveal tactical misses not captured by shallow stochastic replies. M683/M731 document quota/runtime failures; design a smaller oracle before data. | Potentially high for endgame. | High, with known exact-solver feasibility risk. |
| Predict profile-conditioned behavior on a held-out third opponent | Data/opponent characterization | M704/M705 show predictive gains can fail to transfer uniformly; a third frozen profile could test whether policy response generalizes. | Medium: could avoid overfitting strategy to HASTY/SIMMING. | High: requires new profile data and a genuinely independent policy, and it does not resolve direct decision regret. |

## Selection

Select the first candidate as M735 Root candidate generation/action support. It addresses a specific M733 measurement gap and a concrete branching confound with a materially different target: regret of the actual frozen champion-selected action. It must use entirely fresh local roots, explicitly reproduce the current champion settings from `CHAMPION_REGISTRY.md`, and match or stratify controls on bag range and legal-move count before holdout valuation. It remains a diagnostic discovery study, not a strength or promotion test. The selection does not use M733 roots, rankings, cutoffs, or holdout values to tune M735.
