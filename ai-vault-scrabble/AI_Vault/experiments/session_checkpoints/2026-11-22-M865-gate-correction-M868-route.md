# Checkpoint: M865 gate correction and M868/M869 route

- Champion: `champion-guarded-legacy-depth1`; M794 latest valid competitive screen. No competitive strength result in this chain; production defaults unchanged.
- M865 completed 264 feasibility seeds with 24 eligible roots and 3 common cells, but its >=16-cell gate was impossible. Tile conservation gives occupancy 84/85; bag1 support <=8 worlds; bag2 <=36; 3 play bands imply maximum 9 descriptor cells. Original counts remain; source-coverage inference withdrawn. QD untested. Do not replay or relax.
- M740 used the same impossible descriptor and >=16-cell gate; its separate one-seed fixture failure remains a historical fact. Do not retrofit preregistrations.
- M867's >=4 common-cell gate was feasible and failed for the registered GG/GH/HG/HH population (1 common treatment vs 2 control). Preserve bounded interpretation.
- M868 slate selected M869 Tier 1: seedless, goal-conditioned search over observation-legal trajectories; produce and independently replay a legal feature-target witness. No seeds or new game data yet.
- Immediate next action: inspect game state/action APIs, estimate a compact prototype, derive descriptor support before setting bounds, enforce no hidden-rack leakage, and build an independent history replay check. Freeze/protocol before any game/seed collection. A witness only establishes feasibility, not coverage, regret, or playing strength.
- Key artifacts: `experiments/M-865_postrun_descriptor_bound_audit.md`, corrected M865 result/disposition addenda, M867 descriptor caveats, `experiments/M-868_three-family_slate.md`, active routes in `tasks/todo.md` and `AGENT_CURRENT.md`.
- External primary sources and transfer notes are in the M868 slate. No code copied.
