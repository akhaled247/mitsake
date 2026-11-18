# M616 preregistration: empirical win/loss utility versus spread utility

**Date:** 2026-11-14. **Class:** opt-in objective comparison on the official EX-182 court; no automatic champion change.

## Family and selection

- **Primary family:** Evaluation, utility, learned value or policy models. First substantive experiment in this family after the post-M615 three-family slate.
- Slate and rationale: `M-615_post_disposition_research_slate.md`.
- No treatment code or source constants are copied or changed. M616 evaluates the existing `empirical_win_prob` objective already implemented in Mitsake.

## Hypothesis

When root candidates are compared by empirical win/draw/loss probability from the same fixed-budget depth-2 rollouts, the engine will choose moves that improve paired game outcomes against Macondo relative to ranking those same rollout returns by expected spread. The risk is that sparse rollout samples make the W/D/L estimate too noisy or that the treatment sacrifices too much spread.

## Frozen arms and court

Run 20 games per arm on fresh paired NWL23 seeds **20270533-20270552** against pinned Macondo v0.13.9 `SIMMING_BOT`:

- **A, control:** official EX-182 current `equity_score_union` root pool and spread objective.
- **B, treatment:** same root pool and search settings; set only `depth2_objective=empirical_win_prob`.

Both arms use Rust depth 2, 1,200ms rollout cap, 12 configured candidates, 8 base requested trials, max-score inner reply, legacy rollout utility and transition, uniform rack model and independent uniform trial allocation, exact-endgame threshold 6, existing score-sacrifice guard, warm native search, one Macondo helper thread, and the same 12-second helper context. No total-decision cap, reserve, cooperative-movegen override, paired trial samples, or other policy change. `empirical_win_prob` must use the existing win=1/draw=0.5/loss=0 rollout-return mapping and its existing tie-break; no formula or threshold edits.

Run A then B under the same 4-hour combined cap. No retries, replacements, pooling, or reuse of M615/M595/M596 seeds. Freeze source, extension, Macondo binaries/data, lexicon, runner, environments, and analysis inputs before launch. Both arms must have exact same seed coverage and 20 terminal games.

## Outcomes and decision rule

The **primary** is paired spread difference (d_i=B_i-A_i), two-sided paired t 95% interval with df=19. Relative-strength evidence is supported only if mean (d\ge +8) points and the lower interval endpoint is >0. An upper endpoint <0 is evidence against the objective; every other result is inconclusive.

Report per-seed paired differences, W/D/L, score rate, absolute panel spread intervals, rollout trials completed, cap hits, decision and helper timing, and all integrity failures. W/D/L and score rate are secondary descriptive results and cannot replace the frozen spread gate. Report treatment and control against the official absolute `significant_win` criterion as a court diagnostic, but do not alter that criterion. Any comparative pass licenses an adoption review only; it does not auto-promote the objective or change the champion.

## Correctness and integrity

Before collection, verify the native settings reject incompatible non-depth-2 or non-uniform modes, preserve legal candidate identities, produce finite probabilities in [0,1], and score draws at 0.5. Run the existing Rust tests covering empirical win rate and its comparison logic. Freeze and hash both arms, helper/runtime, NWL23 data, and seed ledger.

Require 20 complete terminal games per arm, identical paired seed set, zero truncations/helper failures/illegal moves/court mismatches, all frozen hashes matching, and combined wall time <=4 hours. Any integrity failure invalidates paired inference; retire the full block without retries. Do not inspect results until both arms finish and integrity passes.

## Research limits

This tests one existing objective against one pinned Macondo configuration under EX-182. It does not validate the objective against every opponent, establish a new official ladder rung, or prove the engine is generally stronger. The chosen fixed rollout budget and W/D/L estimator are part of the hypothesis. No production default, champion, or official benchmark setting changes within M616.

## Reproduction

The paired commands, executable versions, configs, and hashes will be frozen in `M-616_implementation_freeze.json` before the panel. Use the repository's official EX-182 runner and analyzer only; keep the arm difference limited to the registered objective argument.
