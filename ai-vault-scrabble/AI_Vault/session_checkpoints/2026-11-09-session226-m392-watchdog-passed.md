# Session 226 ? M-392 watchdog feasibility passed

M-392 used the frozen M-390 protected computation only as a workload, discarding all selection/value/regret outputs. Ten public M-386 roots (8?17) ran under isolated Python workers with absolute artifact paths and a 120s hard timeout. Nine completed exact 3,264-call schedules in 51.8?89.1s; one root timed out at 120s after 1,536 calls, and the child was killed/reaped in 46ms. Full probe: 712s; zero errors; 9/10 acceptance passed. Timing confirms position-dependent cost and process-level caps reliably allow subsequent roots to proceed. No game outcomes/hidden racks or seeds.

Next M-393: register fresh seeds 20266859?20266898 for a new 40-game M-357 public-position observation cohort. After M-310 passes, compare the protected incumbent (12 core, 8 adjacent challengers) to narrow12 paired sequential on at least 30 one-per-game roots, equal 96 discovery calls and 64 independent holdout worlds, using the M-392 subprocess watchdog. Do not read panel outcomes/hidden racks. This is move-regret evidence, not game strength. Preserve M-380 no-go; champion/default/EX-182 unchanged.

Artifacts: M-392 preregistration/freeze, raw results/progress, per-root timing/events, analysis/hash manifest and report. Tests: watchdog kill/reap synthetic and M-392 path tests passed.
