# Session 229 ? M-395 watchdog feasibility passed

M-395 one-game feasibility probe on seed 20266939 completed under the frozen watchdog in 144.8s (reported game wall 140.3s), emitted 24 public turns, signaled completion and was reaped. Focused watchdog tests passed. No panel outcomes were inspected; no M-310 or move analysis. Probe seed consumed.

M-396 reserves fresh seeds 20266940-20266979 for the protected-incumbent move-regret diagnostic. It uses an all-games collector child with per-game 1,200s cap, process-tree kill/reap ?5s, and 14,400s whole cap. Any timeout invalidates and retires the cohort. Freeze multi-game watchdog, runner/worker and collector settings before collection; M-310 must pass 40/40 before root extraction.
