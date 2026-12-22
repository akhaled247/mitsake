# M1285: paired multi-fidelity action-gap feasibility

## Question

Can paired cheap depth-one values correct a small depth-two sample enough to recover selection quality at the same measured evaluation cost? This is a local mechanism screen only. It does not establish W/D/L improvement or justify a production/default change.

## Data and firewall

Use public `M1272_panel_raw_turns.jsonl` decision views only. Select 12 new source-game clusters (four early, four middle, four late), deterministically excluding every cluster used by M1280, M1282, and M1283. Do not read M1272 outcomes or M1284 panel outcomes. No official benchmark seeds are reserved or consumed. Generate 32 fresh hidden-rack worlds per selected public view in a new namespace. The decision procedure receives only each view's public information and sampled worlds, never the actual future draw or hidden opponent rack.

## Frozen measurement

Use four configured search workers and the six production equity-ranked legal roots. For each root and each of the same 32 sampled racks, calculate the current depth-one legacy value and the existing depth-two legacy diagnostic value. Randomize root/world evaluation order with a recorded deterministic schedule. Record wall time for each API path and total calls. The depth-two API's Python/native boundary overhead is part of this feasibility estimate and must be disclosed.

The depth-two 32-world mean is the policy-dependent reference. On each view, compare these estimators:

1. Depth one on all 32 worlds.
2. Depth two on the number of worlds affordable by the same measured cost budget.
3. Depth two on four worlds alone.
4. Fixed-beta paired correction: `mean(D2 on four nested worlds) + mean(D1 on all affordable worlds) - mean(D1 on the same four worlds)`.

The common budget is the observed cost of 32 depth-one plus four depth-two evaluations per root. Compute the affordable pure-depth-two sample count from measured per-world cost, with its exact allocation formula and count in the artifact. Use fixed beta=1; no fitting on evaluation views. Repeat the subset selection 64 times per view using deterministic fresh index schedules. Score selected-root regret against the 32-world depth-two reference. Also report pairwise depth-one/depth-two gap correlation, correction residual variance, action changes, per-root costs, end-to-end cost, and cluster-bootstrap intervals. Preserve the exact matrices and schedules so an independent script can reproduce every estimate.

The correction is the paired-difference control variate special case of multi-fidelity Monte Carlo: extra cheap evaluations estimate the low/high-fidelity mean gap while nested high-fidelity samples preserve the target mean. The allocation and control-variate framing follows Peherstorfer, Willcox, and Gunzburger, *Optimal Model Management for Multifidelity Monte Carlo Estimation*, SIAM J. Sci. Comput. 38 (2016), DOI `10.1137/15M1046472`. The Scrabble value and cost assumptions are tested here; the paper supplies no evidence about engine strength.

## Decision rule

Immediate falsification if mean paired gap correlation is nonpositive, correction residual variance is not lower than depth-two sampling variance at its equal-cost allocation, or the corrected estimator increases mean selection regret over pure depth two. A favorable screen is only a reason to prototype the estimator in native code and test it on independent worlds; it is not a strength claim. No thresholds or estimators change after results.

## Integrity

Run one excluded smoke view before the registered cohort. Save source, runner, and relevant native binary hashes; selected clusters; world seed namespace; per-root values; timing; and completion status. Analysis may use public M1272 turn telemetry but may not inspect M1272 outcome summaries or M1284 outcomes. Retain raw evidence and do not overwrite outputs.
