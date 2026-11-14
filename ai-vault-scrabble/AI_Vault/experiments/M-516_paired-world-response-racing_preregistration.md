# M516 preregistration: paired-world response racing

**Date:** 2026-11-13. **Class:** public-state mechanism-isolation diagnostic; no strength or promotion inference.

## Motivation and transfer

M512's leader-gap rule selected eight worlds in all 16 states. M513/M514 did not confirm fixed K4, and M515's 1,200ms decision-limit overruns invalidate paired strength inference; its treatment also used 8,344 full depth-2 trajectories versus 23,751 in control. Stop the unchanged all-trial K4 package.

H516 predicts that paired differences across common refill worlds can identify and eliminate clearly inferior reply candidates early. Start with two worlds for every candidate; use paired uncertainty to decide whether more worlds are needed, and spend later worlds only on surviving candidates. This differs from M512's leader-gap rule, which continued evaluating all candidate replies and selected K based on a raw score gap.

Transfer source: Kuchibhotla et al., "Near-Optimal Confidence Sequences for Bounded Random Variables," PMLR 139 (2021), https://proceedings.mlr.press/v139/kuchibhotla21a.html. Its best-arm procedure allocates samples by confidence-sequence radii and removes arms whose upper bound falls below another arm's lower bound; the paper assumes independent bounded samples. Scrabble's candidate replies share each sampled tile world, so compare candidates using paired per-world value differences. Treat the small-sample rule below as a diagnostic heuristic, not as a theorem-backed confidence guarantee. No source code is copied. The correlated-arm paper by Gupta, Joshi & Yagan (https://users.ece.cmu.edu/~oyagan/Journals/BestArm_Correlated.pdf) requires known conditional pseudo-reward bounds for its C-LUCB guarantee; Mitsake has no verified bounds of that kind, so that pruning rule is not imported.

## Frozen cohort and procedure

- Generate eight fresh NWL23 Greedy self-play public states with local seeds **5071320-5071327**, capture player 0 at plies 6 and 18 (16 states; states cluster by game seed). Read only the acting public view. Apply one legal root play and use the post-play state, residual bag and common root-refill worlds.
- Sample 512 worlds per state with replacement from the exact residual tile multiset. Preserve the deterministic world order for all candidates and treatments. Evaluate every legal reply candidate on all 512 worlds as the reference.
- Compare fixed K=2, K=4 and K=8 against a staged paired-world racer. The racer starts with K=2 for every candidate. At K=2 and after each added world through K=8, compute each remaining candidate's mean value and paired standard error against the current minimum-mean candidate. Eliminate a candidate only when its paired mean disadvantage exceeds **2 standard errors**. If one remains, stop; otherwise evaluate the next common world only for non-eliminated candidates. At K=8, choose the lowest paired sample mean. This fixed rule is a heuristic and makes no formal error-probability claim.
- Maintain exact candidate identity across stages. An eliminated candidate is never restored. If no candidate is eliminated, the racer reaches K=8. Record per-state worlds used, candidate-world evaluations, selected action, reference regret, agreement and elapsed time.
- Freeze Rust/Python interface, generator, analyzer, tests and local seed block before evaluation. No changes after viewing result values. 300-second hard wall cap; incomplete cohort means no pooled cohort statistic.

## Primary metrics and gates

Primary diagnostic: regret of selected reply against the 512-world minimum, clustered by source game seed. Also report top-reply agreement, worlds and candidate-world evaluations per state, runtime distribution, and comparisons with fixed K2/K4/K8.

Proceed to a separate strength-screen preregistration only if all 16 states complete, racer mean regret is at most **0.5 points**, game-cluster bootstrap 95% upper endpoint is at most **1.0 point**, top-reply agreement is at least **87.5%**, and candidate-world evaluations are at least **20% lower than fixed K8 on average**. Otherwise reject this racing rule or use the observed failure to revise the mechanism; do not reuse these states for tuning. These are discovery gates only.

Correctness gates: shared-world parity for any surviving candidate, identical candidate support, finite values, nonnegative reference regret, valid tile multiset in each world, and frozen input hashes. No competitive panel or production-default change is authorized by M516.

## Falsification and limitations

H516 is falsified for this implementation if confidence-based elimination prunes a reference-best reply often enough to miss the regret/agreement gates, or if candidate-world work does not fall by 20%. If the cohort is incomplete, classify as runtime-infeasible without strength inference. The small sample count makes the two-standard-error rule heuristic; the independent 512-world reference measures its empirical consequences but does not turn it into a formal guarantee.

The 16 states are a small mechanism-isolation cohort, not general playing-strength evidence. Any future Macondo test must use fresh external seeds, enforce actual decision budgets, and be separately preregistered. Champion, defaults, and official EX-182 court remain unchanged.

## Freeze status

Preregistration only. Do not execute the cohort until the implementation, tests/build evidence, analyzer, and freeze hashes are recorded in the implementation freeze.
