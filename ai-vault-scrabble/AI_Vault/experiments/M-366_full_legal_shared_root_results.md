# M-366: full-legal shared-root observation — protocol failure

## Disposition

The 40-game observation block completed, but it does not satisfy M-366. The collector was invoked with `--macondo-opponent macondo-hasty`; the preregistered cohort required the unchanged M-357 `macondo-simming` baseline. The M-310 integrity validator rejected all 40 games with `seat/agent mismatch at turn 0`. No positions were extracted or analyzed, and no algorithm result is claimed.

This was an execution error: I explicitly passed the runner's default `macondo-hasty` option instead of the required `macondo-simming` option. The artifacts are preserved as protocol-failure records, and the seed block is consumed. No retries or substitutions will use these seeds.

## Artifacts

- Preregistration: [`M-366_full_legal_shared_root_preregistration.md`](M-366_full_legal_shared_root_preregistration.md)
- Panel: [`bench-external/M-366_full_legal_observation_20266359_40games.json`](bench-external/M-366_full_legal_observation_20266359_40games.json)
- Trace: [`traces/M-366_full_legal_observation_20266359.jsonl`](traces/M-366_full_legal_observation_20266359.jsonl)
- Failed M-310 audit: [`M-366_live_integrity.json`](M-366_live_integrity.json)
- Collection command used the wrong opponent argument; the failure is documented in the session checkpoint and seed ledger.

## Continuation

M-367 reserves a fresh 40-game observation block on seeds `20266399-20266438` with the exact M-357 `macondo-simming` opponent. Its preregistration pins that argument and requires checking the resulting `agent_id` values against the panel before analysis. No M-366 traces will enter the M-367 position set.
