# M688: public-information MCTS versus the incumbent on the Macondo ladder

**Date:** 2026-11-16  
**Primary family:** Search structure and endgame solving (substantive streak advances from 1 to 2).  
**Secondary families:** Root action support; opponent reply policy (frozen Greedy rollout).  
**Status:** Preregistered before code validation, local performance evaluation, or Macondo seed reservation.

**Amendment 01 (2026-11-16, before validation or data use):** The initial `M688PublicSearchAgent` scaffold was drafted after the M687 three-family slate but before this detailed preregistration. No test, compile, runtime measurement, game outcome, or seed was used during that drafting. Freeze the experimental hypothesis and criteria here before validation. Tier 1 fixture seeds are 6881001-6881003 only; local runtime-state source seeds are reserved separately from 6880001-6880040 after Tier 1. Neither block is a Macondo match block.

## Motivation and independent evidence

M675 found a strategy-fusion gap in a narrow two-decision exact model. M683 implemented public-observation MCTS with action statistics shared across hidden worlds and passed its tiny-world correctness gates, but its local cohort was infeasible. M686 obtained ten roots per split. M687's exact physical reference completed only 7/10 development roots under the 60s/250k/2GiB cap; the remaining exact values were discarded and heldout remained closed. The MCTS mechanism is still untested. M688 tests general match outcomes directly, so exact per-root truth is not required.

## Hypothesis and treatment

At the same maximum decision time as the incumbent, a public-information MCTS decision policy that pools second-decision action statistics across hidden tile worlds will improve Mitsake's score spread against Macondo's `SIMMING_BOT` on NWL23.

Treatment uses the frozen M683 mechanics: uniform physical hidden-world assignments from the public unseen multiset, four first-root plays ordered by static equity, one frozen GreedyAgent reply, a second root decision over all legal plays plus pass, UCB1 action selection, shared public-observation node statistics, and recommendation by pooled root action mean. Hidden opponent rack and bag order are excluded from node keys and never supplied as policy inputs. Each live decision gets at most **950 ms** of MCTS wall time and at most **96** complete two-decision simulations. The MCTS stops between simulations at its deadline and returns the best pooled-mean root move, or the first frozen root move if no simulation completes. Root generation time is included in the 950ms budget.

Control is the guarded champion `SearchAgent`: Rust default, NWL23, six candidates, four trials, rollout depth 1, legacy utility, max-score reply, exact endgame enabled at the champion threshold, and score-sacrifice guard enabled. Control has the same **1,200ms maximum decision deadline**. Candidate and control play separate games against the same pinned Macondo `macondo-simming` (`SIMMING_BOT`) NWL23 opponent. This is an exploratory champion-relative ladder result; EX-182 and its promotion criteria remain unchanged.

## Gates before external seeds

1. Verify public-state reconstruction and tile conservation; varying only hidden rack/bag assignment must not change the public root key or candidate choice under common MCTS scenario seeds. Verify every selected root move is legal.
2. On at least six local NWL23 states spanning opening, midgame, and low-bag play, measure full choose-call wall time, simulations, legal-move validity, and deadline behavior. No game-score or action-value comparison is used in this preflight. Require all calls <=1,200ms and 95th-percentile call time <=1,000ms; otherwise stop and redesign before Macondo seed reservation.
3. Freeze implementation, Macondo v0.13.8/CGB helper, NWL23 lexicon, champion settings, runner, and all artifacts before reserving external seeds.

## Match design and staged evaluation

- Pin Macondo v0.13.8, `macondo-simming` / `SIMMING_BOT`, NWL23, one CGP helper thread, and the repository's current helper timeout. Record all versions and runtime settings.
- Seat-swapped pairing: for every seed run candidate and champion each in both seats against Macondo; preserve the same initial agent racks when seats reverse. A seed cluster's arm score is the mean of its two seat-swapped spreads. Primary outcome is candidate-minus-champion paired spread per seed cluster.
- Runtime screen: two fresh seed clusters 20296418-20296419, four games/arm/cluster across seat swaps, 1,200-second combined cap. Persist only completion, integrity, per-decision times, and resource status; keep all score/spread fields sealed and do not compute arm differences. Continue only if every game is terminal and legal, no candidate decision exceeds 1,200ms, worker integrity passes, and the full screen finishes within the cap.
- Independent confirmation: conditional fresh seeds 20296420-20296439, 20 seed clusters / 80 games total, 7,200-second combined cap. No screen seed or result is pooled. Analyze only after all 20 clusters pass game integrity and runtime checks. Do not replace incomplete seeds.
- Primary metric: equal-weight mean paired spread difference across 20 seed clusters. Report 95% paired t interval and a seed-cluster bootstrap interval, every cluster, W/D/L, game runtimes, candidate simulations and decision-time distribution. Apply the current rung advancement bar unchanged: mean >= +8 spread and 95% CI lower endpoint >0. Any other outcome is inconclusive or evidence against according to the interval; one panel is not a general superiority claim across the entire Macondo ladder.
- Stop on helper panic, illegal move, incomplete game, rack/tile integrity error, or deadline failure; retire the entire active block and preserve logs. No default, champion, ladder, or EX-182 change follows without the existing promotion review and further independent opponent confirmation.

## Falsification and limits

The useful-strength hypothesis is unsupported if the independent confirmation has a nonpositive mean and its 95% upper endpoint is <=0. A positive but sub-threshold or interval-crossing result is inconclusive. If the candidate misses the 1,200ms ceiling or uses more actual decision time than registered, classify as compute-feasibility failure. Improvements against this single opponent do not prove superiority against other ladder rungs or strongest open-source systems.

M683-M687 local roots are not inputs. No Macondo seed is spent until the local correctness/runtime gates and full source freeze pass.
