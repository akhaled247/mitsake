# M1092 Quackle replay/clock feasibility closeout

**PASS — feasibility only, no strength inference.** Fresh seed 20301803 completed both seat-swapped games. Both WSL child return codes were 0. Independent public-view replay passed all 45/45 decisions, including legal actions and board/actor/score/bag continuity. The traces contain actor-owned racks and aggregate unseen counts; no opponent rack values. Both sides stayed below the 60,000 ms cumulative game clock in both games. Seed 20301803 is consumed after the paired summary and audits succeeded.

Mitsake and Quackle split the games 1–1. Total charged decision wall was 4.122 s Mitsake and 5.812 s Quackle. Quackle used one thread; Mitsake used four. One-turn budgets remain cooperative; no hard per-turn claim. Results are feasibility evidence only and do not support a strength estimate.

M1090 seed 20301801 and M1091 seed 20301802 remain `INVOKED_RETIRED`; neither was rerun. M627's historical turn-cap failure and M1038's official hold remain unchanged.

Artifacts: `M1092_quackle_replay_clock_feasibility_preregistration.md`, `M1092_seedless_preflight.json`, `M1092_game0.process.json`, `M1092_game1.process.json`, both raw stdout/stderr logs, both full JSONL traces, and `M1092_summary.json`.

Next: prospectively register a W/D-primary external comparison against this pinned Toronto profile under the same cumulative clock, with the one-versus-four thread difference disclosed. Do not alter champion defaults from this feasibility pair.
