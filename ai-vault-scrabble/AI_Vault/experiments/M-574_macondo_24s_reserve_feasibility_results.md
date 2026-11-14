# M574 results: 300 ms reserve with the current Macondo helper

**Classification:** Preregistered timing and collection-feasibility gate passed. This is not playing-strength or action-policy evidence.

## Gate outcome

All ten fresh games on seeds 20269988-20269997 completed in 509.82 seconds. The trace contained 244 contiguous turn rows across all ten seeds and ten terminal games, with zero truncations, Macondo helper failures, or panics. No Mitsake decision exceeded the frozen 1,200 ms limit; maximum measured Mitsake decision time was 1,112.063 ms. All 38 preregistered file hashes matched after collection. Macondo rack telemetry was present; Mitsake rack telemetry was absent.

The registered 10/10 completion, zero-overrun, zero-failure, and wall-time gates passed. No game outcomes, spread, action coverage, or policy metrics were inspected or computed.

## Interpretation

This replicates the 300 ms reserve's timing-feasibility signal in a fresh full-game cohort with the current Macondo v0.13.9 helper and 24-second cap. The contrast with M573 is consistent with the reserve mechanism: M573 had 59/121 Mitsake overruns at zero reserve; M574 had 0/121 at 300 ms. M470 and M471 had previously supported the same reserve under different state sets/runtime provenance. This does not prove the reserve eliminates rare overruns or improve playing strength. The reserve remains an experiment setting; no champion, default, or EX-182 change is authorized.

The result supports a separately preregistered reply-support diagnostic using the validated 24-second/300 ms feasibility configuration. Such data must remain independent of M569/M571 and must make no strength claim.

## Reproduction

- Preregistration: `M-574_macondo_24s_reserve_feasibility_preregistration.md`.
- Implementation freeze and exact command: `M-574_implementation_freeze.json`.
- Integrity audit: `M-574_integrity_audit.json`.
- Supervisor: `M-574_supervisor.json`.
- Panel, trace, and log: `M-574_panel.json`, `M-574_panel.jsonl`, `M-574_panel.log`.
