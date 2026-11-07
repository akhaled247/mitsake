# EX-272 preregistration — WU-UCT parallel root allocation

**Status:** corrected replacement screen preregistered after initial screen audit and fresh seed registration, before candidate-cap correction or replacement panel.

## Hypothesis and intervention

Replace the fixed per-root candidate dispatch in the four-worker 64-trial court with a WU-UCT scheduler that chooses which root candidate receives the next parallel rollout using completed candidate means and in-flight rollout counts. Both arms truncate the `equity_score_union` candidate pool to exactly 12 roots before allocation. The scheduler first evaluates 8 samples for every candidate, then dispatches the remaining budget online. For candidate `i`, with `N_i` completed values, `O_i` in-flight jobs, and point-spread mean `Q_i`, select the available candidate maximizing:

`Q_i + 26 * sqrt(2 * ln(T + O) / (N_i + O_i))`.

Here `T` and `O` are total completed and currently in-flight jobs. `beta=26` is fixed before outcomes, based on the EX-271 raw-court per-candidate sample standard deviation (~26 points); it will not be tuned. Each of the 12 candidates has a pre-sampled queue of 128 uniform racks and residual draw orders, a minimum of 8 trials, and a maximum of 128. The total budget remains exactly 768 jobs/decision (12 candidates x 64), so the treatment reallocates a fixed compute budget. The fixed control uses the first 64 pre-sampled jobs per candidate. Both arms pre-sample all 128 jobs/candidate so Python RNG advancement and world generation work are matched. Candidate ranking and top-12 truncation are identical between arms; rack distribution, reply search, utility, objective, worker count, total job budget, deadline, and fallback behavior remain fixed.

Primary hypothesis: at matched actual search compute, the treatment improves paired seedwise spread over fixed per-candidate allocation by at least +20 points/game, while not becoming crushed and keeping decision-return p99 ≤6,100ms and >100ms-late fraction ≤1%. Screen results are discovery evidence only. Promotion remains frozen to a separately preregistered EX-182 significant-win confirm.

## Courts

**Treatment:** Rust depth 2, 12 candidates, 768 total trial jobs/decision; 8 minimum and 128 maximum per candidate; four workers; WU-UCT online selection; `equity_score_union`; max-score replies; legacy utility/transitions; spread objective; threshold-6 endgame; 5,750ms internal cap, 6,000ms total decision deadline, 250ms reserve.

**Control:** Same exact 12-root court and pre-sampled candidate world queues; fixed 64 jobs/candidate. Enable the existing four-worker parallel-rollout court with `parallel_root_policy=fixed`.

## Seeds and runtime limits

| Panel | Seed block | Limit |
|---|---:|---:|
| Initial diagnostic screen (consumed; candidate cap mismatch) | `20265856-20265860` | 5 games per arm, serial; not a valid compute comparison |
| Corrected paired treatment/control screen | `20265886-20265890` | 5 games per arm, serial; max 2h/arm |
| Corrected paired treatment/control exploration confirm | `20265891-20265910` | 20 games per arm, only if eligible; combined max 4h |
| Corrected treatment guardrail vs `macondo-hasty-cgp` | `20265911-20265915` | 5 games; conditional on eligible screen/confirm |

Corrected blocks were registered in `benchmark-seeds.md` before candidate-cap correction or replacement panel. Initial follow-up blocks `20265861-20265885` are retired unused. Any started panel consumes its block. Next fresh seed after reservations: `20265916`.

## Decision gates

- Screen crushed: treatment mean spread ≤−40 or score rate ≤0.15; no confirm follows.
- Correctness: scheduler accounting keeps `N_i + O_i` consistent, no candidate exceeds 128 or falls below 8 after the initial phase, exactly 768 jobs are assigned or deadline fallbacks are counted, stable tie breaks, legal move/state integrity, same pre-sampled pools for paired arms, panel/replay flag propagation, and native schedule fixtures.
- Compute eligibility: paired treatment/control mean actual search compute within 5%; both actual search-return p99 ≤6,100ms; >100ms-late decisions ≤1%; no legality/state failures.
- 20-game exploration confirm only after complete, non-crushed, compute-eligible screens and correctness gates. Report each mean spread and 95% CI, score rate, paired seedwise delta and 95% CI, actual search compute, per-candidate allocation histograms, in-flight scheduler metrics, completed/fallback jobs, cap-hit, deadline distribution, exact-endgame diagnostics, and replay divergence.
- A positive screen or exploration confirm cannot clear rung 13. Only a distinct frozen EX-182 significant-win confirm can promote.

## Commands

Use the EX-271 court command shape with experiment ID `EX-272-treatment-screen`, seeds `20265886-20265890`, `--games 5`, `--search-trials 64`, four-worker parallel rollouts (`--search-parallel-rollouts`), 5,750ms internal cap, 6,000ms total decision deadline, 250ms reserve, `equity_score_union`, and `--search-parallel-root-policy wu_uct`. Control uses the exact same command with `--search-parallel-root-policy fixed`, experiment ID `EX-272-control-screen`, and writes separate JSON and turn JSONL. Both root policies truncate to 12 roots and pre-sample 128 jobs per candidate; the control scheduler dispatches the first 64 per candidate. Treatment and control run serially. Confirm commands change only `--games 20`, base seed, and output/experiment names; guardrail changes opponent and registered seed block.

The initial screen attempt on `20265856-20265860` is diagnostic only: the union pool exceeded 12 roots, so treatment and control dispatched different total work. Both outcomes and the compute mismatch are documented in the results report; no confirm is eligible from that attempt. Corrected replacement screens use fresh seeds.

## Provenance

Mechanism sources: Liu et al., [“Watch the Unobserved: A Simple Approach to Parallelizing Monte Carlo Tree Search”](https://arxiv.org/abs/1810.11755), and Liu et al., [“On Effective Parallelization of Monte Carlo Tree Search”](https://arxiv.org/abs/2006.08785). Survey and transfer rationale: [M-296](M-296_unobserved_parallel_root_survey.md). No source code or data tables are copied.
