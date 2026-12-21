# M1065 closeout

**Disposition: complete exploratory run; no strength claim/default change.** Eight of eight seat-swapped games completed legally on fresh seeds 20301575-20301578. Candidate clock-aware budget96 scored 5-0-3 against champion: W/D points 0.625, paired cluster rates [1.0, 0.5, 0.5, 0.5], mean spread +13.375. Four clusters are too few for inference. No clock forfeits; no candidate decision exceeded its assigned deadline.

Candidate charged wall was 61.952 s versus champion 7.274 s; whole-game wall 69.269 s. Candidate completed 8,218 depth-2 trials, 185 fallback trials and hit the search cap 9 times. Multi-root activation was 86/86 eligible candidate decisions. This establishes activation and clock-rule feasibility, not that the deadline caused better W/D: this screen was candidate-vs-champion rather than a direct baseline-vs-deadline game comparison, and the candidate never entered the low-clock range (minimum 5.610 s).

The runner completed all eight durable rows, then its copied M1062 analysis routine failed because it retained the fixed 40-game/20-cluster gate. The exact four-cluster descriptive summary and integrity audit were independently generated from the durable rows; no game was rerun. The one M1064 invocation (seeds 20301571-20301574) remains retired after its first completed but unrecorded game, excluded from all analysis. M1063 1100 ms preflight failed root activation on cold opening and remains uninvoked. M1038 stays held.

Action mechanism evidence: M1063 frozen replay comparison reduced the M1062 forfeit-view decision wall from 3,796 ms to 991 ms with the 1100 ms total-decision deadline, while leaving the legal SAWING action unchanged and reducing full trials 32 to 20 (fallback 67 to 79). On that seven-position screen, two other actions changed. Independent paired-world evaluation found the deadline action worse by 22.18 units on a midgame control (95% bootstrap interval [-34.48,-10.34], 18/24 worlds lower), but better by 10.96 on a late candidate-loss view (interval [4.29,17.56], 18/24 higher). This is a search-value diagnostic, not win-rate regret. The cold-opening failure shows a short static cap can interrupt root generation; M1065 uses clock-aware 2.5 s headroom and preserves root activation.

Evidence: `M-1063_budget96_clock_replay_freeze.json`, `M-1063_budget96_deadline_replay.json`, `M-1063_changed_action_matched_worlds.json`, `M-1065_source_freeze.json`, `M-1065_synthetic_pilot.json`, `M-1065_progress.jsonl`, `M-1065_profile.json`, `M-1065_integrity_audit.json`.

Per-game outcomes:
seed 20301575 seat 0: points 1.0, terminal playout, spread 4, clocks cand/champ 9359.1/660.7 ms, wall 10024.7 ms
seed 20301575 seat 1: points 1.0, terminal playout, spread 97, clocks cand/champ 9391.7/934.0 ms, wall 10331.7 ms
seed 20301576 seat 0: points 1.0, terminal playout, spread 14, clocks cand/champ 5372.3/459.4 ms, wall 5837.1 ms
seed 20301576 seat 1: points 0.0, terminal playout, spread -6, clocks cand/champ 6996.5/830.5 ms, wall 7832.3 ms
seed 20301577 seat 0: points 1.0, terminal playout, spread 67, clocks cand/champ 8705.2/833.9 ms, wall 9544.8 ms
seed 20301577 seat 1: points 0.0, terminal playout, spread -112, clocks cand/champ 8274.8/990.1 ms, wall 9270.2 ms
seed 20301578 seat 0: points 1.0, terminal playout, spread 123, clocks cand/champ 7815.3/1765.2 ms, wall 9585.6 ms
seed 20301578 seat 1: points 0.0, terminal playout, spread -80, clocks cand/champ 6036.7/800.0 ms, wall 6842.5 ms

**Decision / next:** keep the clock-aware setup as an opt-in local candidate; do not promote or attribute M1062's forfeit avoidance from this four-cluster screen. The next useful test is a fresh, prospectively registered direct E4+S8 baseline vs clock-aware seat-swapped match with identical cumulative clocks and correct cluster-count summary code; target positions where the side has <2.5 s remaining should be measured explicitly. No commit: no engine source changed, and repository-owned seed/log files contain unrelated pre-existing edits.
