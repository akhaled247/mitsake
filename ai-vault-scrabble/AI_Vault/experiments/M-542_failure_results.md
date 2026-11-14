# M542 collection failure record

**Status:** aborted partial collection; no valid cohort and no strength/inference conclusion.

The precollection freeze generator failed because it named nonexistent `mitsake/scripts/m518_seeded_macondo_helper.py`. The shell continued to invoke the collector despite that failure. The first game on seed 20269698 emitted 7 turn records (last turn index 6); no terminal game or panel aggregate was produced. Macondo's helper then exited with Windows status `3221225794`.

The helper binary hash is identical to the binary frozen for successful M530 collection, but M542's runtime/worktree were not frozen before the run. Preserve the partial `M-542_panel.jsonl` and `.log` unchanged. Treat this as a failed collection/setup incident, not algorithm evidence. Under the preregistered no-retry/no-replacement rule, retire the entire block 20269698-20269702. The next unused seed is 20269703.

No complete history cohort was created. Before any new collection, diagnose helper failure using non-seed fixtures and fix the orchestration so any freeze/build error prevents launch; register a new seed block only after that diagnosis and a valid pre-run freeze. See `M-542_failure_record.json`.
