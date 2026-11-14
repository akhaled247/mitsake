# M602 preregistration: full-support equity-softmax reply screen

**Date:** 2026-11-14. **Class:** opt-in mechanism and harmfulness screen; no strength inference.

## Hypothesis

The depth-2 engine's current opponent response is a deterministic maximum-score play. More samples under this one response model did not establish relative strength (M601). Independent action-choice evidence supports a leave-aware policy model: on M565, `softmax(static_equity/4)` improved Macondo SIMMING_BOT play log-likelihood over `softmax(score/8)` by +0.483 nats/play (game-cluster 95% CI [+0.301,+0.655]). M570 found top-K compression loses substantial tail support (K=4 covered 44.9% and K=32 covered 77.1% of observed actions). Test whether sampling from the **full legal-play set** under the fixed T4 model changes depth-2 root values safely and feasibly.

The treatment is conditional on the opponent choosing a play. It does not model exchange choice when plays exist. If no legal play exists, preserve the current pass/no-reply behavior. No action is dropped by top-K truncation.

## Frozen design

Use five fresh paired NWL23 seeds **20270328 through 20270332** against pinned Macondo v0.13.9 `SIMMING_BOT`, 24-second helper timeout and one thread.

1. Control: current `equity_score_union` roots/order and `reply_eval=max_score`.
2. Treatment: identical root policy and all EX-182 settings; at the opponent reply ply, generate all legal plays, compute static equity for every play, and sample one with numerically stable probability proportional to `exp(equity/4)` using the trial RNG. No top-K support truncation.

Both arms use Rust depth 2, 1200ms rollout cap, 12 configured candidates, eight base trials, score inner evaluation, legacy transition/utility, uniform rack model/allocation, spread objective, exact-endgame threshold 6, and the existing score-sacrifice guard. No total-decision deadline, reserve, cooperative-movegen override, or other policy change. Run arms sequentially; no retries/replacements; two-hour combined cap.

## Correctness and integrity gates

Before collection, test stable softmax normalization under large positive/negative utilities; prove every generated legal play has nonzero representable support and no K truncation; confirm sampled replies are legal and their scores/board transitions match; confirm no-play fallback; and verify Python/native deterministic seeded behavior within documented tolerances. Record per-trial full legal-play count and sampled reply identity in test diagnostics; production telemetry need not expand unless required by existing format. Rebuild the release extension and freeze source, extension, helper, model, lexicon, data, preregistration, and seed-ledger snapshot.

After collection require 5/5 terminal games per arm on the exact shared seeds, zero truncations/helper/log/illegal/court failures, and all frozen hashes matched. Withhold spread/WDL until integrity passes.

## Mechanism and harmfulness decision

The functional mechanism gate is exact full-support sampling in Python/Rust tests and zero candidate truncation. Report full trials/decision, rollout and native call time, full-decision wall, exact-endgame work, and legal-play-count distribution. The runtime feasibility gate passes only if the full integrity protocol passes within two hours; a cap-hit alone is not a failure because EX-182 has no total-decision deadline.

Five-pair outcomes are descriptive. Stop this reply-policy branch as obviously harmful only if treatment loses all five paired games and paired mean is <= -40 spread. Otherwise consider a fresh 20-pair relative confirmation only after reviewing the mechanism and timing evidence. Do not infer strength, pool with M601, or change defaults/champion.

## Provenance and reproduction

The fixed T4 model and M565 results are archived in `M-565_softmax_reply_policy_confirmation_results.md`; the full-support motivation and top-K coverage limits are in `M-570_topk_equity_reply_mass_results.md`. Quackle's documented simulation also samples an opponent rack and applies static position evaluation to the opponent reply, providing a conventional Scrabble-engine comparison point: https://people.csail.mit.edu/jasonkb/quackle/doc/how_quackle_plays_scrabble.html. Mitsake's proposed policy is independently derived from its measured Macondo action likelihood; no Quackle source is copied.

Run only with the frozen M602 runner/implementation manifest after focused correctness tests and release rebuild pass. Analyze game outcomes only after the integrity audit.
