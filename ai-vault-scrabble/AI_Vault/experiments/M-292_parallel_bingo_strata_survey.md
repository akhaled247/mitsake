# M-292 survey — parallel high-throughput candidate-board bingo strata

**Date:** 2026-11-04. **Route:** EX-269 was crushed on strength while its response reserve passed the timing gate. M-292 follows the post-EX-239 exploration policy: use a coherent integrated package and the expanded 6,000ms decision allowance, while keeping EX-182 promotion unchanged.

## Evidence from prior Mitsake trials

- EX-234 tested exact candidate-board-conditioned bingo/non-bingo rack strata with eight serial trials per candidate. The 20-game confirm was −29.8 (95% CI −64.50..+4.90); only 4,148 full trials were completed against 28,100 depth-1 fallbacks, cap-hit .8739, and search averaged 1,796.5ms/decision. The exact board support calculation was costly under the 1,200ms frozen court.
- EX-238 tested four-worker independent rollout batches on the frozen eight-trial court. It completed 31,798 full confirm trials, cap-hit .0043, and averaged 454.83ms/decision, but the 20-game confirm was −23.45 (95% CI −70.93..+24.03). Throughput alone did not produce a strength gain.
- EX-269 expanded the configured depth-2 workload to 64 trials/candidate under a 6,000ms outer deadline. Search averaged 5,177.9ms/decision in treatment and 5,172.3ms in control, with cap-hit fractions .769 and .754. Its reserve treatment screen was crushed; the no-reserve control was positive but inconclusive. Thus compute headroom is constrained, and the reserve should be shared infrastructure in both EX-270 arms rather than the strength intervention.

These results leave an untested interaction: can independent leaf workers make an exact board-conditioned bingo estimator usable when it receives 64 trials/candidate and a 5,750ms internal cap? EX-270 packages these together. The control shares the same worker count, trials, deadline, movegen cancellation, and response reserve, changing only rack sampling from exact candidate-board strata to uniform. This isolates the tactical estimator while keeping the available compute budget matched.

## External mechanism survey

Chaslot, Winands, and van den Herik describe leaf, root, and tree parallelization for Monte Carlo tree search. Their leaf method evaluates independent simulations in parallel and reduces results after the batch; unlike shared-tree parallelism it avoids concurrent tree mutation. The paper warns that time setting and variable simulation duration affect the best choice. EX-238 adapted independent root/trial work to Mitsake already, so M-292 does not repeat parallelization alone; it applies that execution strategy to a different, board-conditioned sampling workload.

Primary source: G. M. J.-B. Chaslot, M. H. M. Winands, and H. J. van den Herik, [“Parallel Monte-Carlo Tree Search,” *Computers and Games* (2008)](https://doi.org/10.1007/978-3-540-87608-3_6). The authors’ [paper copy](https://dke.maastrichtuniversity.nl/m.winands/documents/multithreadedMCTS2.pdf) distinguishes independent leaf simulation from shared-tree synchronization.

For the Scrabble side, González Romero, Alquézar, and Ramírez Flores describe board-conditioned bingo feasibility in [*Heuri: a Scrabble Playing Engine Using a Probability-Based Heuristic*, ICGA Journal 44(4), 2022](https://upcommons.upc.edu/entities/publication/376d1660-562e-42bb-90ba-c45757b3bad3). EX-234 previously adapted exact legal bingo rack classes and hypergeometric mass. Its result motivates pairing that estimator with higher throughput and a larger estimator sample, not copying Heuri source or data.

No source code or data tables are copied. Both mechanisms have local implementations; EX-270 tests their untried interaction under the owner-approved exploration settings.

## Transfer, risks, and package choice

Use one integrated treatment: exact candidate-board bingo/non-bingo rack strata, 32 samples from each class per candidate, exact hypergeometric class weights, and four-worker independent trial batches with stable candidate/trial reductions. Keep the trial payoff, root candidate set, reply evaluation, legal transition model, and endgame threshold unchanged. Generalize the current eight-trial stratifier and parallel-worker court validation to accept 64 trials, and verify the treatment estimator against exhaustive small-bag expectations. The control uses the same 64 trials, four workers, 5,750ms internal cap, cooperative movegen and 250ms response reserve, but uniform opponent-rack draws.

Primary risks are under-support for rare bingo classes, serial board-classification overhead erasing the parallel gain, four-worker contention under the strict return deadline, and increased trial count providing more precise estimates of a biased legacy rollout. Use complete treatment/control compute and fallback telemetry to reject a strength interpretation when work is not matched. A five-game screen never clears a rung.
