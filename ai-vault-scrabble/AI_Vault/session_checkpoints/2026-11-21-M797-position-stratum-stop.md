# Session checkpoint: M797 one-bag position stratum was not reached

## Current engine and competitive state

- Champion remains `champion-guarded-legacy-depth1`; production defaults unchanged.
- M794 is the latest complete late-depth comparison: depth four vs fixed depth two had paired spread +6.0 (95% cluster-t CI [-26.32,+38.32]) and absolute treatment +16.75 (95% CI [-8.23,+41.73]); neither advancement gate passed. Depth four activated on 13/180 decisions.
- M795/M796 six-ply competitive screens both stopped after Windows Modern Standby interruptions. All official seeds 20297469-20297484 are retired; no six-ply outcomes were analyzed. Next fresh official seed is 20297485. Do not start another match on this host until execution availability is resolved.

## M797 result

M797 preregistered a cross-world PEG transposition-table reuse comparison on eight reachable NWL23 one-bag states. Its fixed GreedyAgent self-play generator produced 0/8 eligible states; both search arms therefore ran zero calls. This is a state-stratum feasibility failure; the TT hypothesis remains untested. The exact source freeze and empty position file are preserved. Do not rerun or replace the local seeds 7970001-7970008.

Artifacts: `experiments/M-797_peg1_shared_tt_pilot_preregistration.md`, `M-797_peg1_shared_tt_freeze.json`, `M-797_peg1_shared_tt_positions.json`, `M-797_peg1_shared_tt_pilot.json`, `M-797_disposition.md`.

## Continuation

1. Reconstruct the active mission and current source state from `AGENT_CURRENT.md`, `tasks/todo.md`, `tasks/plan.md`, and `docs/plan/mitsake-integration-efficiency-mission.md`; the owner directive still ranks established-method integration ahead of the superseded open-ended/QD workstream.
2. Select a new preregistered, legal reachable-state generator that deliberately obtains one-bag positions, then evaluate the already-implemented shared PEG TT on those positions. Treat this as mechanism feasibility only; do not change M797 or claim strength.
3. Keep M795/M796 seeds retired. Resume competitive six-ply or later candidate evaluation only after a suitable always-awake host is available; next official seed remains 20297485.
4. Preserve the existing champion and promotion gates.
