# M631 preregistration: corrected-runtime margin-tail utility screen

**Date:** 2026-11-14. **Status:** preregistered before implementation, reservation, and collection. **Primary family:** Evaluation, utility, learned value/policy. **Family streak:** 2, including the M630 feasibility-failed screen. **Selection:** `M-631_reselection_after_M630_feasibility.md`.

## Hypothesis and scope

M631 repeats the unadjudicated M630 score-margin-conditioned tail-utility comparison under the recent 12-second Macondo helper context. When the normalized public score margin is at least +1, select by empirical lower-quartile CVaR; at most -1, select by empirical upper-quartile CVaR; otherwise select by mean spread. The frozen scale remains `sigma=max(12,18+8*sqrt(unseen))` with `z=(initial_spread-8)/sigma`. Tail alpha is .25, eligibility requires 16 complete samples, and fewer than two eligible candidates falls back to mean spread. The score-sacrifice guard, tie-breaks, source mechanism, and all formula constants remain as M630.

The claim is only that this state-conditioned root utility may improve competitive spread against pinned Macondo on the registered exploratory court. M630 had no strength result. M631 does not clear the official EX-182 ladder or authorize any default/champion change.

## Frozen court and changed protocol field

Both arms use Rust, NWL23, pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread, depth 2, 6,000ms rollout cap per decision, 12 candidates, 64 requested trials, `equity_score_union`, uniform opponent racks, max-score replies, legacy transition/utility, exact-endgame threshold 6, and the same score-sacrifice guard. Control is `spread`; treatment is `margin_cvar25`.

Set `MACONDO_CGP_BOT_TIMEOUT_SIM=12` seconds, matching the recent M626/M629 court. This supersedes M630's 1,200-second setting only for this fresh M631 block. No other source, runtime, opponent, search, statistical, activation, compute-match, or strength criterion changes. Run both arms sequentially with outcomes withheld until both complete and integrity passes.

## Seeds and budgets

- Screen: five paired fresh NWL23 seeds **20270788-20270792**, five games per arm, 7,200-second combined cap.
- Conditional exploration confirmation: ten fresh paired seeds **20270793-20270802**, ten games per arm, 14,400-second combined cap, only if all frozen screen gates pass.
- M630 seeds 20270773-20270777 are retired after the incomplete screen. Conditional M630 seeds 20270778-20270787 are retired unused. No replacement, reuse, retry, pooling, or tuning on those blocks.

Freeze source, runtime, opponent, data, seed list, collector, analyzer, and exact 12-second helper environment before collection. A timeout, incomplete panel, integrity failure, helper failure, or court mismatch retires the entire launched M631 block without inference or replacement. The collector must preserve partial outputs and stop all spawned processes at the cap.

## Endpoints and gates

For each paired seed, `d_i=treatment spread-control spread`. Screen remains descriptive and continues only if all gates pass: treatment mean spread > -40, score rate > .15, tail chooser active on at least 50% of clear lead/deficit decisions, and treatment/control mean completed trials per decision and mean Mitsake search time differ by no more than 5%. A screen feasibility or integrity failure does not support or falsify the playing-strength hypothesis.

For a complete screen, use the M630 preregistered paired t 95% interval and continuation criteria unchanged. Conditional confirmation requires paired mean >= +8 and lower two-sided 95% endpoint > 0; upper endpoint < 0 is evidence against the treatment on this court, otherwise inconclusive. Report W-D-L, score rate, spread, activation, fallbacks, trial counts, decision time, and compute matching. No threshold changes after any M631 outcome is viewed.

## Execution and promotion

Use versioned `m631_freeze_screen.py`, `m631_collect_screen.py`, and `m631_analyze_screen.py`. Collector output must be isolated under `M-631_*`; it prints only arm-start/status events before both arms finish. Analyze only when the complete manifest, frozen hashes, five paired seeds, terminal turn coverage, and court parity pass. No M630 partial outcome may be opened to tune M631. Reproduction commands and final hashes are recorded at disposition. EX-182 promotion and champion defaults remain unchanged.
