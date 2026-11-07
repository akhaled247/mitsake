# EX-239 preregistration: antithetic opponent-rack pairs

## Hypothesis

The eight depth-2 trial outcomes for each root candidate are noisy under random opponent racks. Pairing four rack samples with four complementary without-replacement rack samples will induce negative dependence in tile composition while preserving each sample's uniform marginal. If paired final utilities have negative covariance, the unchanged eight-trial candidate mean will have lower sampling variance and choose stronger root plays against `macondo-simming`.

## Single primary intervention

Enable opt-in `--search-antithetic-rack-pairs`. For each candidate, generate four pairs of opponent racks. In each pair, sample rack A uniformly without replacement from the unseen pool; sample rack B uniformly from that same pool after removing A. By symmetry both rack marginals are uniform over seven-tile subsets of the original pool, while tile counts are negatively associated within a pair. For each rack independently, derive its correct residual bag and shuffle future refill tiles independently. Keep the existing eight trials and arithmetic mean. Do not share samples across candidates.

Preserve the EX-182 serial search, candidate set and pool, move/reply evaluator, transition, objective, clock policy, endgame threshold 6, score-sacrifice guard, and every other option. Do not enable EX-238 parallel workers, CRN, posterior, PUCT, RAVE, or trial adaptation. Add pair return covariance/correlation diagnostics only; do not use them to alter candidate ranking.

## Court and seed blocks

- Opponent: `macondo-simming` (rung 13)
- Court: Rust serial depth 2, 1200 ms cap, 12 candidates, eight trials, `equity_score_union`, max-score replies, legacy rollout utility/transition, uniform candidate allocation, spread objective, uniform opponent-rack prior, exact threshold 6.
- Screen: 5 games, seeds `20264356`–`20264360`.
- Confirm: 20 games on seeds `20264356`–`20264375`, only if screen is not crushed.
- Hasty diagnostic guardrail: 5 games, seeds `20264376`–`20264380`.
- Seed blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration.

## Measurements and gates

Report paired outcome covariance/correlation alongside cap-hit fraction, full depth-2 trials, depth-1 fallbacks, and mean search time. Report panel mean spread with 95% CI and score rate.

- Crushed screen: mean spread `<= -40` or score rate `<= 0.15`; no confirm promotion.
- Significant win: confirm mean spread `>= +8` and 95% CI lower `> 0`; clear rung 13 only if this is met.
- Significant loss: confirm mean `<= -8` and 95% CI upper `< 0`; continue on rung 13 with a different mechanism.
- Otherwise ambiguous; no advancement.
- Guardrail is diagnostic non-collapse only.
- No post-result changes to pairing, trial count, return estimator, or thresholds. No seed reuse.

## Quality gates and provenance

Before implementation, the EX-239 baseline gate passed: full pytest **446 passed, 1 skipped in 439.87s** (2026-10-31), using `ai-vault-scrabble/.venv`. Rebuild Rust with `maturin develop --release` and `VIRTUAL_ENV` set to that venv; add exact marginal/parity and covariance tests; run focused and full post-change pytest before panels. Do not run pytest concurrently with a Macondo strength panel.

Mechanism source: Veness, Lanctot, and Bowling, [“Variance Reduction in Monte-Carlo Tree Search,” NeurIPS 2011](https://proceedings.neurips.cc/paper/2011/file/d736bb10d83a904aefc1d6ce93dc54b8-Paper.pdf). The tile-pair sampler is an original adaptation. No source code or data tables are copied.
