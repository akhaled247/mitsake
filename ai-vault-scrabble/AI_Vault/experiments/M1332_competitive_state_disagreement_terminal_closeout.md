# M1332 closeout ? competitive-state rollout/static terminal value

## Result

**CLOSED / NO LOCAL VALUE SIGNAL.** The outcome-blind screen selected 120 public states from all 40 M1331 source clusters. Current 6?4 and static immediate-score rank one disagreed on 56/120 roots (46.67%): opening 15, middle 16, late 25. Six fresh shared physical worlds were completed for each changed root, yielding 336 paired worlds / 672 terminal games. All terminal traces passed the runner's independent legality, scoring, tile-conservation, forced-root and settlement replay checks.

Current minus static mean match points across all 120 roots was **+0.020833** (current-only win 34, tie 283, static-only win 19). The preregistered 40-cluster bootstrap 95% CI was **[-0.004167,+0.048611]**; its lower bound is not above zero, so the value gate failed. Mean spread difference was +2.747 points/root, descriptive only. Terminal games averaged 6.662 seconds (maximum 24.198); complete run elapsed 4,478.4 seconds. This is a local forced-action counterfactual screen, not whole-game engine strength or a champion comparison.

## Integrity and independent audit

The completed run's summary hashes match the freeze, root list, action screen and progress file. All frozen input hashes still match current files. An independent aggregate replay found exactly 672 progress records, six worlds per changed root, both actions in all 336 pairs, no hidden assignments or traces in persisted rows, and the recorded 34/283/19 transitions. It independently reproduced the all-root mean and the exact registered bootstrap interval using seed 13320101 and 20,000 resamples. The runner exited successfully and wrote `M1332_summary.json`.

No engine source/default changed. No official benchmark seeds were used. M1331 outcomes were not joined to the counterfactual data. The result does not reverse M1311's positive but inconclusive game-level estimate or M1315's inconclusive replication; it shows this selected local sample did not establish terminal-value superiority of current rollout actions over static score rank one.

Artifacts: `M1332_competitive_state_disagreement_terminal_preregistration.md`, `M1332_source_freeze.json`, `M1332_source_roots.json`, `M1332_action_screen.json`, `M1332_terminal_progress.jsonl`, `M1332_summary.json`, and runner `mitsake/scripts/m1332_competitive_state_disagreement_terminal.py`.

## Decision

Do not advance this rollout/static hypothesis to a fresh Macondo strength panel. Keep the existing production policy unchanged. The next strength work should use a distinct mechanism and fresh development evidence tied to costly decisions in serious-opponent games; do not retune this gate or select subgroups from these terminal outcomes.
