# M-296 survey — parallel root allocation with unobserved samples

## Evidence motivating the next mechanism

EX-271's four-worker court completed 63,600 treatment rollout jobs and 61,820 control jobs, but treatment assigned a fixed 64 trials to every root candidate. The treatment also spent 18.9% more measured search compute than the paired raw-value control and was crushed. The fixed assignment ignores candidate values as the parallel jobs progress. Earlier MCTS-inspired root allocation policies (EX-228/229) were serial allocation variants; they did not account for currently running jobs in a shared four-worker root scheduler.

The already explored Scrabble mechanisms are extensively documented in EX-224 through EX-271 and their surveys/results: candidate counter-search, legal transitions, bingo strata/threats, clock policies, allocation, beliefs, endgame continuations, Gumbel/implicit backups, parallel leaf rollouts, and variance reduction. M-296 moves to the Go/MCTS rung for a parallel-search mechanism not yet exercised in this engine.

## Mechanism from Go and parallel MCTS

Liu et al.'s WU-UCT tracks completed visits `N_i` and initiated-but-incomplete rollouts `O_i` for each child. Before dispatch, it increments `O_i`; after completion, it decrements `O_i` and updates the observed value and `N_i`. Selection uses the unobserved counts in its UCT confidence term:

`mean_i + beta * sqrt(2 * ln(T + O) / (N_i + O_i))`.

This lets concurrently finishing workers account for information already in flight. The source describes a centralized selector/updater with parallel workers, exactly the architectural seam in the existing Rust court: Python pre-samples the racks, then four Rust workers evaluate pure trial jobs and the fixed scheduler assigns a candidate before each trial. Implementing a compact synchronized root scheduler can replace the static candidate-index schedule without changing rack sampling, reply search, candidate generation, total rollout count, or per-candidate maximum.

Primary sources:

- Liu, Chen, Yu, Zhai, Liu, and Chen, [“Watch the Unobserved: A Simple Approach to Parallelizing Monte Carlo Tree Search”](https://arxiv.org/abs/1810.11755), especially its unobserved count definition, selection equation, and master-worker lifecycle.
- Liu, Liang, Liu, Van den Broeck, and Chen, [“On Effective Parallelization of Monte Carlo Tree Search”](https://arxiv.org/abs/2006.08785), which derives conditions for parallel MCTS and identifies tracking in-flight samples as a useful design principle.

No source code or data will be copied. This survey selects dynamic parallel candidate-root allocation with WU-UCT in-flight counts as one mechanism. It is distinct from serial PUCT/UCB allocation and from EX-270/271's static parallel leaf-job schedule. The primary empirical question is whether it improves matched-compute strength over fixed 64-per-candidate allocation while respecting the same 6-second decision limit.
