# M837 three-family slate after M836 protocol stop

**Date:** 2026-11-22. M836 produced an unfrozen synthetic output and is non-adjudicative; its variation by generator is retained only as a question prompt. Do not repeat its five configurations or policies unchanged.

| Candidate | Primary family | Evidence and smallest test | Potential, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Latent mixture of exchange behavior types** | Opponent action/reply policy | M565's play choice model predicted observed moves, while M602 showed that this likelihood did not transfer to hypothetical search replies. M836's unfrozen exploratory rows varied under rack-dependent exchange rules. Build an explicit mixture over exchange policies and test held-out rack prediction on fresh observed exchanges. | Could improve belief updates, but needs new opponent data and a well-calibrated type prior; medium cost, high model risk. M835 remains exact but prior-specific. |
| **B. Tail-risk root support from hidden-rack reply distributions (selected)** | Root candidate generation and action support | M819 found two of eight cached endgame reference choices outside top-12; M821 width24 added one matched action (6/8 to 7/8) but cost 1.256x geometric CPU. M830's score/leave/exposure Pareto support changed no selected action on six roots. Test a materially different support descriptor: worst-tail opponent reply score across common hidden-rack worlds, not static exposure. First measure whether it adds unique defensive candidates and lowers held-out depth-two action regret at equal candidate width/calls. | Directly attacks candidate truncation before the evaluator can rescue an omitted move. Moderate native work on fresh low-branching roots; risk that tail reply score is a noisy or redundant proxy and narrows productive high-mean actions. No match-strength inference. |
| C. Perfect-recall hidden-history subgame solving | Search structure and endgame solving | M742's exact sequence-form prototype passed synthetic strategy-fusion checks, but the Scrabble adapter exceeded its 20s parent cap before producing a result. A new architecture would need to isolate construction cost from solve cost on a new public fixture. | High potential to address hidden-information strategy fusion; high complexity and previously failed feasibility. |

## Selection

Select B as the next mechanism. It changes what action information enters the root support rather than revising M835's rack prior, and is directly motivated by observed support omissions. The first registered test should use fresh local roots in a bounded low-branching stratum and equal-width/equal-value-call controls. Keep the exact M736 evaluator, use common training worlds and independent held-out worlds, and report support overlap, tail estimates, selected-action held-out values, regret, runtime, and tile/legal invariants. If the candidate descriptor does not add unique defensive actions or does not lower held-out regret, reject it before any game panel.

## External mechanism transfer

- Chow et al., *Risk-Sensitive and Robust Decision-Making: A CVaR Optimization Approach* (NeurIPS 2015), show how CVaR can encode sensitivity to adverse returns and model uncertainty in MDPs. Transfer only the lower-tail statistic as a candidate-support descriptor; this experiment will not claim dynamic CVaR optimality or use CVaR as the game utility: <https://papers.neurips.cc/paper_files/paper/2015/file/64223ccf70bbb65a3a4aceac37e21016-Paper.pdf>.
- Brown & Sandholm, *Opponent Modeling in Scrabble* (IJCAI 2007), explicitly studies unseen-rack knowledge as input to Scrabble decisions. This supports testing rack-conditioned candidate support, but not the proposed tail statistic itself: <https://ijcai.org/proceedings/2007/239>.

No Macondo calls, competitive seeds, cloud NWL23 transfer, champion/default changes, or reuse of M819/M821/M830 position data are authorized by this slate.
