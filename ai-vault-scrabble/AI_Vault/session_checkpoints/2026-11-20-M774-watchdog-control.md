# Checkpoint: M774 parity diagnosis and M775 watchdog test

## Mission and constraints

Owner directive `docs/plan/mitsake-integration-efficiency-mission.md` remains active. Aim at established-method integration and a fair competitive strength/time result against pinned Macondo v0.13.9 SIMMING. Open-ended QD/family rotation suspended. No champion/default changes or commits/pushes. User requested no routine chat updates. Preserve all unrelated dirty work.

## Seed/champion state

M752 remains opt-in with no promotion. M770 outcomes stay unopened; seeds 20297272-20297303 retired. Next fresh official seed is 20297304. M771-M774 used no official seeds.

## Process census and direct telemetry

- M771: 450/450 fixture processes observed by direct handles and sampler; no actual process lifetime below 28.2 ms, so sub-10ms risk untested. Poll CPU captured 80.6% of direct handle CPU.
- M772: five multi-thread SIMMING fixture pairs and timeout behavior matched, but summed direct CPU 303.25s breached preregistered 30s cap, and runner did not enforce it. Overall invalid/resource-bound failure.
- M773: first multi-thread pair had same exit code/stderr but different parsed move/stdout. Valid direct process record: 27.4375 CPU seconds/2.301s wall. Stop preregistered. Four pairs and watchdog controls not run.
- M774: two synthetic empty-board NWL23 positions each had two repeatable trace-off SIMMING outputs and matching trace-on output/env digest with `MACONDO_BOT_SIM_THREADS=1`. H1 passed on these two positions. Python busy-loop CPU control consumed only 0.046875 CPU seconds over 10.019s wall; CPU limit did not fire; wall timeout stopped it. Runner stopped, so timeout parity controls did not run. M774 watchdog status unverified; no resource cap breach.

Artifacts: M771/M772/M773/M774 dispositions, source freezes, raw measurements and per-call traces under `AI_Vault/experiments/`. No M774 aggregate measurements JSON because runner stopped at CPU-control failure.

## Next action M775

Preregister a small isolated native Rust CPU-watchdog control, compile/freeze source and binary before launch, then verify the `macondo_client._run_traced_helper` watchdog terminates a native busy loop near its 0.25s process-CPU cap. Include a separate traced/untraced timeout control. Do not rerun M773/M774 fixtures. If watchdog mechanics pass, next use a fresh seed-block confirmation with call-to-direct-trace completeness and no exact move-parity requirement under default multi-thread SIMMING; per-run invocation config and legal responses must remain valid.

## Reproduction

M774 prereg/freeze command is preserved in `M-774_source_freeze.json`; do not rerun. M775 must have its own preregistration, runner, source freeze and unique output directory before execution. Continue from current tasks routing, not historical prompts.
