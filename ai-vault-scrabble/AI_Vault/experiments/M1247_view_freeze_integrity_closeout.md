# M1247 view-freeze integrity stop

M1247 completed its preregistered Macondo Zig v1.0.8 view-generation panel: the launcher exited 0, all 48 games completed, the 24 seed-pair schedule and 1,185 turn events passed the independent integrity audit, and all registered decision clocks were within the 2,200 ms cap. Frozen source and dependency hashes matched before view extraction.

The M1247 action-freeze runner then stopped before selecting any view. Its archived-trace eligibility predicate requires `arm == "champion"`, a field emitted by the M1125 archived traces but not by the current EX-043 telemetry. The current turn stream instead identifies the actor with `agent_id == "search"`. No action freeze, holdout world, holdout game, aggregate, or strength inference was produced. The error listed all 24 clusters as unavailable; no outcome fields were opened or analyzed.

Seeds `20302611–20302634` remain `INVOKED_RETIRED` permanently. No replay, replacement within M1247, or result inference is allowed. A fresh M1248 cohort is preregistered with the unchanged hypothesis and gates and a selector matching the EX-043 schema. M1247 did not test or reject the playing-strength hypothesis.

Evidence: `M1247_panel_exit.json` (exit 0); `M1247_view_generation_audit.json` (`integrity_pass`, zero errors; outcome fields excluded); frozen sources `M1247_source_freeze.json` and `M1247_dependency_freeze.json`; runner failure occurred before writing `M1247_frozen_actions.json` or any holdout output. Panel, progress, turn stream, and stdout/stderr artifacts are preserved.
