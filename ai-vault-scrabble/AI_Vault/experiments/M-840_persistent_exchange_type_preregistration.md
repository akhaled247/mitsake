# M840 preregistration: persistent latent type in sequential exchange inference

**Date:** 2026-11-22. **Primary family:** belief state and hidden-rack inference (new family after two Search experiments). **Stage:** exact synthetic mechanism experiment. **No Scrabble position data, NWL23 file, Macondo process, or official seeds.**

## Hypothesis

When the opponent's exchange policy type persists across two observed exchanges, a joint posterior over `(policy_type, current_opponent_rack)` will yield lower Brier score for the post-second-exchange rack than a reset-type model that independently marginalizes a fresh policy type at each exchange. After only one exchange, the two models must give identical rack posteriors. All posterior distributions must match an independent exact physical-instance oracle.

This tests the value of carrying a shared latent behavior parameter through an observation sequence. It does not claim that either synthetic type matches human, Macondo, or any current engine policy.

## Frozen mechanism

Public unseen multiset `U` has ten physical tiles, the hidden opponent starts with a three-tile rack, and the bag has seven tiles. The opponent exchanges a nonempty multiset of at most three tiles, returns it to the bag, and redraws the same count uniformly without replacement. Our intervening turn is a public pass, leaving `U` unchanged. The opponent then chooses a second exchange from its new rack and redraws. The two observed exchange multisets are the evidence; score and board do not enter this synthetic transition.

The hidden policy type `theta` is drawn once, uniformly from two types, and persists for both exchanges. Both types select among all distinct legal nonempty exchange multisets of size at most three with a fixed 1/4 lapse mixture:

- `DIVERSITY`: with probability 3/4 choose the action that maximizes the number of distinct faces retained, then the number of tiles retained, then lexicographically smallest exchange multiset.
- `PAIR_RETENTION`: with probability 3/4 choose the action that maximizes retained duplicate pairs `sum_f choose(count_f,2)`, then the number of tiles retained, then lexicographically smallest exchange multiset.
- With probability 1/4, either type chooses uniformly from the distinct legal action set. Thus for `A(R)` legal exchange actions, the preferred action has likelihood `3/4 + 1/(4A(R))`; every other action has likelihood `1/(4A(R))`.

The treatment propagates a single `theta` through both action likelihoods and exact exchange/redraw transitions. The control independently draws `theta_1` and `theta_2` from the same uniform prior at the two observations. For either model, condition on the exact ordered evidence pair and report the posterior over the current rack after the second redraw. Compute a separate one-observation posterior control after the first action only.

## Frozen synthetic frame and budget

- Pools (each 10 tiles; blank is a distinct face): `A,A,B,B,C,D,E,F,G,?`; `A,A,A,B,C,C,D,E,F,G`; and `A,B,C,D,E,F,G,H,I,J`.
- Rack size 3, bag size 7, exchanges capped at 3. All distinct legal action multisets have positive probability under both types due to the lapse component.
- Use 24 episodes per pool and true persistent type (12 per type per pool); 144 episodes total. Episode seeds are **8400001-8400144**, assigned in ascending order by pool, type, replicate. Each episode draws a physical initial rack, then policy action and exact physical redraw twice using a local seeded RNG.
- No extension/replacement if any registered episode is invalid. Preserve episode outcomes and compute metrics once after all episodes.
- Per-stage hard limit: 60 seconds. No parallel model calls or external inference.

## Exact oracle and outcomes

Implement the dynamic multiset posterior using `Fraction`. Independently enumerate physical tile-instance initial rack subsets, distinct exchange choices with the registered type likelihood, and physical redraw subsets at both stages; condition on the observed action sequence and aggregate by `(theta,current_rack)`. Require exact equality of full joint posteriors for both persistent and reset-type models on all three pools and every episode's evidence pair. Require normalized mass exactly one; one-observation rack posteriors must match exactly between the two models.

Primary metric is paired episode rack-multiset Brier score: sum over the posterior's complete finite rack support of `(p(r)-1[r=r_true])^2`. Report mean Brier by pool/type and equal-weight pooled mean. Registered useful-effect gate: persistent-type Brier is lower in at least 2 of 3 pools and pooled relative Brier reduction versus reset-type is at least 5%. This is a synthetic model-specific result; no confidence interval is used to claim real-opponent calibration. Also report type posterior accuracy as descriptive only.

## Falsification and diagnosis

- Exact oracle mismatch, zero/unnormalized mass, or one-observation inequality is a correctness failure.
- If exact gates pass but the Brier threshold fails, reject the claimed predictive benefit for this frozen policy pair/pool/episode budget; do not retune policy features, lapse, or pools on these episodes.
- A fixture/policy generation error invalidates that episode; do not replace it under this frame.
- Runtime stop leaves predictive utility unadjudicated. No outcome supports a strength or production claim.

## Confounds, provenance, and reproduction

The true type is sampled from the model's own two-type prior, so this is matched synthetic evidence, not robustness against unmodeled opponents. The pass between exchanges omits board evolution to isolate hidden rack/policy state. Results cannot validate whether exchange policies in real Scrabble persist or resemble these types.

Sources: Richards & Amir (2007), [Opponent Modeling in Scrabble](https://www.ijcai.org/Proceedings/07/Papers/239.pdf); Hoang & Low (2013), [arbitrary parametric opponent model priors](https://ijcai.org/proceedings/2013/209). Only the Bayesian posterior over a persistent latent behavior parameter is transferred. No source code is copied.

Implementation references will be `mitsake/scrabble_engine/m840_latent_exchange_policy.py`, `mitsake/scripts/m840_persistent_exchange_type.py`, and a focused test module. Preregister and freeze those sources before using the episode-seed frame. Keep source/results under `ai-vault-scrabble/AI_Vault/experiments/`. No production defaults, champion, Macondo seed, or promotion changes.
