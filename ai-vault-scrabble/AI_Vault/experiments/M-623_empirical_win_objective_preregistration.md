# M623 preregistration: clean replication of empirical W/D/L objective

**Status:** preregistered before runner implementation, freeze, or outcomes. **Primary family:** Evaluation, utility, learned value or policy models. This is an independent replication of M616's still-unresolved registered hypothesis; M616 outcomes remain exploratory due to early A-output exposure. **Secondary family:** measurement/protocol infrastructure only.

## Hypothesis

Using empirical win/draw/loss frequencies from fixed-budget depth-2 rollouts to rank root candidates will improve paired game outcomes against Macondo relative to ranking the same rollout returns by expected spread. The treatment is the existing `empirical_win_prob` objective; this experiment adds no new formula or threshold.

## Arms and court

Run 20 games per arm on fresh paired NWL23 seeds **20270553–20270572** against the same pinned Macondo v0.13.9 `SIMMING_BOT` court as M616.

- A control: official EX-182 `equity_score_union` root pool and spread objective.
- B treatment: same pool/search settings with only `depth2_objective=empirical_win_prob`.
- Both: Rust depth 2; 1,200ms rollout cap; 12 candidates; 8 base requested trials; max-score replies; legacy rollout utility/transition; uniform rack model and independent uniform allocation; exact-endgame threshold 6; existing score-sacrifice guard; warm native search; one Macondo helper thread and 12-second helper context; no total-decision cap, reserve, cooperative-movegen override, or paired trial samples.
- Use the unchanged empirical mapping (win=1, draw=0.5, loss=0) and existing tie-break. Do not edit treatment code, formula, scoring rule, thresholds, or opponent.

## Primary endpoint and decision rule

Primary: paired spread difference `d_i = B_i - A_i`; two-sided paired t 95% interval with df=19. Relative improvement is supported only if mean difference is at least +8 points and the lower interval endpoint is above zero. An upper endpoint below zero is evidence against this objective; all other outcomes are inconclusive. W/D/L, score rate, absolute EX-182 spread intervals, rollout work, and timing are secondary and cannot replace the primary gate. Any comparative pass licenses adoption review only, not automatic default/champion promotion.

## Integrity and blinding

Require 20 terminal games per arm, identical paired seed coverage, zero truncations/helper failures/illegal moves/court mismatches, matching frozen hashes, and combined panel wall <=4 hours. No replacements, retries, pooling, or M616 seed reuse. The new collector must redirect each panel subprocess stdout/stderr to arm-specific log files and emit no arm results, scores, or game summaries until both arms complete. It may publish only stage and exit status in real time. The analyzer must require a completed two-arm manifest and verify all frozen hashes before opening either outcome file. If integrity or output isolation fails, retire the entire block without paired inference.

## Falsification and scope

If integrity passes and the upper paired interval endpoint is below zero, the registered objective is disfavored on this court. If the interval overlaps zero or the +8 mean criterion is missed, the result is inconclusive and no tuning on these seeds is allowed. This tests one objective against one pinned opponent, not general superiority across opponents. No default/champion/benchmark change is authorized.

## Provenance

M616 preregistration and result are the source for the unchanged arms, court, endpoint, and gate. M616's raw arithmetic is not treated as confirmation because output isolation failed. M623 uses fresh seeds and a corrected capture protocol. Freeze source, release extension, Macondo/helper/data, runner/analyzer, runtime, environment, and benchmark seed ledger before launch.
