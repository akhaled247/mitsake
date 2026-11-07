# M-285 survey - Anytime SMC and the EX-259 replication case

Date: 2026-11-04. Route: EX-266 crushed screen -> EX-267 independent replication of the strongest unresolved recent discovery signal.

## Evidence carried forward

EX-259's draw-conditioned opponent-rack treatment used 128 particles and the fixed EX-222 observed-play likelihood. On its 20-game exploration confirms it averaged -12.5 (95% CI -50.18..+25.18), versus -68.0 (-106.88..-29.12) for its uniform-rack control. Treatment minus control was +55.5 (approximate Welch 95% CI -0.4..+111.4). This is a promising but uncertain discovery signal, not a rung clear. Treatment particle updates completed fully 93.4% of the time. Measured search compute averaged 7,055.7ms per decision despite the configured 6,000ms total budget; the court's timing did not enforce a hard wall on combined inference plus rollout work. EX-260 added UCB-V allocation and lost, so EX-267 will not repeat that allocator or change the likelihood, particle count, temperature, or rack proposal.

EX-266 was crushed (treatment -62.4, 95% CI -165.24..+40.44; score rate .40). Its root-policy mechanism is closed. The next attempt preserves the only unresolved positive comparative signal from EX-259 and uses a new seed block for independent replication.

## External timing research and transfer limit

Murray, Singh, and Lee, ["Anytime Monte Carlo," Data-Centric Engineering 2 (2021), e7](https://doi.org/10.1017/dce.2021.6), analyze Monte Carlo procedures whose state-dependent runtime can bias samples observed at a wall-clock cutoff. They use a multiple-chain construction to correct length bias and apply an anytime move step to distributed SMC. Their result is a warning for Mitsake: partial rack particles must not be treated as if they were an exchangeable completed posterior. Their full multiple-chain method targets MCMC/SMC synchronization and does not directly fit Mitsake's single-process observed-play rack update; EX-267 will not claim or copy its guarantee.

Related direct evidence: Doucet et al.'s particle cascade is an anytime asynchronous SMC algorithm with sequential branching and weighted particles ([NeurIPS 2014 paper](https://proceedings.neurips.cc/paper/5450-asynchronous-anytime-sequential-monte-carlo.pdf)). Its parallel asynchronous queue is a poor immediate transfer to Mitsake's Python single-process belief update and introduces a new weighting/resampling implementation risk. Defer that mechanism until its public-rack transition kernel can be validated independently.

## EX-267 package

Replicate EX-259's fixed draw-conditioned posterior against a uniform-rack control on fresh seeds. Add one integrated real-time budget wrapper: measure the total inference-plus-search interval against a hard 6,000ms deadline; subtract elapsed inference time from the remaining Rust depth-2 rollout allowance before search begins; stop rollout work when the same deadline expires. The control uses the same deadline wrapper with zero inference cost. Keep the particle count at 128, EX-222 action likelihood unchanged, existing proposal and systematic resampling unchanged, 12 candidates, 64 requested trials, spread objective, threshold 6, and the existing score-safety guard. Do not add UCB-V, bingo extensions, posterior retuning, or Gumbel selection.

The package tests whether the EX-259 relative improvement survives independent seeds when the entire decision, including inference, obeys the exploration wall-time allowance. This combines a prior promising belief mechanism with a hard real-time clock and is intentionally an exploration package. A result cannot clear rung 13.

## Gates and provenance

Seeds `20265621-20265675` were registered in [benchmark-seeds.md](../../../docs/plan/benchmark-seeds.md) before this survey's preregistration and implementation. Run treatment/control screens serially, each capped at 2h. Continue to paired 20-game exploration confirms only if both screens complete, the treatment is not crushed, at least 90% of eligible treatment updates produce 128 valid particles, and hard-deadline accounting has no overruns beyond measured timer granularity. Pair confirms within a combined 4h cap. Replay every completed game. Report each arm's mean spread and 95% CI, score rate, actual per-decision compute, deadline overruns, posterior ESS, full-update rate, cap hits, and treatment-control interval. Stop if correctness, tile conservation, legality, or deadline gates fail.

The formal promotion lane remains the frozen EX-182 court with its significant-win threshold. No source code or data tables are copied; the cited papers inform only the original timing and SMC adaptations above.
