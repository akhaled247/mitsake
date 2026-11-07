# EX-274 — parallel GADDAG lane generation

**Status:** preregistered before implementation.  
**Date:** 2026-11-05.  
**Rung:** 13 exploration only.  
**Mechanism source:** Appel and Jacobson (1988), anchor-based Scrabble move generation; Gordon (1994), GADDAG traversal. See Research Index R-43 and the M-304 survey. This is a clean parallelization across independent board lanes; no source code or word data is copied.

## Hypothesis

The Rust root generator traverses 30 board lanes serially. Running lane traversals on four workers and merging them in the original lane order will reduce root candidate-generation time while preserving the exact ordered legal-play list. Under the existing 6,000ms decision ceiling and a fixed rollout workload, the saved time may reduce depth-2 cap hits. This is a throughput/clock-efficiency hypothesis; it does not change evaluation, reply selection, candidate ranking, or rollout allocation.

## Frozen treatment and control

Both arms: Rust, NWL23 `macondo-simming`, depth 2, 6,000ms search cap, 12 candidates, 64 requested trials, `equity_score_union`, parallel depth-2 rollout workers, fixed 12×64 root policy, spread objective, uniform opponent racks, legacy transition/utility, max-score inner reply, exact endgame threshold 6, and EX-182 score-sacrifice guard. Treatment differs only by `search_parallel_root_movegen=true`; it parallelizes the initial root legal-play generation across four Rust workers and restores deterministic original lane ordering before deduplication/ranking.

Treatment and control use the same game-seed blocks and run serially. The screen block is `20265994-20265998` (five games per arm; each arm capped at two hours). Conditional exploration confirms use `20265999-20266018` (20 games per arm, combined cap four hours). Conditional treatment hasty guardrail is `20266019-20266023` (five games, two-hour cap). Do not run conditional blocks unless the screen completes, output parity passes, the treatment is not crushed, and root-generation performance improves by at least 20% without higher cap-hit fraction.

## Gates and analysis

Before panels: focused Rust equality test of the full serial/parallel move list; Rust/Python candidate-order parity on opening and midgame positions; focused bridge, CLI, and replay tests; release build. Keep automated quality floors intact.

Primary performance metric: median `root_gen_seconds` over search decisions, with treatment required to improve by at least 20%. Also report mean root-generation time, total search time per decision, cap-hit fraction, full/fallback depth-2 jobs, and actual panel wall time. Report absolute screen spreads and paired treatment-minus-control spread with a 95% t interval, score rate, W-D-L, and same-seed replay divergences. The screen does not clear a rung.

The same decision cap and requested rollout budget define the matched exploration workload. Report actual elapsed search compute for each arm. A spread comparison may be interpreted as matched-compute evidence only if mean actual search time differs by at most 5%; if the parallel treatment is faster by more than 5%, classify the panel as a speed/throughput result and do not infer a strength advantage. The conditional 20-game screen may continue only when the preregistered performance gate passes and the screen is not crushed; its spread result remains discovery evidence.

If results are incomplete, parity fails, or the performance gate fails, do not run confirms. Retire unused conditional blocks; never reuse them. Formal rung promotion remains frozen to a separately preregistered EX-182 significant-win confirm (mean at least +8 and 95% CI lower bound above 0).

## Effort and environment

Total M-304 effort cap: eight hours. Each five-game screen has a two-hour cap; the conditional paired 20-game exploration confirm has a combined four-hour cap; guardrail has a two-hour cap. Use the project venv, `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`. Do not run a Macondo panel concurrently with full pytest. Panel JSON must record the actual git revision and dirty-tree status.
