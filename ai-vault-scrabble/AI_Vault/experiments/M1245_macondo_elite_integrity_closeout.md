# M1245 closeout ? integrity failure, no strength inference

The 200-game panel completed all 200 scheduled games with no game-error records, but the registered independent audit returned exit code 2 and stage `integrity_failed`. The 20302211?20302310 seed block remains `INVOKED_RETIRED` and must not be reused. No strength inference is permitted.

The audit found 46 Macondo decision events above the registered 1,100 ms wall limit (maximum 2,174.929 ms); 42 game rows also exceeded the limit. Mitsake's 2,460 measured decisions had zero events above 1,100 ms and a maximum of 1,002.767 ms. The Macondo SIU command used `go auto movetime 1000`, but the adapter allowed the engine's search to finish after that limit. The SIU driver documentation describes stop grace after movetime; the panel did not enforce a hard actor-wall cutoff. The next external comparison must send `stop` against a prospectively defined wall deadline and retain the same 1,100 ms invalidation gate.

The audit also found 200 per-turn/game telemetry mismatches. The per-turn observer rounds elapsed time to 0.001 ms and encloses the wrapped `choose` call; the game-level wrapper measures its inner call. Across 2,479 Macondo calls, their observed differences had median 0.0457 ms, p99 0.1032 ms, and maximum 0.3315 ms, exceeding the audit's 0.05 ms tolerance. This is a clock-reconciliation implementation defect. It does not override the independent hard-limit failures. A future preregistration must define the reconciliation tolerance before its run and use one shared timing boundary where possible.

Process handling also failed to finish cleanly: the launcher recorded a null panel exit code and `panel_incomplete_invoked_retired` after the panel output and all progress records were present. The one-shot phase watcher consequently skipped its diagnostic. I ran the registered audit manually on the frozen panel, progress, and turn files; its artifact records all integrity errors and permits no strength summary.

Protocol deviation: while checking output-file presence, the raw panel JSON was inadvertently printed before the independent audit. Its W/D/L and spread summary will not be used or cited. The audit outcome remains integrity failure. Preserve all raw files; do not edit this run's criteria or reuse its seeds.

Artifacts: `M1245_macondo_elite_panel.json`, `M1245_macondo_elite_progress.jsonl`, `M1245_macondo_elite_turns.jsonl`, `M1245_macondo_elite_audit.json`, and `M1245_phase_diagnostic_after_audit.process.json`. Preregistration: `M1245_macondo_v1_0_8_elite_strength_preregistration.md`.
