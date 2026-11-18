# M647: sequential-halving allocation of opponent-rack worlds

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (new family after Root candidate support streak 2). **Class:** fresh local NWL23 decision-quality diagnostic; no competitive-strength claim.

## Hypothesis

Under a fixed budget of 96 exact one-reply evaluations across the existing E4+S8 root shortlist, staged elimination will select actions with higher independent held-out mean utility than uniform allocation of eight rack worlds to each action. Mechanism: after common early worlds, discard half the actions with lower paired sample means and spend later worlds only on survivors.

This transfers the root best-arm-identification idea from Monte Carlo game-tree search. Kaufmann and Koolen's analysis assumes stochastic payoff models and derives adaptive root identification methods; M647 uses a simple fixed-round sequential-halving adaptation. Scrabble action utilities share common rack worlds, so arm rewards are correlated and the source's guarantees are not assumed. Source: [Kaufmann & Koolen, NeurIPS 2017](https://proceedings.neurips.cc/paper_files/paper/2017/hash/a6d259bfbfa2062843ef543e21d7ec8e-Abstract.html).

## Fresh cohort and fixed decision arms

- Generate 32 local NWL23 games from seeds **64710001-64710032**, using the fixed top-eight-static-equity randomized policy. Retain the first state/game at or after ply 8 with bag >=10, seven-tile acting rack, and >=40 legal plays. Require at least 24 eligible games; if unmet, stop before sampling racks and do not replace or relax seeds.
- Save public board, acting rack, combined unseen multiset, opponent rack size, score, game/ply, and legal action identities only. No hidden opponent rack or bag order.
- Control and treatment use the same 12-action E4+S8 root candidate set. No Pareto treatment, candidate-width change, production default, or M646 data reuse.
- Before any rack-world sampling, regenerate the public legal moves and freeze the candidate identities for every selected state. The exact E4+S8 union must have 12 unique legal actions in every state; if not, stop before values and classify the fixed-budget cohort infeasible. Do not replace or filter individual states.

## Equal-budget allocation procedures

Each decision arm receives exactly 96 training action/world evaluations with shared rack worlds:

- **Uniform control:** evaluate all 12 root actions on common world IDs 0-7 (8 per action); choose maximum sample-mean utility.
- **Sequential-halving treatment:** evaluate all 12 actions on worlds 0-3; add worlds 4-5 to all 12; rank by six-world means and retain six; add worlds 6-9 to those six; rank by ten-world means and choose the best of the surviving three. Call budget: `12*4 + 12*2 + 6*4 = 96`.
- Use deterministic action-ID tie-breaking. Cache each action/world result once across procedures. Worlds 0-9 are sampled from the public unseen multiset using streams rooted at **64720001**; each opponent rack is sampled without replacement internally. Held-out rack worlds use independent streams rooted at **64730001**.
- After both policies choose, evaluate the selected control and treatment actions on the same 32 independent held-out opponent racks. Root utility is `root_score - max_opponent_static_equity` after complete legal reply enumeration. Neither policy may use held-out values for selection.

## Primary metric and gates

- Per game: held-out mean utility of the treatment-selected move minus held-out mean utility of the control-selected move. Positive favors sequential halving.
- Average equally by selected game and use 20,000 whole-game bootstrap resamples with seed **64750001**.
- Pass requires mean improvement >=1.0 point and game-cluster 95% bootstrap lower endpoint >0.
- If the interval includes zero, classify inconclusive; if its upper endpoint <=0, classify evidence against this sequential-halving schedule. No retuning on these held-out racks.
- Integrity requires exact same 12 legal actions, identical worlds for all arms/actions where scheduled, exactly 96 training evaluations/arm, independent held-out world IDs, deterministic replay, and all selected moves legal.
- A pass supports only a fresh compute-matched competitive screen preregistration. It is not match-strength evidence.

## Resource and seed controls

Reserve local state seeds **64710001-64710032**, training rack root **64720001**, held-out rack root **64730001**, and bootstrap seed **64750001**. Hard cap: **1,800 seconds** for collection, candidate generation, training/held-out reply evaluation, and analysis. If fewer than 24 games qualify, stop before oracle values. On timeout or first integrity failure, preserve partial outputs and stop; no retry, replacement, pooling, or interim analysis. Official Macondo next seed remains 20271223.
