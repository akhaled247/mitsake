# M739 external research transfer audit

**Candidate:** Cross-fitted conditional opponent move choice under sampled racks. **No code or external data copied.** Sources checked 2026-11-19.

## Richards & Amir, “Opponent Modeling in Scrabble” (IJCAI 2007)

- Source: https://ijcai.org/proceedings/2007/239
- Mechanism: Bayesian update over hidden opponent leaves. For a hypothesized leave, reconstruct the full rack and legal plays, then assign likelihood to the observed move. Their concrete policy model assigns probability 1 when the observed move is the top static play and 0 otherwise; it materially concentrates rack posterior mass.
- Assumptions: opponent choice follows the same static move evaluator; exact legal-play reconstruction for each candidate rack; move is strongly informative about leftover tiles.
- Cost/evaluation: the paper notes hundreds of thousands of possible leaves and samples high posterior mass; Quackle 0.91/TWL06-era comparison against a Quackle Strong Player, not current NWL23 Macondo.
- Transfer limit: this is primarily a **rack inference** method, and its hard 0/1 likelihood is brittle for modern search bots. It does not validate a conditional reply policy for sampled determinizations.
- Small test: reconstruct the observed legal set from actual Macondo training rack, score the chosen move under a smoothed conditional model, and compare with a static equity-softmax baseline on held-out complete games. No old M704/M615 rows may be reused.

## Ganzfried & Sandholm, “Game Theory-Based Opponent Modeling in Large Imperfect-Information Games” (AAMAS 2011)

- Source: https://www.cs.cmu.edu/~sandholm/opponentModeling.aamas11.pdf
- Mechanism: Deviation-Based Best Response tracks observed action frequencies, combines them with a precomputed approximate equilibrium strategy through a Dirichlet prior, updates posterior action probabilities online, then computes a best response.
- Assumptions: repeated interactions, abstract poker information sets/buckets, a usable equilibrium prior, and stationary or slowly changing behavior across observations.
- Cost/evaluation: the paper reports real-time operation and improved win rates in limit Texas Hold’em against several agents; this is not a Scrabble result. It explicitly warns that rich offline histories and private opponent information may be unavailable in online use.
- Transfer limit: Scrabble has enormous state and legal-action spaces, and Macondo opponent identities/configurations may change between games. Direct action-frequency tables do not transfer.
- Small test: use a compact candidate-relative representation and complete-game grouped holdouts; compare static prior, pooled conditional model, and calibrated probability mixture without retaining opponent IDs as features.

## Ganzfried, “Consistent Opponent Modeling of Static Opponents in Imperfect-Information Games” (arXiv:2508.17671, 2025)

- Source: https://arxiv.org/abs/2508.17671
- Mechanism: identifies that sampled Bayesian best-response families can fail to converge to an opponent’s true strategy when that strategy lies outside the convex hull of the sampled prior models; proposes a sequence-form convex objective solved with projected gradient descent.
- Assumptions: repeated-game observations, known game/strategy representation, static opponents, and tractable sequence-form optimization.
- Evaluation: theoretical consistency analysis and experiments in small imperfect-information games; no Scrabble or Macondo evaluation.
- Transfer limit: the sequence-form method is not directly feasible for the full Scrabble tree. The relevant warning is model-class misspecification: a finite mixture of fixed policies may never represent the opponent.
- Falsifiable transfer: a richer conditional action model should improve held-out log loss over the best finite static mixture, with calibrated probabilities across HASTY/SIMMING/ELITE. If it does not, the proposed representation has no evidence of additional predictive value.

## Wen et al., “Fighting Copycat Agents in Behavioral Cloning from Observation Histories” (NeurIPS 2020)

- Source: https://proceedings.neurips.cc/paper/2020/hash/1b113258af3968aaf3969ca67e744ff8-Abstract.html
- Mechanism: learns a representation that suppresses nuisance information about the previous expert action while retaining next-action predictive information, addressing spurious temporal correlations in imitation learning.
- Assumptions/evaluation: partially observed imitation tasks with action histories; not a tile-placement game.
- Transfer limit: Scrabble board state legitimately contains previous moves, so wholesale removal would destroy useful legality and tactical context. The useful caution is to split by complete games and test whether explicit previous-action identity adds apparent prediction without generalizing.
- Small test: compare the registered state/action feature model with an ablation of explicit previous-move features on held-out games; retain the ablation as a diagnostic only, not an outcome-driven model-selection loop.

## Candidate mechanism and falsifier

The proposed distinction from M615/M673/M704 is direct supervised conditional ranking of legal moves from action features, rather than a posterior over a few fixed opponent types, minimax selection among reply models, or profile/phase temperature lookup. Use complete-game grouped cross-fitting; never split turns from the same game across fit and test. During offline training, the observed player's own rack is legitimate model input because it is available to that player; at inference, the model receives the sampled rack in each determinization. No actual hidden opponent rack may enter public-state features or held-out prediction. Primary prediction claim: improve held-out per-choice log loss and calibration against the strongest fixed equity-softmax baseline without profile-specific collapse. If the observed gain disappears under complete-game splits, misses calibration, or requires opponent ID/history leakage, reject the mechanism before strength testing.
