# M-988 official panel integrity stop

Status: **INTEGRITY STOP / NO STRENGTH OR EFFICIENCY INFERENCE / NO COMMIT**.

The smoke game `98800001` passed the corrected outcome-blind audit (`M-988_smoke_98800001_integrity.json`). The official, preregistered 100 seat-swap-pair panel was invoked once with seeds `20300975`–`20301074`, matched 10,000 ms decision ceilings, NWL23/WESPA, and pinned rung-17 FAST_ML Macondo commit `14c080b576080ab38d090bfd238a83092f7f59d3`.

The panel exited **1** before producing a results JSON or terminal process-status artifact. Its progress log reached `game 98/200`; the official helper trace contains **1,179** records. The final stderr reports that the Macondo helper subprocess exited with raw Windows code **3221225794**. No complete panel summary exists. The block remains permanently `INVOKED_RETIRED`; do not retry, reuse, or infer strength or game-total thinking time from this partial run. No outcome fields were inspected.

## Integrity evidence

- Preregistration: `M-988_fast_ml_instrumented_bridge_preregistration.md`
- Freeze: `M-988_freeze.json`
- Launcher record: `M-988_official_launch.json`
- Progress log: `M-988_official_panel_stdout.log`
- Failure traceback: `M-988_official_panel_stderr.log`
- Partial helper telemetry: `M-988_official_helper_trace.jsonl`
- Smoke gate: `M-988_smoke_98800001_integrity.json`
- No official `results.json` and no official `process_status.json` were produced.

The bridge tests/build and focused callback/provenance tests passed before the run. The official panel failure is an opponent subprocess execution failure, not evidence for or against the Mitsake candidate. No engine defaults changed.
