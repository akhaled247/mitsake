# M1222 paired sampling plus parallel inner movegen local screen

**Class: frozen-position depth-2 decision-quality/performance diagnostic. No strength inference.** M-1005 retained paired common-random-number partial opponent-rack sampling after +0.535 held-out spread-regret reduction and 0.873 wall ratio at 12x64. M-1016 retained parallel inner move generation after 12/12 action parity and 0.616 fixed-work wall ratio. M-1008 and M-1017 external panels did not clear their competitive-support CI gates individually. M1222 tests a distinct coupled package: use both mechanisms to raise depth-2 work by 50% under the same per-decision clock.

## Arms and fixtures

Use smoke fixture seed **12220001** only for route preflight. Use 12 development fixtures **12220007, 12220017, …, 12220117**, checked absent from the repository before invocation; apply four deterministic `GreedyAgent` turns. These are local game states, not match seeds.

Both arms: Rust SearchAgent; 12 `equity_score_union` root candidates; spread objective; legacy transition; max-score replies; one root worker; 6000 ms decision cap; same state and search seed. Control: 64 trials/root, serial move generation, independent full-shuffle opponent racks. Treatment: 96 trials/root, `pair_trial_samples=True`, native partial opponent-rack draw, and parallel inner move generation. Require complete work (768 vs 1152 full depth-2 trials), zero depth-1 fallbacks and cap hits, repeatable legal actions, identical root-candidate sets, and conserved tiles.

For each frozen state, evaluate both selected roots on the same 64 common unseen-rack holdouts with the unchanged legacy depth-2 trial-value oracle. Primary local proxy is paired reduction in held-out spread regret (control regret minus treatment regret), clustered by position. Report mean and a position-bootstrap 95% CI, action changes, phase means, wall and CPU. Candidate timing should fit the fair 6000 ms cap; registered timing guard is median treatment/control wall <=1.10 and p90 <=1.25.

## Advance gate

Proceed to a separately registered external comparison only if all integrity/work gates pass, at least 3/12 actions change, mean held-out regret reduction >=0.50 points/view, the position-bootstrap 95% lower bound is >0, both early and middle phase means are nonnegative, and timing guard passes. Otherwise stop this combination. No tuning or threshold changes on these fixtures. This proxy is not a win-rate estimate and cannot promote a default.

## Preflight and stop

Before the 12-position run, use the separate smoke fixture to prove both flags and 96 trials activate in the loaded native extension, baseline and candidate roots are legal and identical, candidate completes all 1152 trials under cap, and the runner persists progress/errors. Any failure stops before the screen. Persist no hidden racks, move notation, or game outcomes. No official seeds, Macondo panel, or production default changes.
