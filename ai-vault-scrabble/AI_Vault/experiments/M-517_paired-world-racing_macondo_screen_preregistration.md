# M517 preregistration: paired-world racing Macondo screen

**Date:** 2026-11-13. **Class:** five-pair exploratory strength screen; not a promotion test.

## Hypothesis

M516's public-state diagnostic found that paired-world elimination preserved the 512-world selected reply on all 16 states while using 42.97% fewer candidate-world evaluations than fixed K8. H517 predicts that integrating the same two-standard-error elimination rule in full depth-2 search (`counter_search_racing`) will use the saved compute to improve general spread against Macondo `SIMMING_BOT` at a fixed decision budget versus the EX-182 score-only control.

The opt-in mode starts with two common root-refill worlds for every response candidate, eliminates a candidate if its paired mean disadvantage over the current best exceeds two paired standard errors, and evaluates later worlds only for survivors up to eight. No parameters or thresholds change from M516.

## Frozen comparison

- Control: EX-182 search with `--search-depth2-inner-eval score`.
- Treatment: identical EX-182 search with `--search-depth2-inner-eval counter_search_racing`.
- Both use NWL23, depth 2, eight trials, 12 root candidates, `equity_score_union`, max-score reply, legacy transition/utility, uniform rack model/allocation, spread objective, exact endgame threshold 6, 1,200ms rollout-depth cap and 1,200ms total decision deadline with 300ms reserve, warmed native search, completed-action salvage and root order 0.
- Opponent: pinned Macondo v0.13.9 `SIMMING_BOT`, explicit NWL23, one thread, 3,000ms context; pinned helper and data. Five common seeds **20269633-20269637**, one game per arm per seed, identical seat assignment within each pair. Ten games total, no retry/replacement/pooling; 7,200s combined cap.
- Candidate, runner, analyzer, tests, build artifacts, helper/data, preregistration and fresh seed block must be hash-frozen before collection.

## Integrity and analysis

Primary: paired treatment-minus-control spread, mean, paired t 95% CI (df=4), and pair signs. Report arm W-D-L/spread, actual Mitsake and Macondo decision times, search trial counts, cap hits, truncations and decision deadline overruns.

All 10 games must complete legally with no truncation/helper failure, and both arms must record **zero Mitsake decision-deadline overruns**. Any violation invalidates paired inference; retire the seeds and do not confirm on them. A valid screen with paired mean >0 authorizes one separately preregistered 20-pair exploration confirmation on fresh seeds; mean <=0 stops this implementation. Do not pool M517 with M513-M515 or M516 diagnostics. No significance or strength claim from this screen.

## Decision limits

The exploration screen and any confirmation are discovery evidence only. M517 cannot clear an official rung, satisfy the EX-182 promotion court, or change champion/default settings. Any adoption requires a locked package and separately registered official-court seeds under the repository promotion gate.
