# M582 results: opt-in recovery from cooperative empty-root cutoff

**Disposition:** functional screen passes when evaluated using the actual recovery trigger; no strength inference. See `M-582_analysis_amendment.md` for the runner's aggregate-flag correction.

The eight M581 states completed in both arms. All 16 returned actions were legal, all controls matched their M581 actions, no treatment returned exchange/pass while legal plays existed, and the maximum full decision took 576.078 ms against the 6,000 ms diagnostic deadline.

Recovery actually fired in two states, identified by the Python fallback recording the exact legal root count. Both selected the exact highest static-equity move from the full Python root set. Five states that had not needed a fallback in M581 retained their prior treatment action exactly. In the third state that had fallen back in M581, the timed native call returned a play on this rerun, so the recovery branch did not fire; its timing-sensitive result is preserved as a non-replication of the trigger.

The narrow opt-in recovery prevents the demonstrated empty-root exchange fallback when it fires. It does not address partial-but-nonempty root lists, response-stage interruption, ordinary-clock prevalence, or playing strength. `search_cooperative_movegen_deadline` remains disabled by default; EX-182/champion unchanged.

Reproduction: `mitsake/.venv/Scripts/python.exe scripts/m582_cooperative_empty_root_recovery.py --output-json ../ai-vault-scrabble/AI_Vault/experiments/M-582_cooperative_empty_root_recovery.json` from `mitsake/`.

