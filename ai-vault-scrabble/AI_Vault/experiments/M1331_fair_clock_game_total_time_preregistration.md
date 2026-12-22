# M1331 preregistration — fair-clock game-total-time parity confirmation

## Question and scope

Does the M1330 exact-preserving sole-feasible rollout skip reproduce the control's action/RNG trajectories across full Macondo games and reduce actual Mitsake game-total decision time under the same fair 2,000ms per-decision clock? This is an engineering efficiency confirmation only. Outcomes/spread are recorded for game integrity and will not be interpreted as playing-strength evidence, because both arms must make identical Mitsake decisions.

M1322 tested the same broad sole-feasible optimization on only 16 fresh clusters and found a 20.37% point time reduction but its paired game-total time CI crossed zero; it failed the prospective 10% + upper-CI-below-zero time gate. M1321 and M1330 independently verified action/RNG parity and local savings. M1331 is a fresh 40-cluster efficiency replication to resolve the underpowered whole-game time result; no M1322/1321/1330 seed or game is reused.

## Arms, opponent and clocks

- **Control:** current native SearchAgent 6 candidates × 4 independent trials, depth 1, equity pool, guarded score rule, skip flag false.
- **Candidate:** identical configuration and flag true, which only skips rollout computation when static rank one is the sole score-feasible root; it preserves all 24 Python RNG rack-sampling draws.
- Both arms: pinned Macondo Zig v1.0.8+NWL23 `go auto`, local Macondo-TF model, NWL23, WESPA double settlement, four Mitsake workers and four Macondo SIU/ONNX workers, 2,000ms requested per decision and 2,050ms audited maximum, same hardware and matched seat-swapped deal clusters. `--preserve-agent-racks` keeps initial racks fixed across seat reversals.
- Measure each arm's actual SearchAgent game-total decision wall time from audited turns, plus whole-tree CPU separately. Record Macondo decision time separately. Helper watchdog is not thinking time.

## Seeds and invocation

Reserve smoke seed 20303050 and main block 20303010–20303049 in `docs/plan/benchmark-seeds.md` as `RESERVED_NOT_INVOKED` before running any game. Smoke runs one seat-swapped cluster (two games/arm) only to validate arm configuration, fresh deals, legal replay, clock, action telemetry and candidate flag. Mark the smoke block `INVOKED_RETIRED` before its first game; never reuse it.

After both smoke audits pass, mark the main block `INVOKED_RETIRED` before control starts. Run exactly 80 games per arm (40 seat-swapped clusters) once each. No retries, substitutions, outcome peeking between arms, or reuse if any integrity gate fails. Consume the main block only after both panels, blind audits and aggregate summary succeed; otherwise leave it invoked-retired.

## Frozen analysis and decision

Primary measure is paired per-cluster candidate-minus-control SearchAgent game-total decision time. Report mean and cluster-bootstrap 95% CI, total and mean time per arm, ratio, game-count/clock audits, action/RNG parity, and actual Macondo time. Keep the M1322 performance threshold unchanged: mean candidate time reduction at least 10% and the 95% CI upper bound for candidate-minus-control total time below zero. Exact shared-state Mitsake action parity is a hard gate; any changed action/RNG state or illegal/over-clock game stops strength interpretation and closes the integrity route.

If the time gate passes, retain the optimization as opt-in pending a separate adoption decision. If it fails, keep the option off and close without repeated panels on this mechanism absent new evidence. Regardless of result, no W/D/L or spread superiority claim and no champion default change are permitted by M1331.

## Integrity and reproducibility

Before first game, freeze source, compiled native extension, local Macondo binary/model, harness, configuration and output paths. Validate both arm identities and absent outputs. Audit all games blind for legal replay, matched deals, seat, turns, configured flags, per-decision elapsed caps, and complete game-total telemetry. Compare search action/RNG trajectories on shared public decisions. Preserve any pre-existing unrelated work and stage only M1331-owned files. No cloud transfer, service calls, or word-bearing NWL23 artifacts.
