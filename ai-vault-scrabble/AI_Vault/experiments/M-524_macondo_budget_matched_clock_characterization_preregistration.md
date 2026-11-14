# M524 preregistration: Macondo matched-clock budget characterization

**Date:** 2026-11-13. **Class:** paired matchup/budget characterization; not a candidate-strength promotion test.

## Hypothesis

The recent Macondo v0.13.9 `SIMMING_BOT` panels used a 3.0-second effective decision context while Mitsake EX-182 was capped at 1.2 seconds. M523 verified that the pinned helper honors both 1.2s and 3.0s overrides (medians 1.086s and 3.072s). Hypothesis: lowering only Macondo's context to 1.2s improves Mitsake's paired spread against that same opponent policy; the size of this change quantifies the opponent-compute contribution in the current matchup.

This experiment separates opponent budget sensitivity from Mitsake algorithm changes. It will report the equal-clock Mitsake matchup, but cannot establish general superiority or promotion.

## Frozen design

- 20 paired seeds **20269648-20269667**, one game per budget arm per seed (40 total), identical seat assignment within each pair. No retries, replacements, or pooling with M500/M518/M519 or earlier cohorts.
- Both arms: frozen Rust EX-182 Mitsake settings, NWL23, depth 2, 8 trials, 12 candidates, `equity_score_union`, max-score reply, 1,200ms rollout and total decision deadline, 300ms reserve, warmed native path, same seed, same machine, one thread.
- Control opponent: Macondo v0.13.9 `SIMMING_BOT`, effective decision context 3.0s.
- Treatment opponent: same helper, data/model/seed policy and bot, effective decision context 1.2s. Only this timeout differs.
- Pin the exact `.tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe`, Macondo v0.13.9 executable/data/model, ONNX Runtime, lexicon, both runner arms, and analysis before collection. Use `MACONDO_BOT_DECISION_TIMEOUT_SEC` for the helper's internal cap and a separate 15s-per-call safety watchdog; verify helper outputs and actual decision-time distributions.
- Combined wall cap: 14,400s. Collect control and treatment sequentially, checkpointing each panel and turn trace.

## Metrics and integrity gates

Primary: paired spread difference `spread(Macondo 1.2s) - spread(Macondo 3.0s)`, mean, paired t 95% CI (df=19), and sign counts. Also report each arm's mean spread, W/D/L, Mitsake/Macondo decision-time medians/p90/maxima, truncations, helper errors, and Mitsake deadline overruns.

Paired inference requires all 40 games legal and terminal, zero helper failures/truncations, zero Mitsake deadline overruns, observed Macondo median decision time <=1.5s in the 1.2s arm and >=2.5s in the 3s arm, and all frozen hashes matching. Any failure invalidates the paired estimate; preserve artifacts and do not replace seeds. Do not adjust thresholds after outcomes.

No positive-screen continuation or promotion gate is defined: this is a budget characterization, not an algorithm treatment. No champion/default/EX-182 changes. M500 remains a separate 200-game 3-second-context characterization and is not pooled.
