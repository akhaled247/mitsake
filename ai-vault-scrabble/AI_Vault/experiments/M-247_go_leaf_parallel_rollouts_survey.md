# M-247 survey: parallel rollout evaluation

## Finding

The confirm panel for EX-237 showed that RAVE-style rack-leave sharing did not improve strength (mean −42.2, 95% CI −86.76..+2.36). The underlying EX-182 court still reaches its 1200 ms cap on 31.17% of confirm decisions and falls back from depth-2 trials 4,512 times across 20 games. That leaves a different, untried search mechanism: evaluate independent rollout trials concurrently and use the fixed per-decision deadline to finish more of the already-authorized work.

## Source mechanism

Chaslot, Winands, and van den Herik describe leaf parallelization, root parallelization, and shared-tree parallelization for Monte Carlo tree search. Leaf parallelization evaluates multiple simulations from one search point concurrently; root parallelization runs independent searches and combines their root results. Their analysis distinguishes these approaches from shared-tree parallelism, which needs synchronization and virtual-loss handling. EX-238 borrows only independent leaf/trial execution: candidate states and rollout samples remain independent, worker totals are merged after completion, and no shared mutable tree or virtual loss is introduced.

Primary source: G. M. J. B. Chaslot, M. H. M. Winands, and H. J. van den Herik, “Parallel Monte-Carlo Tree Search,” *Computers and Games* (2008), pp. 60–71, DOI [10.1007/978-3-540-87608-3_6](https://doi.org/10.1007/978-3-540-87608-3_6). The source paper reports that the best parallelization depends on time setting and selection policy; it does not establish a Scrabble strength gain.

## Transfer and constraints

Use a fixed four-worker pool inside a single Rust depth-2 decision. Create independent candidate/trial jobs with stable per-job random streams; workers return local candidate totals and counts, which are reduced in canonical candidate/trial order. The existing wall-clock cap remains the termination condition. The serial implementation remains the default and is not changed. The experiment measures whether parallel throughput lowers cap-hit and depth-1 fallback rates while improving Macondo score; no result is inferred from throughput alone.

This is original Rust integration, not copied source. No external game data or code is included.
