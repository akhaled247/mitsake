# M590 preregistration: E4+S8 equal-clock exploratory screen

**Date:** 2026-11-13. **Class:** small exploratory playing-strength screen; no promotion or confirmation claim.

## Hypothesis

M588 found a material Macondo action-coverage gain for E4+S8 over E4+S4, and M589 implemented the corresponding <=12-root candidate pool. The new pool may improve Mitsake's competitive decisions by retaining high-equity roots while adding high-score alternatives. The current E12+S12 union remains the control.

## Procedure and fair budget

- Run two five-game NWL23 panels against the same pinned Macondo v0.13.9 `SIMMING_BOT`, using the same seeds 20270178–20270182 in both arms, same deterministic helper seed, one thread, 24-second Macondo cap, and otherwise identical EX-182 settings.
- Control: current `equity_score_union` (top12 equity union top12 score). Treatment: new `equity4_score8`.
- Both arms use eight trials, depth 2, 1,200 ms rollout/decision cap, 400 ms decision reserve, cooperative movegen deadline enabled, exact-endgame settings unchanged, and warmup. Thus per-decision wall-clock limits match; report actual completed work and decision times rather than claiming equal trial counts.
- No retries/replacements. Require five terminal legal games per arm, zero helper failures/truncations/illegal actions/1200ms Mitsake overruns, exact seed coverage, and frozen hashes. Retire both arms' seed block on any integrity failure; compute no spread or strength comparison if either arm fails.

## Measurements and interpretation

Report paired per-seed score spread, paired mean difference (treatment minus control), win/draw/loss counts, score rate, completed depth-2 trials, candidate counts, and per-decision timing. Do not run a significance test or call this a strength improvement: five pairs are a screening sample only. A strongly harmful or integrity-failing screen may reject the package; otherwise a separate 20-game or larger confirmatory experiment is required.

## Limits

The treatment intentionally changes root composition and may change completed work within the same time cap. The screen tests the package under equal wall-clock decision budgets, not equal requested trial counts. No production default, champion, rung, or EX-182 advancement changes.

## Reproduction

Freeze exact paired commands, source/extension/helper/data hashes, and both panel outputs before launch. Use the M588/M589 code with only candidate-pool value and arm-specific experiment/output labels changed between arms.
