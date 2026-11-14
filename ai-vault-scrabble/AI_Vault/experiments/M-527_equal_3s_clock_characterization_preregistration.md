# M527 preregistration: fresh equal-3s Macondo clock characterization

**Date:** 2026-11-13. **Class:** paired compute-budget sensitivity screen; not a promotion test.

## Question and hypothesis

Does giving the frozen EX-182 search a 3,000ms decision allowance instead of 1,200ms improve Mitsake's paired spread against pinned Macondo v0.13.9 `SIMMING_BOT`, when Macondo uses a 3.0s context in both arms? The treatment has more available compute; this estimates the value of that allowance and does not claim equal actual compute. M525 found no 3s control overruns on 64 decisions (max 2,846.5ms), while M526 replayed a known slow turn and observed no overrun on either reserve in four repetitions. The 750ms reserve is therefore retained as a conservative treatment setting, not as a proven necessity.

## Frozen design

- Ten common fresh NWL23 seeds **20269668-20269677**, one game per seed per arm (20 total), same seat assignment within pairs. No retries, replacements, or pooling with M524 or other panels.
- Both arms use the same pinned Macondo v0.13.9 `SIMMING_BOT`, helper binary, data/model, deterministic master seed, one simulation thread, and **3.0s decision context**.
- Control: frozen EX-182 search, 1,200ms rollout cap and total decision deadline, 300ms reserve.
- Treatment: same search with 3,000ms rollout cap and total decision deadline, 750ms reserve. No other algorithm setting changes.
- Warm Rust/NWL23 before game timing. Collect both arms sequentially under a 7,200s combined wall cap. Preserve panel JSON, per-turn JSONL, helper logs, and supervisor state.
- Primary metric: paired treatment-minus-control spread; report mean, paired t 95% CI (df=9), and sign counts. Secondary: arm spread/WDL, actual decision time distributions, full depth-2 trial counts, deadline overruns, and terminal/truncation counts.

## Integrity and decision gates

Paired analysis requires all 20 games to finish legally, zero truncations/helper failures, zero Mitsake deadline overruns in either arm, identical seed sets and seat assignments, Macondo median decision time at least 2,500ms in both arms, and all frozen inputs matching. Any failure invalidates paired inference; preserve logs and retire the full seed block without replacement.

If valid, a positive exploration signal requires paired mean > 0 and at least 7/10 positive pairs. This only authorizes one separately preregistered independent replication on fresh seeds. Otherwise close the clock-increase candidate as nonconfirmed; an interval crossing zero is inconclusive, not proof of equivalence. No pooling, promotion, or production-default change.

Equal decision contexts are equal clock allowances, not equal actual compute. Do not describe the screen as compute-matched strength evidence. Report decision times and completed-trial totals alongside spread.

## External source note

Macondo v0.13.9's published endgame solver interface takes a `context.Context` in `Solve(ctx, plies)`, so the helper's clock override reaches a cancellable search boundary. This supports probing context budgets; it does not establish robustness or playing strength. Source: [Macondo v0.13.9 endgame package API](https://pkg.go.dev/github.com/domino14/macondo/endgame).

## Artifacts

- Runner: `mitsake/scripts/m527_equal_3s_clock_characterization.py`
- Implementation/source/data freeze: `M-527_implementation_freeze.json`
- Seed reservation: `docs/plan/benchmark-seeds.md`
