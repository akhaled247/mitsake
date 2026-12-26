# Statistical acceptance checklist (Scrabble strength research)

Use before registering an experiment and again before claiming an outcome. It
supplements `CONSTRAINTS.md`, the vault experiment protocol, and
`statistical-analysis` / `experimental-design` / `statistical-power`.

## Pre-registration (before seeing outcomes)

- **Estimand and unit:** What is being estimated? Match-point rate, win/draw/loss
  probability, mean spread, score distribution, decision regret, etc. State the
  unit of analysis (game, paired cluster, decision/world) and independence.
- **Reference and conditions:** Pin exact engine names/versions/binaries, model or
  config hashes, lexicon and word list, game rules/challenge/endgame mode, opening
  protocol, hardware/worker counts, and timing method. Identical conditions across
  arms except the treatment.
- **Compute budget:** Specify per-move cap and accounting (wall/CPU/game-total),
  number of workers, and what happens on cap hits/timeouts/fallbacks. Compare
  arms at matched per-move budgets; disclose actual game-total thinking time.
- **Seeds and pairing:** Reserve a fresh seed block in `docs/plan/benchmark-seeds.md`
  before running. Record exact seed ranges, shared/common-random-number worlds,
  paired starts, player/seat swaps, and balance. Never reuse consumed/retired or
  forbidden blocks.
- **Sample size and stopping:** Justify n from effect size/variance/power or an
  explicit sequential design (e.g., SPRT/alpha-spending/group-sequential with
  prespecified boundaries). No peeking-driven optional stopping. Use small
  exploratory runs only for screening, not confirmation.
- **Primary outcome and gates:** One primary metric with direction and threshold;
  secondary metrics and cost guardrails. Define acceptance/rejection/inconclusive
  rules, including integrity/audit failure handling (usually stop, do not analyze
  outcomes, disclose).
- **Analysis plan:** Paired or cluster-aware estimator (cluster/block bootstrap,
  paired differences, hierarchical model where justified), two-sided or
  prespecified one-sided alpha, confidence level, multiplicity correction for
  multiple arms/hypotheses, missing/censored handling, and how effect sizes (MP,
  WDL, spread, Elo-equivalent where appropriate) are reported.
- **Separation:** Development/exploratory data vs confirmatory/holdout seeds.
  Freeze analysis before opening confirmation outcomes; no tuning on holdout.

## During execution

- Verify correctness first: legality, tile accounting, scoring, termination, state
  transitions, reproducibility, search invariants. Keep correctness separate from
  performance.
- Preserve raw permitted outputs, manifests, logs, and hashes. Audit clocks,
  cap compliance, legality, and outcome-independent integrity before inference.
- Stop at the first integrity failure; record it and do not infer from compromised
  outcomes.
- Watch for resource leaks, worker skew, thermal/noise drift, fallback activation,
  and benchmark overfitting; record all deviations.

## Reporting and claims

- Report absolute and relative effects with 95% CIs (or prespecified level),
  paired-cluster uncertainty, sample size, exact seeds, revisions, budgets,
  thinking-time distributions, and any missing metrics as failures.
- Distinguish verified vs source-reported vs hypothesis vs speculation.
- Do not call a candidate stronger from a few games, a heuristic score-rate proxy,
  a single opponent, or a proxy metric improvement. State uncertainty and limits
  plainly. An inconclusive result stays inconclusive.
- Preserve all negative results and closed hypotheses so future cycles do not
  repeat them without new evidence.
- Retain/promote only under the route's existing registered criteria; a new
  behavior after seeing results requires a new prospectively registered route.
