# EX-238 preregistration: independent parallel rollout batches

## Hypothesis

Running independent depth-2 candidate/trial simulations on four Rust workers will complete more of the existing rollout workload before the frozen 1200 ms move deadline. If the current cap-hit and depth-1 fallback rates are limiting candidate comparison, the increased completed-trial throughput will improve play against `macondo-simming`.

## Single primary intervention

Enable the opt-in `--search-parallel-rollouts` flag. For each search decision, distribute independent root-candidate/trial jobs across exactly four workers. Candidate states and trial randomness are independent; each worker accumulates private sums/counts, then results are reduced in stable candidate and trial order. Search stops at the existing per-decision deadline. Preserve the baseline candidate set, eight requested trials per candidate, rollout utility, reply model, rack sampler, allocator, score-sacrifice guard, clock policy, exact threshold 6, and EX-182 court. No RAVE, posterior, PUCT, paired-world, or objective option is enabled.

The serial path remains the default. Candidate ranking and diagnostic aggregation consume the direct sample means only; this experiment contains no RAVE adjustment.

## Court and seeds

- Opponent: `macondo-simming` (rung 13)
- Court: Rust depth 2, 1200 ms cap, 12 candidates, 8 requested trials, `equity_score_union`, max-score replies, legacy transition, spread objective, uniform rack model and allocator, exact threshold 6.
- Worker count: fixed at 4; no sweep.
- Screen: 5 games, seeds `20264331`–`20264335`.
- Confirm: 20 games on seeds `20264331`–`20264350` if the screen is not crushed.
- Hasty diagnostic guardrail: 5 games, seeds `20264351`–`20264355`.
- Blocks were registered before this preregistration and implementation.

## Diagnostics and gates

Record worker jobs completed, full depth-2 trials, depth-1 fallbacks, cap-hit fraction, elapsed search time, and per-worker completed work. Report mean spread with 95% CI and score rate for every panel.

- Crushed screen: mean spread `<= -40` or score rate `<= 0.15`; no confirm promotion.
- Significant win: confirm mean spread `>= +8` and 95% CI lower `> 0`.
- Significant loss: confirm mean `<= -8` and 95% CI upper `< 0`; continue on rung 13 with a new mechanism.
- Otherwise ambiguous; do not advance.
- Guardrail is diagnostic non-collapse only.
- Never change worker count, sample policy, or thresholds after seeing strength results. Do not reuse these seeds.

## Gates and provenance

Run the full pre-change pytest gate before code, Rust correctness tests, `maturin develop --release` with `VIRTUAL_ENV` set to `ai-vault-scrabble/.venv`, focused integration tests, and the full post-change pytest gate. Do not run pytest concurrently with any panel.

Mechanism source: Chaslot, Winands, and van den Herik, [“Parallel Monte-Carlo Tree Search,” *Computers and Games* (2008)](https://doi.org/10.1007/978-3-540-87608-3_6). This is a leaf-parallel transfer to independent Scrabble rollout jobs. No source code or data tables are copied.
