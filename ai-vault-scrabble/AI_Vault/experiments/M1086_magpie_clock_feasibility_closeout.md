# M1086 MAGPIE clock feasibility closeout

**Result: feasibility passed; no strength inference.** Seed 20301680 completed its one fresh seat-swapped cluster: both games ended by normal playout, with zero forfeits. The official MAGPIE v0.2.0 win table, NWL23, and 60,000 ms per-side cumulative choose-wall cap were used. The next seed is 20301681. M1038 remains untouched and held.

The audit reconciled all **52/52 decision-start public views** to **52/52 completed decisions**. Both complete games replayed legally; there were zero hidden-state fields, 26 MAGPIE decisions, two finished MAGPIE exact-endgame decisions, 17 through-tile actions, and six blank actions. Both sides stayed below the per-game clock cap. Champion decisions persisted remaining-clock budget and search stats; its longest decision took **142.429 ms** and its minimum observed budget was **59,184.428 ms**. The M1084 one-decision, 65.13-second clock overrun did not recur.

MAGPIE scored **0 wins, 0 draws, 2 losses** across the seat swap; mean spread was **−217.5** from MAGPIE's perspective. This is one cluster and provides no strength estimate. Charged total choose-wall was MAGPIE **17.214 s**, champion **1.353 s**. The result verifies legal operation and clock instrumentation for this route; it does not establish competitive parity or justify changing champion defaults. The table is trained on CSW24 while games use NWL23, a remaining domain limitation.

Artifacts: `M1086_magpie_summary.json`, `M1086_magpie_progress.jsonl`, `M1086_magpie_cluster_progress.jsonl`, `M1085_clock_bounded_replay.json`, and `M1086_magpie_clock_feasibility_preregistration.md`. M1085 seed 20301679 remains retired after its prelaunch path error; it was not reused.
