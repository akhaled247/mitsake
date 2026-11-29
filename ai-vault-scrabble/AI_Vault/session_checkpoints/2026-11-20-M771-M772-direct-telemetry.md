# Checkpoint: M771 process census and M772 direct helper telemetry

## Authority and champion

The active owner directive is `docs/plan/mitsake-integration-efficiency-mission.md`: integrate established methods and demonstrate competitive strength with lower per-game time against pinned Macondo v0.13.9 SIMMING. The open-ended QD/family rotation remains suspended. Preserve current champion and production defaults. No commit or push. User requested no routine chat progress updates; communicate only major milestones.

## Verified baseline and seed state

M752's opt-in 16-worker package remains the candidate, with no promotion. M770 stopped after 26 valid clusters because its sampled helper count was 22 for 23 calls at seed 20297298; its outcomes were never opened or analyzed. Retire all M770 seeds 20297272-20297303. Next fresh official seed remains 20297304. M771/M772 used no Macondo seeds.

## M771

- Artifacts: `experiments/M-771_disposition.md`, preregistration, amendment, direct measurements, spawn/child/poll JSONL, source freeze, WMI preflight, and checkpoint predecessor.
- Exact census: 450/450 children launched, normally exited, directly timed and observed by the 10-ms sampler; zero PID collisions; frozen hashes matched.
- Critical limit: assigned 1/5/10-ms execution strata had actual lifetimes 28.2/32.0/36.4-ms minima. Sub-10-ms process-miss hypothesis remains untested. Poll CPU was 80.6% of direct-handle CPU overall. Do not attribute M770's discrepancy to one cause.

## M772

- Direct opt-in retained-Popen-handle `GetProcessTimes` instrumentation implemented in `mitsake/scrabble_engine/macondo_client.py`; ordinary untraced `subprocess.run` path is unchanged. Runner: `mitsake/scripts/m772_direct_helper_telemetry.py`.
- Five fresh-to-this-screen fixture pairs passed exact parsed-play, stdout/stderr-hash, exit-status and lifecycle/CPU-record parity; timeout parity passed. Frozen inputs verified.
- **Overall M772 is resource-invalid:** traced helper CPU summed to 303.25 seconds, breaching its preregistered 30-second maximum. Runner did not enforce the CPU cap, so raw machine status PASS is not the registered disposition. No strength claim. See `experiments/M-772_disposition.md`.
- First runner invocation failed at import before any child; amendment 01 repaired sys.path and froze new inputs. It is preserved.

## Next action

Before official-seed confirmation, preregister and execute a fresh held-out telemetry validation with a calibrated, enforced resource bound and direct call-to-trace completeness check. Keep M752 algorithm unchanged. Then, only if that gate passes, freeze the new instrumented confirmation package and reserve a fresh Macondo seed block beginning at 20297304. Do not reuse M770 seeds or open its outcomes. Preserve all currently dirty files.

## Exact recent commands

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe scripts\m771_process_census.py --execute --out ..\ai-vault-scrabble\AI_Vault\experiments\M-771_measurements.json
.\.venv\Scripts\python.exe scripts\m772_direct_helper_telemetry.py --execute --freeze ..\ai-vault-scrabble\AI_Vault\experiments\M-772_source_freeze.json --out ..\ai-vault-scrabble\AI_Vault\experiments\M-772_measurements.json
```

Do not rerun either command over existing frozen outputs.
