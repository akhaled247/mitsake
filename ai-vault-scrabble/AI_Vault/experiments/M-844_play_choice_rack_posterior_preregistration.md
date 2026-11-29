# M844 preregistration: infer a hidden rack from a board-conditioned play

**Date:** 2026-11-22. **Primary family:** Opponent action or reply policy. **Secondary:** Belief state / rack inference. **Substantive-family streak:** 1. **Stage:** exact synthetic local mechanism test; no competitive strength claim.

## Hypothesis

When a player selects a legal move using board-dependent score with bounded random lapse, observing that move gives additional information about their hidden rack. A Bayesian posterior using the rack's full legal-play set and a score-greedy-with-uniform-lapse action likelihood will achieve lower expected rack-multiset Brier score than (a) a policy-unaware uniform prior and (b) a posterior that assumes uniform selection from each rack's legal play/pass set.

## Frozen state and source model

- Load only the repository-local NWL23 lexicon; no cloud, Macondo, competitive game, or external opponent data.
- Construct the fixed legal board state by placing normal `A` and `T` tiles horizontally at center columns 7 and 8 (zero-based coordinates `(7,7)` and `(7,8)`); require `AT` in the lexicon. The state is a controlled board fixture, not a complete game state.
- Hidden racks contain 3 physical tiles drawn uniformly without replacement from the 10-tile pool `A,A,E,I,L,N,R,S,T,?`; blank is a separate face. This pool respects face multiplicities in the standard distribution. Enumerate all `C(10,3)=120` physical rack assignments and aggregate duplicate-token rack multisets with their exact hypergeometric mass.
- For each rack, legal actions are every generated legal play plus pass. Exchange is deliberately excluded: the measured mechanism is play choice conditional on a turn where the modeled policy chooses from play/pass. This scope restriction must be reported.
- The synthetic behavior policy selects uniformly from the maximum-score ties with probability `3/4`, and uniformly from the complete legal play/pass action set with probability `1/4`. Every action in that set therefore has positive likelihood. The observed action is generated from this exact policy distribution; no random draw is required because all action outcomes are enumerated.
- Treatment posterior: physical-rack prior times the above score-based action likelihood, normalized by observed action. Controls: unchanged prior (ignore action) and rack-conditional uniform legal-action likelihood.

## Primary metric and exact oracle

Compute expected rack-multiset Brier score exactly over every physical hidden rack and every action outcome under the frozen generator. For each observation, the Brier score is the sum over the complete rack-multiset support of `(posterior_probability - one_hot_true_rack)^2`; average using exact joint mass.

The independent oracle enumerates physical tile-index combinations directly, computes the mixture likelihood from the move-score list without calling the treatment posterior helper, constructs each observation-conditioned posterior, and aggregates Brier loss. Require exact equality of treatment and oracle posterior masses, expected Brier numerator, total joint mass `1`, and action-likelihood normalization for all racks. The treatment must also match an independent prior-only and uniform-choice calculation.

## Frozen gates

1. `AT` is lexicon-valid; board tile count is 2; all racks are formed from valid physical instances; at least 20 distinct rack multisets and at least 2 distinct play/pass actions occur.
2. For each rack, action probabilities sum exactly to one and every generated play is legal under the existing generator; pass is included exactly once.
3. Independent physical-index oracle and treatment exact posteriors and expected Brier scores match exactly.
4. The treatment lowers expected Brier by at least **5% relative** to both controls and has strictly positive mutual action information (some observed actions change the rack posterior).
5. Full enumeration completes within **30 seconds**. Use a parent-enforced direct-child timeout at 30 seconds and persist stdout/stderr/lifecycle; no retry or seed replacement.

Failure classification: an oracle, legality, conservation, or likelihood mismatch is a correctness failure. If the exact model passes but the 5% predictive gate fails, reject the usefulness of this frozen score/lapse model for this board and pool; do not tune the lapse, pool, board, or threshold on this output. Runtime timeout leaves the predictive hypothesis unadjudicated and retires the complete fixture frame. A pass validates only this synthetic policy-specific posterior mechanism, not human/Macondo calibration, game strength, or production readiness.

## Confounds and source transfer

The generator and treatment use the same known policy, so this is a matched synthetic mechanism test; real opponents may use different utility functions and may exchange. The one fixed board and three-tile rack are narrow. Richards & Amir, IJCAI-07, [Opponent Modeling in Scrabble](https://ijcai.org/proceedings/2007/239), condition rack beliefs on observed plays and assume the highest static-evaluator action. Jara-Ettinger et al., [Action understanding as inverse planning](https://www.sciencedirect.com/science/article/pii/S0010027709001607), formalize Bayesian inversion of a probabilistic action model. M844 tests a bounded-rational mixture over the actual legal play/pass set; neither source code nor opponent data is copied.

## Protocol and reproduction

Run focused tests and a seed-free action-likelihood preflight first. Freeze hashes of the slate, preregistration, implementation, tests, parent supervisor, engine sources, and local lexicon before the formal enumeration. Verify all hashes, then execute the parent exactly once. Store full result, exact oracle summary, source freeze, process logs, manifest, and disposition under the AI Vault. No seeds, no external corpus, no default/champion change.
