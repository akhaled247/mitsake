# M513 preregistration: fixed four-world information-set reply screen

**Date:** 2026-11-13. **Class:** exploratory competitive screen; not an official ladder or promotion result.

## Hypothesis and mechanism

M511 found that applying the eight-world expected-response selector across the depth-2 search produced a negative five-pair point estimate and about 4.3 times fewer full depth-2 trials than the score-only control at similar decision times. M512 v2 found that a fixed four-world reply estimate selected the same top reply as the 512-world reference on 87.5% of fresh public states, with 0.180 mean reference regret points and a 16.64ms median call versus 38.18ms at eight worlds.

H513: a fixed four-world expected-response selector will preserve most of the information-set correction while spending less time per reply decision than eight worlds, allowing more full depth-2 trials within the same 1,200ms deadline and improving paired spread versus the score-only EX-182 control against Macondo SIMMING_BOT.

## Frozen comparison

- Control: EX-182 Rust settings with `--search-depth2-inner-eval score`.
- Treatment: identical settings with opt-in `--search-depth2-inner-eval counter_search_expected4` (four shared residual-bag refill worlds per simulated root reply choice).
- Both: NWL23; depth 2; eight trials; 12 root candidates; `equity_score_union`; max-score reply; legacy transition and rollout utility; uniform rack model/allocation; spread objective; exact endgame threshold 6; 1,200ms rollout-depth cap and 1,200ms total decision deadline with 300ms reserve; warmed native search; preserve last completed legal action on exact-solver timeout; root order 0; remaining EX-182 flags unchanged.
- Opponent: Macondo v0.13.9 `SIMMING_BOT`, NWL23, `MACONDO_DEFAULT_LEXICON=NWL23`, one simulation thread, 3,000ms decision context, pinned v0.13.9 executable/data and cgo-1p2 helper; deterministic same-seed helper stream in both arms.
- Five common fresh seeds **20269588-20269592**, one game per seed per arm, same seat assignment in both arms. No retries, replacements, or pooling with M511.
- Combined wall cap 7,200 seconds. Preserve full turn traces, helper output, decision times, depth-2 trial and cap telemetry. Integrity failure retires all seeds and invalidates paired strength inference.

## Analysis and continuation rule

Primary: treatment-minus-control spread for each shared seed, mean and two-sided t 95% CI with five pairs (df=4). Report each arm's spread, W-D-L, seat, wall and decision times, completed games, cap hits, full/fallback depth-2 trials, and deadline overruns.

Proceed to a separately preregistered 20-game exploration confirmation only if all ten games complete legally, the helper does not panic/time out, no decision deadline is exceeded, and paired mean difference is positive. Otherwise stop strength testing for this implementation and diagnose. Five-game evidence is exploratory only. It cannot clear a Macondo ladder rung, satisfy the official EX-182 promotion court, authorize champion/default changes, or support a general strength claim.

## Falsifiers and interpretation limits

- A nonpositive paired mean fails the continuation rule; it does not prove every reduced-world estimator is harmful.
- If four-world treatment does not complete more full depth-2 trials at the same deadline, the proposed compute mechanism is falsified even if the observed score is positive.
- If the implementation differs from control beyond the inner reply evaluator, if any game is illegal/incomplete, or if Macondo settings differ, classify the panel as invalid and retire the seed block.
- M512's small diagnostic cohort motivates this test but is not strength evidence. The fixed-four mode remains opt-in.

## Reproduction and gates

Before collection, verify the fixed-world reference/parity test, legal full-search mode test, unsupported-court checks, release build, and implementation freeze. Run the frozen `mitsake/scripts/m513_four_world_response_screen.py`, which wraps the existing EX-043 panel and enforces the combined cap. Save separate control/treatment JSON, turn traces, logs, supervisor record, paired analysis JSON, and this results report in the AI Vault.
