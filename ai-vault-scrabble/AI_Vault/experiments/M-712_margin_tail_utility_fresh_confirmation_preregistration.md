# M712 preregistration: fresh confirmation of margin-conditioned tail utility

**Date:** 2026-11-17. **Primary family:** Evaluation, utility, and learned value/policy models (streak 1 after Search=2). **Class:** fresh paired exploratory strength confirmation of an unchanged, screen-qualified mechanism. No automatic promotion/default/champion change.

## Lineage and authorization

M631's five-pair screen passed every registered continuation gate. Its paired treatment-minus-control spread was +17.6, with a wide 95% interval [-158.43,+193.63]; this was descriptive only. The conditional 10-pair confirmation never reached gameplay: it failed before the first game because the frozen global Python launcher imported an incompatible `scrabble_native` extension. The entire old confirmation block, 20270793-20270802, is retired and forbidden. The virtual environment was subsequently rebuilt and independently exposes the required extension APIs.

M712 tests the same frozen mechanism on an entirely fresh paired block. This is a fresh confirmation, not a retry or replacement of the retired seeds. It preserves M630/M631's objective, court, statistical rule, compute-match guard, and interpretation. It uses no M631 screen outcomes for fitting or threshold selection; the screen only authorizes the already registered conditional stage. M616's separate empirical W/D/L objective is not pooled or reused.

## Hypothesis and frozen treatment

When the public initial score margin indicates a clear lead, root selection by empirical lower-quartile CVaR can protect the lead; when clearly behind, upper-quartile CVaR can retain favorable outcomes; near parity, retain mean-spread selection. The unchanged frozen state rule is:

1. `unseen = bag_count + opponent_rack_size`.
2. `sigma = max(12, 18 + 8 * sqrt(unseen))`.
3. `z = (initial_spread - 8) / sigma`.
4. If `z >= +1`, rank by lower-tail CVaR at alpha 0.25; if `z <= -1`, rank by upper-tail CVaR at alpha 0.25; otherwise rank by mean spread.
5. Tail estimates require 16 complete samples per candidate; if fewer than two candidates qualify, fall back to mean spread. Preserve the existing score-sacrifice guard, tie-breaking, and incomplete-trial behavior.

Control is the current spread-mean root objective. Treatment changes only the objective. No new learning, rollout, candidate support, rack model, or parameter fitting is permitted.

## Frozen court and compute

Use Rust, NWL23, pinned Macondo v0.13.9 `SIMMING_BOT`, one helper thread, depth 2, 6,000ms rollout cap per decision, 12 candidates, 64 requested trials, `equity_score_union`, uniform opponent racks, max-score replies, legacy transition/utility, exact-endgame threshold 6, and the existing score-sacrifice guard. Set `MACONDO_CGP_BOT_TIMEOUT_SIM=12`. Run spread control then treatment under one shared 14,400-second deadline; retain separate arm outputs and expose neither until both complete and integrity passes. The order is fixed as registered. Do not change the official EX-182 court or infer an official rung result.

## Fresh seeds and resource rules

Proposed paired seeds are **20296618-20296627**, 10 games per arm, subject to forbidden-seed validation and a source/runtime freeze before reservation. Combined hard wall cap is 14,400 seconds. If a process fails, times out, truncates, mismatches the court, or violates integrity, stop, preserve partial artifacts, retire the full launched block, and make no replacement run under M712.

The old 20270793-20270802 M631 block remains retired. M630 seeds, M631 screen seeds 20270788-20270792, and any prior M616 games are not reused as outcome rows, controls, or training data.

## Primary endpoint and decision criteria

For each seed, `d_i = treatment spread - control spread`. Require all ten paired games in both arms to complete with valid replay/integrity. Compute the paired mean and two-sided paired t 95% interval with df=9. The unchanged M631 advancement rule requires paired mean >= +8 and lower endpoint > 0. Upper endpoint < 0 is evidence against this treatment on this court; all other outcomes are inconclusive. In every disposition, report W/D/L, score rate, spread, tail activation/fallback, full trials, cap hits, decision time, and relative compute.

Compute match requires both completed full trials per decision and mean Mitsake search milliseconds to differ by no more than 5%. A mismatch makes the strength comparison inconclusive regardless of score. No favorable secondary measure may replace the primary endpoint.

## Tier 1 runtime/correctness gate

Before reserving/invoking seeds, run focused objective parity tests and prove the selected interpreter resolves `sys.executable` inside `mitsake/.venv`. Import `scrabble_native` from that interpreter and assert exports `last_depth2_root_movegen_ms` and `last_depth2_cvar_diagnostics` exist. Freeze the executable path, loaded extension path/hash, binaries, court configuration, relevant source, preregistration, seed validation, and venv package/runtime information. The collector must invoke that exact `sys.executable`, check the extension exports in its own process, refuse existing output, isolate arm files, enforce the parent deadline, kill the full process tree on timeout, and avoid printing arm outcome summaries before both arms finish.

If any Tier 1/preflight item fails, do not invoke seeds. Correct only the runtime/protocol mechanism under a versioned amendment and new source freeze; keep the objective and registered acceptance criteria unchanged.

## External mechanism and limits

The CVaR objective follows the same bounded-distribution motivation in Chow et al., [*Risk-Sensitive and Robust Decision-Making: a CVaR Optimization Approach*](https://proceedings.neurips.cc/paper/2015/hash/64223ccf70bbb65a3a4aceac37e21016-Abstract.html). Their guarantees assume a defined return distribution and risk-sensitive control problem. Mitsake uses a finite, truncated, state-dependent rollout sample and replans every turn, so the paper does not establish optimality or transfer strength. The smallest executable claim is the paired fresh-panel test above; no external code/data is copied.

## Reproduction boundary

Collection and analysis are one-shot. Exact commands and hashes will be recorded in the final freeze/disposition. Do not rerun the retired M631 confirmation. Do not change production defaults, champion, EX-182, or official promotion status from M712 alone.
