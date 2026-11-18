# M712 post-disposition three-family slate

**Date:** 2026-11-17. M712 passed integrity but failed the registered 5% compute-match guard: treatment used 8.97% more full trials and 5.13% more time per decision. Its paired spread mean was -36.1 (95% t interval [-109.37,+37.17]), descriptive only. Evaluation-family streak=1; the next substantive hypothesis must be selected from a fresh slate. Do not tune M712 on its opened outcomes.

## Divergent investigations

### First-principles view

The M712 objective is a choice rule over already completed samples. If its sole change affects only the final root ranking, trial count and elapsed time should normally stay close, but the timed search may have arm-level differences from state visitation, cutoff handling, and process/runtime noise. The observed 8.97% work and 5.13% time differences require explanation before treating the outcome as a policy comparison. A fresh source audit of budget accounting is an infrastructure diagnostic, not a reason to retune M712 on its outcomes.

### Adversarial view

The negative descriptive mean is tempting to call harm, but the registered compute guard blocks that inference. Conversely, the treatment's more completed trials cannot be credited as strength: it also used more time and fewer decisions. Preserve this counterexample to the assumption that equal nominal settings guarantee equal realized compute. Future paired panels must compare work/time as registered and should inspect decision denominators and cap behavior before any score analysis.

### Cross-domain and algorithm-invention view

Risk-sensitive control uses a tail statistic of a return distribution, while online planning often allocates effort to the decision criterion actually being optimized. These ideas do not guarantee that CVaR helps a replanning Scrabble engine. M631/M712 already tested the frozen score-state-conditioned tail direction; the result leaves its strength effect unresolved. A genuinely new exploration should change another mechanism, not alter alpha, eligibility, state bands, or compute limits.

## Candidate slate

| Candidate | Primary family | Mechanism and falsifiable prediction | Evidence, information value, cost, uncertainty |
| --- | --- | --- | --- |
| **A. Scrabble transfer of pilot-adaptive shared-world sampling** | Compute allocation, sampling, and metareasoning | At equal native-call budgets, use an eight-world shared pilot and continue with common worlds only when the pilot leader/runner-up covariance is positive; predict lower heldout selection regret than unconditional paired sampling. | M636 passed synthetic gates but did not establish legal-game transfer. M637 produced zero roots before any value call. M686 later demonstrated quota collection can form fresh cohorts. M377 supports paired sequential allocation but did not test the covariance-sign gate. High information value; moderate-high implementation/rollout cost; n=8 covariance may be noisy. |
| B. Exact joint rack and policy uncertainty in late response evaluation | Belief state, rack inference, hidden-information modeling | Marginalize hidden opponent racks and a frozen behavioral policy jointly, then test held-out response regret against a rack-only posterior. | Directly targets hidden information. M705 was inconclusive, M697 missed a hard latency cap, and M708 failed high-bag runtime. High potential and severe compute/model risk. |
| C. Full-support probability-mass-preserving root action portfolio | Root candidate generation and action support | Select a small portfolio that preserves frozen action-model probability mass and move-behavior diversity; predict better heldout action coverage than current E4+S8 under the same root slots. | M570 found top-K truncation loses support; M612 fixed descriptor cells undercovered actual Macondo choices; M700 broad pools failed work matching; M689 top-K widening failed runtime. A principled probability-mass/diversity selector remains untested but risky. |

## Selection

## Prior-work audit and reselection

Before preregistration, source/history inspection found the initially preferred Search candidate too close to existing work: M683 and M694 tested public-observation MCTS; M688 tested bounded public search and failed its runtime gate. The proposed Search candidate is withdrawn before implementation or data use. M619 and M621 already tested adversarial state generation; M619 found no eligible states and M621's exact oracle hit its cap. Those are not repeated unchanged.

The next candidate is the transfer left unresolved by M636/M637. M636's pilot-adaptive paired-world allocator passed its synthetic mechanism gates, including substantial regret reduction under positive shared covariance. M637 attempted a fresh legal-state covariance diagnostic but its fixed 32-game generator produced zero eligible roots before any return evaluation. M686 later demonstrated a bounded quota-sampling generator that can form fresh cohorts. M377 supports common-world sequential allocation but did not test covariance-sign gating. This new cohort-generation evidence changes the feasibility interpretation; it does not change M636's mechanism or its thresholds. M713 will test transfer on entirely fresh roots using fixed support, preregistered paired-world budgets, and an independent held-out reference.

Select **M713: pilot-adaptive paired-world root allocation on fresh legal Scrabble states**, primary family **Compute allocation, sampling, and metareasoning** (streak 1 after M712 Evaluation). This is a continuation of an untested transfer hypothesis, not a claim that M636 improves Mitsake. Freeze fresh cohort, exact legal-state runner, action support, world coupling, work budget, variance/regret metrics, runtime caps, and development/heldout gates before value evaluation. Do not reuse M636 synthetic outcomes as Scrabble evidence or M637/M686 roots as M713 inputs. If the independent exact reference is infeasible under the frozen pilot, stop without widening caps or dropping the reference. No promotion/default/champion inference.
