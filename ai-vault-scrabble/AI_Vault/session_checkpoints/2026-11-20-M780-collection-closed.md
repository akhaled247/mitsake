# Checkpoint: M780 closed (2026-11-20)

## Authority and champion

Active owner directive: `docs/plan/mitsake-integration-efficiency-mission.md` (established-method integration and efficient rung-13 SIMMING strength). `docs/spec/RESEARCH-DIVERSITY-POLICY.md` is in context; its older QD/family-rotation route is superseded for this phase. Champion remains `champion-guarded-legacy-depth1`; M752 stays opt-in; production defaults unchanged.

## M780

M780 completed 28/28 integrity-valid paired seed clusters (112 games), with a single frozen aggregation. Treatment changed only the root objective from spread to empirical W/D/L ranking.

- Paired spread delta +5.4107, 95% t CI [-18.6679, +29.4893]: inconclusive and below +8 gate.
- Treatment absolute spread -20.6429, CI [-43.8737, +2.5880], W/D/L 17-0-39: absolute strength gate failed.
- Macondo decision-wall ratios 0.0319907 raw / 0.0320076 adjusted passed, but CPU ratio 0.0113103 confirms this was not compute matched.
- Treatment cost relative to spread control: approximately +7.3% search wall and +6.5% CPU per cluster.

No competitive-superiority claim, confirmation authorization, promotion, or default change. Do not rerun `m780_aggregate.py`; do not use M780 seeds for selection. Full details and immutable summary: `experiments/M-780_disposition.md`, `M-780_aggregate.json`. Seeds 20297392-20297419 consumed; next official seed 20297420.

## Current next action

Prepare a preregistered development-only budget curve for the M752 package, as directed by the active integration-efficiency mission: compare multiple Mitsake decision budgets against pinned Macondo on development clusters, measure total per-game thinking time and whole-tree CPU separately, then select/freeze a package and analysis before fresh independent confirmation. Do not infer compute matching from worker count. If no candidate clears the development gates, return to the ranked gap matrix and select a concrete established-method integration. Preserve all existing uncommitted work.

## Reproduction pointers

- Historical runner: `mitsake/scripts/m780_run_all.py --execute` (do not rerun).
- Frozen aggregate command: `mitsake/scripts/m780_aggregate.py` (already run once; do not rerun).
- Preregistration, source freeze, seed reservation, progress, panel data and logs: `ai-vault-scrabble/AI_Vault/experiments/M-780_*`.
