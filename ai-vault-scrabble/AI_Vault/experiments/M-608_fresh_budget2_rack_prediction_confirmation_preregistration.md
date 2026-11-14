# M608 preregistration: fresh validation of context-bound budget-2 rack inference

**Class:** held-out predictive confirmation of hidden-rack inference; not a playing-strength panel. **Date:** 2026-11-14.

## Hypothesis

M607's preregistered neighboring budget 2 produced small positive true-leave LiftBits in 4/5 opened development games, with all five inference runs below 2.25 seconds. On a fresh cohort of NWL23 trajectories, a context-bound two-mini-simulation posterior will assign higher probability to the opponent's true post-play leave than its own prior, with a positive game-cluster 95% bootstrap interval, while completing its inference work within the 3-second decision context.

## Seed and collection freeze

- Reserve fresh seeds `20270413–20270432` (20 games) in `docs/plan/benchmark-seeds.md` before collection. No retries or replacements.
- Run the EX-182 union-control SearchAgent against pinned Macondo v0.13.9 `SIMMING_BOT`, one thread, with the same 12 candidates, 8 trials, depth 2, and 1200ms rollout cap used by M605. Capture the acting SearchAgent rack on its turns; do not capture or use its rack for move choice. This telemetry is only for reconstructing the known true rack after a completed move.
- Preserve public turns, actual terminal states, rack-size and board transitions. Wall cap 1800 seconds. No strength or spread comparison.
- Deterministically select at most one Macondo-to-move state per game: bag >=25; at least five SearchAgent plays so far; immediately preceding SearchAgent event is a play placing 1–6 new tiles; current Macondo event is a play. Select the earliest eligible turn in each game. Require >=15 distinct eligible game groups; otherwise report feasibility only and do not score.
- Reconstruct each target CGP and full GCG history using the frozen game seed and public action trace. Audit exact board/score/side/bag/rack-size replay, Macondo GCG history parity, and equality between the replayed SearchAgent rack and its recorded `acting_rack_before`. Never use a hidden rack in state selection or predictor input.

## Frozen inference and two-phase scoring

- Use the isolated Macondo v0.13.9 context-bound helper from M540, with `SIMMING_INFER_BOT`, leaf budget 2, 200 mini-sim iterations, tau 0.05, default 750-leaf enumeration threshold, one thread, fixed helper seed `2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be`, and a 3-second decision context. Per-call cap 8 seconds; prediction plus scoring cap 600 seconds.
- Phase A: run once per selected position without passing true-leave labels. Freeze the source/data/config hashes and raw prediction rows before opening any rack truth or scoring output. Record exact parity, posterior count/completeness, mini-sims completed, inference time, context expiry, move, and helper return.
- Phase B: after hashing the prediction freeze, run the identical deterministic call with the already-frozen true leave supplied only to the helper's diagnostic scorer. Verify prediction and decision telemetry match Phase A; then score true-leave LiftBits.
- Primary metric: per-game true-leave LiftBits (posterior log2 probability minus prior log2 probability); primary criterion is a game-cluster 95% bootstrap lower endpoint >0. Secondary feasibility gates: >=15 game groups, exact replay/history parity on every included row, 2/2 mini-sims completed and inference elapsed <2.25s on at least 80% of included states, and zero helper/illegal/timeout failures.
- Fixed bootstrap resamples: 20,000; RNG seed 608. No repeated looks, filtering, reweighting, or threshold changes.

## Falsification and interpretation

If the bootstrap lower endpoint is <=0, the predictive confirmation fails; if minimum group/compute/integrity gates fail, classify it as infeasible or invalid and make no predictive claim. A pass establishes only that this bounded inference setting predicts hidden racks on this opponent mixture. It does not establish that inference improves chosen moves or playing strength. Any competitive comparison requires a separate fresh-seed multi-opponent panel with matched wall/compute budgets and the repository's existing gates.

## Divergent/cross-domain note

POMCP's transferable idea is to share Monte Carlo worlds between belief updates and planning, so a separate inference stage need not consume the whole decision budget. M607 tests the small-budget standalone baseline first. A positive M608 predictive result would justify prototyping shared-world move evaluation; a null result would argue against spending implementation effort there. Primary source: Silver & Veness, *Monte-Carlo Planning in Large POMDPs* (NeurIPS 2010), https://papers.nips.cc/paper/2010/file/edfbe1afcf9246bb0d40eb4d8027d90f-Paper.pdf.
