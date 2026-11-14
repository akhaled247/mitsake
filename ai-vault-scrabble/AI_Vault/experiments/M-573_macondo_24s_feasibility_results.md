# M573 results: 24-second Macondo feasibility probe

**Classification:** Feasibility gate failed overall. No playing-strength, game-spread, or action-policy metrics were computed or interpreted.

## Collection outcome

The corrected command completed all ten preregistered NWL23 games on seeds 20269978-20269987 in 510.41 seconds. The Macondo v0.13.9 SIMMING_BOT helper returned successfully throughout; there were no panics, helper failures, or truncated games. All 247 turn records were present, each game's turn indices were contiguous, each of the ten seeds was represented, and exactly one terminal row was recorded per game.

The broader registered integrity gate **failed**: 59 of 121 Mitsake decisions exceeded the frozen 1,200 ms decision ceiling. M573 required zero such overruns. This is a Mitsake timing-integrity failure, so the cohort is not advanced as a valid diagnostic data set. Do not compute its action-support metric, use its partial traces for policy inference, or infer any game-strength result. The ten seeds are spent and are not replaced.

All 33 frozen input hashes matched after collection. Macondo-rack telemetry was present and Mitsake-rack telemetry was absent, as intended. The panel reported ten games scheduled and completed, zero truncated games. No outcome statistics were analyzed.

## Interpretation

This probe establishes that the pinned Macondo helper completed this particular ten-game cohort at a 24-second cap, including late-game positions, within the total wall limit. It does not establish a reliable failure probability, and the preregistered all-integrity feasibility gate did not pass. The next research direction must address Mitsake's soft decision-ceiling overruns before collecting another trace cohort under this panel. Prior Vault findings M467-M470 already identify integration overhead and uninterruptible native work as candidate mechanisms; inspect those frozen results and M471's full-panel boundary evidence before proposing a materially new experiment. Do not simply change the overrun threshold or discard slow decisions.

## Precollection command correction

The first attempted invocation exited during CLI validation because it combined mutually exclusive `--include-search-rack-in-turns` and `--include-macondo-rack-in-turns` flags. It made no game or decision, and consumed no seed. The precollection amendment records dropping the unnecessary search-rack flag. The corrected freeze includes that amendment and the final command. This harness-only correction occurred before the actual ten-game run.

## Artifacts and reproduction

- Preregistration: `M-573_macondo_24s_feasibility_preregistration.md`.
- Precollection amendment: `M-573_precollection_amendment.md`.
- Implementation freeze and command: `M-573_implementation_freeze.json`.
- Panel integrity audit: `M-573_integrity_audit.json`.
- Supervisor: `M-573_supervisor.json`.
- Raw panel and trace: `M-573_panel.json`, `M-573_panel.jsonl`; process log: `M-573_panel.log`.
- The exact frozen command and environment are stored in the implementation freeze. To reproduce, rerun only as a non-inferential replication with a new preregistered seed block; the original seeds are spent.
