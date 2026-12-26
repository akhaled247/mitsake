# M1357 preregistration — bag-empty compute safety and transferable time

## Question

M1350's candidate capfill policy spent substantially more time on bag-empty turns, but those games did not improve match points. Could an inexpensive 6×4 depth-one chooser replace depth-two capfill on public bag-empty states outside exact-endgame dispatch, saving time without losing terminal match points? This tests a specific phase substitution before any game-time transfer. It does not use the M1350 roots or outcomes.

This follows the deliberation-scheduling principle that computation may be allocated across decisions according to when it can change expected utility. Boddy's primary report describes event-based expectation-driven refinement, while warning that full scheduling models can be expensive. The route first measures root-level safety and actual saved time; no transfer is assumed.

## Fresh roots

Use the first 12–16 eligible player-0 public roots from distinct max-score self-play games, seeds 13570101–13570148. A root must have bag count 0 and combined own/opponent rack tiles >6 so production exact endgame is not selected. Stop before search if fewer than 12 roots are found. Record score margin and rack sizes descriptively; do not outcome-screen roots. At bag-empty, the unseen physical multiset is the opponent's complete rack; use that one public-information-consistent world, with no hidden-rack sampling.

Separate smoke seeds 13570001–13570008 are excluded from the holdout.

## Policies and clocks

Expensive policy: SearchAgent depth two, 12 candidates, 8 trials, `equity4_score8_capfill`, 1,200 ms depth-two cap. Cheap policy: SearchAgent depth one, 6 candidates, 4 trials, equity pool. Both keep exact-endgame threshold 6 and the current score guard, legacy utility, max-score replies, flat clock, cooperative move generation, 2,000 ms total decision deadline, and 20 ms reserve. Use the same root state and deterministic root seed; counterbalance arm order. Record actual elapsed wall and process CPU, completed/fallback calls, root action and actual decision budget. Require each decision at or below 2,050 ms.

## Terminal comparison and gates

For an isolated smoke root, run both fixed actions to terminal against pinned local Macondo Zig v1.0.8 `go auto` under M1328's 2,000 ms/decision continuation and verify every transition by independent replay. The smoke outcome is integrity-only and excluded from analysis.

For the holdout, if at least four root actions differ and median measured savings are at least 100 ms, run both fixed root actions to terminal on the one physically determined opponent rack for every changed root. Use the same M1328 Macondo continuation, rules, clock and root-specific continuation seed in each arm; replay every game before opening outcome fields. Unchanged roots contribute exact zero. W/D/L match points are primary, spread secondary.

Advance to a separately preregistered game-total budget-transfer panel only if the cheap policy loses no paired root match points (no negative W/D/L transition), the all-root mean MP delta is nonnegative with 95% seed-cluster bootstrap lower bound at least zero, median bag-empty decision savings are at least 100 ms, and every replay/clock check passes. Otherwise close without a time-transfer implementation or strength inference. No official match seeds are used.
