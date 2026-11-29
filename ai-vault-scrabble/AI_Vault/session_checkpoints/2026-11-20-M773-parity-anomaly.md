# Checkpoint: M773 parity anomaly

## Authority and durable state

Active owner directive: `docs/plan/mitsake-integration-efficiency-mission.md`; established-method integration and efficient playing strength against pinned Macondo v0.13.9 SIMMING take priority. The open-ended family/QD route remains suspended. Preserve current champion/defaults and all pre-existing dirty work. No commits or pushes. User requested no routine chat updates; report only major milestones.

## M771/M772

- M771 observed 450/450 direct-handle fixture processes, but no process lifetime below 28.2 ms; the sub-10-ms miss mechanism remains untested. Poll CPU was 80.6% of direct-handle CPU.
- M772 opt-in retained-handle telemetry matched five SIMMING fixture outputs and timeout behavior, but totaled 303.25 CPU seconds against a frozen 30-second cap; its runner omitted enforcement. Disposition is resource-invalid, regardless of raw JSON `PASS`.
- M770 remains stopped below minimum valid clusters; outcomes unopened; seeds 20297272-20297303 retired. Next official seed 20297304.

## M773

- Preregistered a 180 CPU-second per-helper watchdog plus fresh fixture parity and timeout controls; froze 11 inputs before invocation.
- The first fixture had identical return code and stderr, but parsed plays and stdout hashes differed between traced and untraced SIMMING. Direct trace valid, 27.4375 CPU seconds / 2.301 seconds wall, CPU cap not fired.
- Runner stopped on the first preregistered mismatch. The other four pairs and CPU-watchdog/timeout controls were not run. No final measurement JSON exists; raw files are `experiments/M-773-pair-0.json` and `M-773-call-0.jsonl`.
- Pinned Macondo source defaults to `runtime.NumCPU()` simulation threads and derives a separate RNG stream per thread. Scheduling-dependent sample order is plausible but unproven. M773 does not validate the watchdog or establish instrumentation parity.

## Next action: M774 diagnosis

Preregister a fresh multi-thread repeatability diagnosis before new execution. For two fresh CGP fixtures, run two trace-off and one trace-on call with `MACONDO_BOT_SIM_THREADS=1`, identical helper seed and all other helper-visible inputs. Preserve parsed actions and stdout/stderr hashes. This separates single-thread call-path parity from multithread scheduling variation. Include the busy-loop CPU cap and timeout controls that M773 never reached. Set and enforce bounded per-call CPU/wall limits. If single-thread parity passes, use invocation-input equality and direct call-to-record completeness?not exact multi-thread move identity?as the telemetry integrity gate for later confirmation.

## Frozen commands and restrictions

M773 source freeze is `experiments/M-773_source_freeze.json`; prereg and runner are preserved. Do not rerun M773 or reuse its exposed fixture. M770 seed block remains retired; no result inspection. Champion/defaults unchanged. Reconstruct all subsequent state from this checkpoint and current repository files.
