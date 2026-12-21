# M1251 selective common-world integrity closeout

Date: 2026-12-21

## Disposition

**CLOSED / INTEGRITY STOP / NO ACTION OR HOLDOUT ANALYSIS / NO STRENGTH INFERENCE.** The registered 48-game view-generation cohort completed, but the outcome-excluding audit failed one clock-telemetry reconciliation. No action freeze or hidden-world holdout was run. Seeds `20302683–20302706` remain `INVOKED_RETIRED` and must not be reused.

## Integrity evidence

- Frozen M1251 source and dependency manifests verified with zero errors immediately after the panel.
- Progress stream contains 48 game starts and 48 game completions; panel summary reports 48 games and 1,167 turn events.
- The generation audit excluded outcome fields and returned `integrity_failed`, with one error: `clock telemetry reconciliation failed for game 10`.
- In game index 10, Macondo decision ordinal 4 has turn-event `decision_elapsed_ms=1989.025` and progress-row `macondo_end_to_end_decision_wall_ms_by_decision=1988.1058998871595`, a 0.9191001128 ms difference. The audit allows at most 0.5 ms.
- Mitsake timings and all other reconciliations for this game passed. The process exited 0, but that does not override the audit failure.

## Technical diagnosis

The two clocks use different timing boundaries. `play_match` starts its clock before evaluating `public_view_before or game.public_view()` in the `agent.choose(...)` call expression. The `_EndToEndDecisionWallAgent` wrapper starts its own clock inside `choose`, after the view argument has been constructed. Thus the turn stream can include public-view construction time that the progress-row wrapper omits. One observed discrepancy exceeded the audit tolerance. This is a telemetry-boundary defect, not a reason to relax the audit after collection.

For a future protocol, make both persisted clock sources derive from the same charged actor-decision event, add a focused regression check for view-construction overhead, then use a fresh preregistration and fresh seeds. M1251 criteria and evidence remain unchanged.

## Evidence paths

- Preregistration: `M1251_selective_common_world_confirmation_preregistration.md`
- Audit: `M1251_view_generation_audit.json`
- Panel: `M1251_panel.json`
- Progress: `M1251_progress.jsonl`
- Turn stream: `M1251_turns.jsonl`
- Freeze verification: source and dependency manifests verified, zero errors

No game outcome fields were inspected for this closeout.
