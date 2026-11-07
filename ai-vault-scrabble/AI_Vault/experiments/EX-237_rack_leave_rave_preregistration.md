# EX-237 preregistration: RAVE-style rack-leave value sharing

## Hypothesis

Depth-2 rollout values for candidates that leave the same physical rack multiset contain reusable evidence about the value of that leave. A RAVE-style blend of each candidate's direct rollout mean with the mean from sibling candidates sharing its leave will reduce early ranking noise while preserving board-specific evidence as direct trials accumulate.

## Single primary intervention

Enable the single new option `--search-depth2-rave-rack-leave`. For each candidate, derive a canonical 27-count rack-leave signature by subtracting its placed physical tiles from the current rack. Keep the existing per-candidate direct totals and counts. Pool totals and counts of other candidates with the identical leave signature. For groups with at least two candidates, compute:

`beta = n_shared / (n_direct + n_shared + 0.04 * n_direct * n_shared)`

`selection_mean = (1 - beta) * direct_mean + beta * shared_leave_mean`.

Use `selection_mean` only for the final candidate ranking. Keep the original `totals` unchanged for every allocator, adaptive trial rule, and diagnostic. A singleton leave group gets its direct mean unchanged. Do not change trials, candidate pool/ordering, rack sampler, utility, reply model, clock, or exact-endgame threshold. No PUCT, paired-world, posterior, or win-probability option is enabled.

## Correctness and quality gates

- Rust unit tests verify physical blank/letter accounting, identical-leave grouping, sibling-only aggregation, the frozen beta formula, and that singleton groups preserve direct ranking.
- Full-court path must expose the number of candidates with shared leaves, shared trial count, and mean absolute ranking adjustment for audit.
- Run the EX-237 pre-change full pytest gate, then focused Rust/Python tests, `maturin develop --release`, and full post-change pytest. Do not weaken floors or run pytest concurrently with a panel.
- Use the EX-182 Rust court against rung 13. A non-crushed screen permits the registered 20-game confirm. Replay every completed game with matching settings; panel JSON remains authoritative under divergence.

## Court and seeds

- Opponent: `macondo-simming` (rung 13)
- Court: Rust depth 2, 1200 ms cap, 12 candidates, 8 trials, `equity_score_union`, max-score replies, legacy transition, spread objective, uniform rack model and allocator, exact threshold 6.
- Screen: five games, seeds `20264306`–`20264310`.
- Confirm: twenty games on seeds `20264306`–`20264325` if the screen is not crushed.
- Diagnostic hasty guardrail: five games, seeds `20264326`–`20264330`.
- Seed blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration and before implementation.

## Gates

- Crushed screen: mean spread `<= -40` or score rate `<= 0.15`; no confirm promotion.
- Significant win: confirm mean spread `>= +8` and 95% CI lower `> 0`.
- Significant loss: confirm mean `<= -8` and 95% CI upper `< 0`; keep improving on rung 13.
- Otherwise ambiguous; do not advance. The five-game screen never clears the rung.
- Do not reuse seeds or adjust the beta coefficient after observing results.

## Provenance

Mechanism source: Sylvain Gelly and David Silver, [“Monte-Carlo Tree Search and Rapid Action Value Estimation in Computer Go,” *Artificial Intelligence* 175(11), 2011](https://doi.org/10.1016/j.artint.2011.03.007). This is an original transfer of AMAF/RAVE evidence blending to exact rack-leave equivalence classes; no source code or data tables are copied.
