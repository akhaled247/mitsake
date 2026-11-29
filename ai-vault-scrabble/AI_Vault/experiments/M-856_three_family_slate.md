# M856 three-family research slate after M855

**Date:** 2026-11-22. M855's short Greedy rollout found no future information-set merges across 128 worlds. Search is the latest substantive family and has a two-experiment consecutive streak (M853/M855; M854 was a protocol repair). The next substantive hypothesis must leave Search. No data, seeds, source changes, or implementation are authorized by this selection slate.

## Independent sequential investigations

### A. First-principles theorist

Expected spread treats a 100-point win and a 1-point win identically in rank utility, while its distribution can hide a substantial lower tail. A risk-sensitive utility may preserve average spread while avoiding catastrophic outcomes, especially in score states where a single opponent bingo reverses the game. The core unresolved question is whether tail-sensitive decision ranking reveals useful strategic distinctions or merely pays variance-estimation cost.

### B. Adversarial critic

M780's empirical W/D/L objective did not establish a strength gain, M849 produced no objective values, and Quackle's score/remaining-tile win-probability table is calibrated from Quackle self-play. Those results rule out claiming that changing objective alone helps. CVaR on spread is materially different from binary win/loss utility, but a fixed lower-tail objective can overprotect a lead, sacrifice mean spread, and be noisy when only a few samples populate the tail. Any first study must use exact finite distributions, a fixed tail fraction, and both winning and losing score contexts; it cannot justify an engine change.

### C. Cross-domain researcher

Risk-sensitive planning literature defines lower-tail CVaR as the mean of the worst fraction of returns and gives the Rockafellar-Uryasev variational form, which is directly computable on finite samples. The transferable mechanism is a distributional action objective, not a learned policy or an assumed Scrabble advantage. A small finite-outcome oracle can test implementation and counterexamples without fitting a risk parameter.

### D. Algorithm inventor

Candidate A: score-position-conditioned lower-tail CVaR over paired, equal-compute continuation outcomes, with a fixed preregistered tail fraction and the existing expected-spread objective as the comparator. Candidate B: joint rack/style belief update from observed choices, which has high theoretical upside but overlaps M697 and is weakened by M696/M840 evidence. Candidate C: quality-diversity discovery of high-regret public roots, which can expose current decision failures but has substantial prior work (M733/M738/M748) and risks selecting artifacts.

### E. Experimental scientist

Candidate A can first be falsified using hand-constructed finite outcome distributions with exact CVaR and mean-spread oracles, including a lead-protection counterexample, a trailing-state counterexample, ties, duplicate outcomes, and fractional tail mass. The mechanism gate should require exact agreement with the independent oracle and demonstrate at least one preregistered action-rank reversal for the causal reason (lower tail), while rejecting an irrelevant common shift. A pass only permits a fresh local position diagnostic with paired worlds and equal compute; it is not strength evidence. If no ranking reversal occurs on the frozen discriminating cases, or the result depends on a tail-fraction sweep, reject the candidate.

### F. Performance engineer

Finite-sample CVaR can be computed by sorting outcome vectors once per action or by the variational threshold form. For the seed-free Tier-1 test, cost is negligible. A later Scrabble transfer must reuse identical scenarios for each candidate, record full outcome vectors and sampling cost, avoid repeated refits, and compare action selection under a fixed rollout budget. No native integration or benchmark seed should be used at Tier 1.

## Candidate comparison

| Candidate | Primary family | Evidence and expected information | Potential strength impact | Cost and uncertainty |
|---|---|---|---|---|
| **A. Fixed-tail CVaR of continuation spread** | Evaluation, utility, and learned value or policy models | M780's W/D/L comparison was inconclusive; M849 had no values. Exact finite distributions distinguish tail risk from mean and binary utility without the expensive endgame solver. | Medium: could avoid rare catastrophic replies while preserving spread-oriented play. | Low Tier-1 cost; high transfer uncertainty and risk of sacrificing mean spread. |
| **B. Joint rack/style posterior from observed choices** | Belief state, rack inference, and hidden-information modeling | M696 found profile transfer inconsistent; M697 and M840 already cover closely related joint latent style/rack mechanisms. | High if action observations identify both rack and opponent style. | Moderate/high and substantial duplication risk; not selected absent a distinct new likelihood mechanism. |
| **C. Quality-diversity search for high-regret public roots** | Root candidate generation and action support | Prior M733/M738/M748 work shows regret enrichment is possible but exposed matching, support, and selection-bias problems. | Medium/high as a way to find systematic current-agent errors. | Moderate/high; archive coverage and held-out generalization are unresolved. |

## Selection

Select **A for M857 Tier 1**, primary family **Evaluation, utility, and learned value or policy models**. It is the most discriminating low-cost experiment available after the Search-family feasibility result: exact finite-outcome oracles can determine whether lower-tail risk produces the intended action change and can expose obvious lead/trail pathologies before any real game positions are collected. M857 must freeze one tail fraction and outcome fixtures before implementation; no parameter sweep, training, real positions, competitive matches, source integration, or production-default change. A Tier-1 pass only authorizes a separately preregistered fresh local mechanism-transfer study with equal scenarios and an explicit mean-spread guard.

## External research and provenance

- Wang, Kallus & Sun, “Near-Minimax-Optimal Risk-Sensitive Reinforcement Learning with CVaR,” ICML/PMLR 2023, https://proceedings.mlr.press/v202/wang23m.html. Mechanism: lower-tail return objective and finite-sample risk-sensitive planning; assumes a defined return distribution and risk tolerance. Transfer: exact discrete CVaR calculation on action outcome vectors. Original evaluation is RL, not Scrabble. No code or data copied.
- Rockafellar-Uryasev CVaR formulation is summarized and applied in the cited PMLR paper: optimize the threshold expression `z - E[(z-X)+]/tau` for lower-tail reward CVaR. The M857 independent oracle must compute the discrete tail directly rather than share implementation logic with the candidate.
- Quackle, “How Quackle Plays Scrabble,” https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html. Mechanism: averages a self-play-calibrated win-probability lookup indexed by score difference and remaining tiles over simulated futures. Transfer caution: it does not validate CVaR; its calibration distribution and utility differ. No data or code copied.
- Existing Scrabble evidence audited: M780 empirical win/loss objective; M849 exact objective study invalidated before values; M696/M697 style/rack modeling; M733/M738/M748 regret-directed root discovery. These are selection evidence only and their data are not reused.

## Frozen scope

M857 is a seed-free, synthetic correctness/mechanism test only. Any later experiment must use a new preregistration and source freeze. No Macondo, NWL23 game data, official seeds, cloud, champion, benchmark criteria, or production defaults are changed by this slate.
