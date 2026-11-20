# M750 post-disposition three-family slate

**Date:** 2026-11-20. M749's equal-budget sequential halving showed small favorable synthetic regret deltas, but missed its -0.05 practical gate in both Gaussian strata. The result is not Scrabble evidence. Preserve it as a modest mechanism signal and retire all 240 matrices. Compute-family streak=1; M750 is selected from a three-family slate.

## Independent investigations

### A. First-principles theorist

Scrabble's terminal objective is winning under score and remaining-tile adjustments, not maximizing expected point differential in every position. A move's value can change with the current score lead and tiles remaining. A calibrated estimate of eventual win probability could provide a better terminal utility for shallow rollout search, especially when a candidate's expected score is close but its variance differs.

### B. Adversarial critic

A win-probability surface can look calibrated while being useless for move ranking, or can exploit opponent-specific data leakage. Training and test splits must be by whole seed/game clusters; seat-swapped games from the same deal must not cross splits. The M743 collection ended on an intermittent native helper status before any fit or scoring, so its partial trace is not a development set and must remain retired. Any new collection protocol must treat incomplete games as missing, never as losses, and must not silently replace seeds.

### C. Cross-domain researcher

Quackle's public implementation description evaluates simulated future positions with a lookup indexed by score differential and tiles left, averages those win probabilities over simulations, and ranks moves by the result. This transfers the utility target (win probability) rather than a new move generator. M743 proposed a low-dimensional monotone probit approximation of the same general surface but never reached analysis. A new experiment could test the predictive claim on entirely fresh, game-clustered outcomes while making collector failure independently observable.

### D. Algorithm inventor

Candidate A: fresh monotone win-probability calibration over score margin and tiles unseen, trained with game-clustered data and evaluated once on held-out clusters; then compare decisions on a frozen set of legal-root rollouts against point-differential utility at equal samples. First establish reliable, auditable collection with one seed-cluster panel subprocess with atomic per-cluster outputs and no seed replacement.

Candidate B: posterior rack inference with an explicit calibrated confidence gate. Use an action-conditioned leave posterior only when effective sample size and heldout proper scores beat public-uniform rack sampling; otherwise abstain to uniform. This changes hidden-state beliefs, not terminal utility.

Candidate C: opponent-profile-conditioned reply action model. Fit separate frozen action-choice distributions for Macondo HASTY and SIMMING from new game clusters, then compare their sampled reply values against max-score replies at equal native calls. This targets reply-policy mismatch rather than the rank propensity model rejected in M739.

### E. Experimental scientist

For A, separate collection feasibility from model evaluation. A seed-free multi-process smoke and schema audit must pass first. Then collect fresh, complete games under frozen profiles, lexicon, and seat rotation; split by source seed cluster before fitting. Primary predictive metrics are log loss and Brier against a frozen baseline, with calibration by score/tile strata. A model that predicts win probability better does not by itself establish stronger play; a later equal-compute decision study and the official ladder are still required.

For B and C, use fresh posterior/action labels, exact legality checks, and a separate heldout profile/cluster set. Do not re-open M739's retired labels or M748's retired root.

### F. Performance engineer

M743's collector made progress through 54 complete games before a helper exited with Windows status 0xC0000142 during the next game; a later valid single-call smoke succeeded, but did not explain the failure. The CGP helper is already launched separately on each Macondo turn; M743 instead ran 200 games inside one panel process and only wrote the final panel JSON at completion. A new collector should run each adjacent seat-swapped seed cluster in its own panel subprocess and atomically persist that cluster before starting the next. This bounds parent-process failure scope without claiming to prevent another helper DLL failure. First exercise the orchestrator with synthetic worker results and measure one local paired-game smoke without reserving predictive labels.

## Candidate comparison

| Candidate | Primary family | Evidence and information value | Potential strength impact | Cost and uncertainty |
|---|---|---|---|---|
| A. Fresh calibrated win-probability utility | Evaluation, utility, and learned value/policy models | Directly tests an untested terminal-utility claim. M743 failed before modeling, and a later valid helper smoke changed the infrastructure assessment without validating the model. Quackle documents a score/tile-conditioned probability lookup. | High if shallow search currently overvalues point margin in score-dependent states and calibration transfers to Macondo opponents. | High collection and integration cost; helper reliability, profile drift, and calibration-to-decision transfer remain uncertain. |
| B. Rack posterior with confidence abstention | Belief state, rack inference, and hidden-information modeling | Addresses hidden-rack uncertainty with an explicit fallback; distinct from M739's pooled opponent action-choice fit. Prior rack-inference approaches exist, but Mitsake's earlier runtime/calibration concerns lower expected success. | Potentially high for bingo defense and board control. | High inference and label cost; confidence gates may abstain too often. |
| C. Profile-conditioned reply policy | Opponent action/reply policy | M739's pooled model underperformed profile-specific fixed temperatures, suggesting profile heterogeneity matters. A profile-specific model would directly test that mechanism on new data. | Medium/high against the current Macondo profiles, uncertain across other opponents. | High fresh telemetry cost; risks overfitting two named profiles and adds reply-generation cost. |

## Selection

Select **A as M750**, primary family **Evaluation, utility, and learned value/policy models**. M749's synthetic compute improvement was small and missed its registered practical threshold; the win-probability hypothesis is a separate route toward the actual game objective and remains untested because M743 failed at collection. The valid post-failure helper smoke supports a bounded infrastructure recheck, not a predictive claim. First inspect the current collector and seed authority, then preregister and execute a seed-free one seat-swapped seed-cluster (two-game) process smoke. Do not reserve or launch a fresh predictive cohort until that feasibility gate is documented. Evaluation-family streak becomes 1.

## External research transfer and provenance

- Katz-Brown and O'Laughlin, “How Quackle Plays Scrabble”: its public description says Quackle averages a precomputed win-percentage estimate over simulated futures, indexed by score differential and tiles remaining. This is historical implementation documentation, not independent evidence for a Mitsake gain. [Quackle AI description](https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html).
- Homan, “Opponent Modeling in Scrabble,” IJCAI 2007: reconstructs possible opponent leaves from the observed play, weights them using a Bayesian play model, and reports a 5.2-point mean score increase over 630 games against Quackle Strong Player. This is a distinct belief-state candidate; its 2007 opponent and rulesetting are not assumed to transfer to current Macondo. [IJCAI paper](https://ijcai.org/proceedings/2007/239).
- No external code, data, or model weights are copied. Any later implementation will be original and will retain source attribution.

No Macondo seed is reserved by this slate. The next fresh seed remains 20297180 until a preregistration and seed reservation explicitly say otherwise. Champion/defaults, EX-182, and promotion criteria remain unchanged.
