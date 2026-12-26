# M1375 closeout — outcome-model root transfer with selective deepcopy

## Result

M1375's clone safety check passed: memo-seeded `deepcopy` matched normal `deepcopy` for game fields and RNG state, with source/sibling isolation, while sharing the same lexicon identity. The formal smoke had one eligible root and 58.6 ms decision latency. The outcome-blind pilot had 24/24 eligible roots, six changed actions (25.0%), p50/p95/max 81.1/160.3/163.0 ms, and passed its frozen feasibility gate.

The registered 96-root paired terminal screen completed on 96/96 roots. Candidate changed 55 actions (57.3%). Baseline W/D/L was 52/0/44; candidate was 54/1/41. Mean paired match-point delta was +0.0260/root (20,000-root-bootstrap 95% CI [-0.0469,+0.0990]); mean spread delta +12.33 (95% CI [-94.25,+139.625]). Registered external-advance threshold +0.05 and CI lower >0 both failed. No external match or production change is authorized by this result.

Decision p50/p95/max was 76.1/139.9/158.9 ms, within the preregistered 2,000/2,050 ms limits. Against M1374's otherwise same frozen decision pipeline, p95 fell from 123,983.6 ms to 139.9 ms (~886x); this isolates the shared lexicon deepcopy bottleneck. It establishes feasibility and choice activation, not strength.

## Artifacts

Preregistration/source freeze: `M1375_root_action_transfer_preregistration.md`, `M1375_source_freeze.json`. Runner and selector: `M1375_run.ps1`, `mitsake/scripts/m1375_root_action_transfer.py`. Results: `M1375_registered_smoke.json`, `M1375_pilot.json`, `M1375_results.json`. The earlier 39.8 ms implementation smoke used seed 137519999 before source freeze and was excluded from all gates.
