# M795 continuation checkpoint — first-cluster resource stop

## Owner state

The owner explicitly paused the open-ended research goal. Do not continue experiments until the goal is resumed. Repository logs remain the durable state.

## Verified M795 state

- Six-ply parallel continuation is implemented behind the opt-in adaptive late-depth setting; defaults/champion unchanged.
- Fixed-world serial/parallel parity passed at depths 2/4/6 across bag counts 2-7, including a blank-first draw world. Tile histogram checks run after every simulated ply. Forced interruptions at plies 1-6 returned no partial values; serial RNG rollback/legal fallback and actual parallel zero-cap legal fallback passed.
- `cargo fmt --check`, `cargo check`, release PyO3 build, and `mitsake/tests/test_depth2_rollout.py` passed (110 tests).
- M795 seedless pilot passed 12-state feasibility: six eligible states dispatched depth 6 and completed trials, controls dispatched depth 2, all actions legal, 0 cap/fallback, 0 over-250ms overruns, all 16 requested workers active, one late selected move changed.
- Pinned source freeze `experiments/M-795_source_freeze.json` has 29 input hashes. Zero-game exact-command preflight passed. Reservation was created only after these gates.
- Collection invoked seed 20297469 once. Its control arm passed; adaptive arm hit the registered watchdog and lacked a complete panel. First-integrity-failure rule stopped collection. No aggregate/outcome analysis was run.
- Retire the full reserved block 20297469-20297476, including uninvoked seeds. Next fresh official seed: 20297477. Reservation status is recorded as retired.
- Adaptive process record reports 9,898 seconds against a nominal 900-second arm watchdog; cluster elapsed reports 10,121 seconds. This discrepancy needs a diagnostic audit before any new match attempt. Helper trace covered 22/22 calls; no complete adaptive panel exists.
- No strength claim; M795 hypothesis remains untested. No source freeze inputs should be changed or the aggregate run.

## Resume point

1. Read `experiments/M-795_disposition.md` and inspect only resource/integrity fields in `M-795_data/20297469` and `M-795_startup_logs`; do not inspect or aggregate game outcomes.
2. Diagnose why the arm watchdog's recorded elapsed time diverged from its 900-second threshold and why the parent recorded a 10,121-second cluster duration. Use saved monotonic/filetime/process data and a bounded synthetic timer check.
3. Reassess whether six-ply's match-level resource cost can fit the frozen competitive court. If a revised package is justified, preregister it afresh, preserve all retired seeds, and reserve only after new correctness/feasibility, source freeze, and zero-game preflight.
4. Preserve M752/champion and production defaults until the authoritative promotion gates pass.

Exact historical commands and artifacts are recorded in `experiments/M-795_source_freeze.json`, `M-795_seed_reservation.json`, `M-795_collection_progress.jsonl`, `M-795_data/`, and `M-795_startup_logs/`. No commit or push.

## Reproduction commands

Run from `mitsake/` with the existing `.venv`:

```powershell
cargo fmt --check --manifest-path scrabble_native/Cargo.toml
cargo check --manifest-path scrabble_native/Cargo.toml
.venv\Scripts\python.exe -m maturin develop --release
.venv\Scripts\python.exe -m pytest tests/test_depth2_rollout.py
.venv\Scripts\python.exe ..\ai-vault-scrabble\AI_Vault\experiments\m795_six_ply_seedless_pilot.py
.venv\Scripts\python.exe scripts\m795_run_cluster.py --preflight --seed 20297469 --artifact-dir ..\ai-vault-scrabble\AI_Vault\experiments\M-795_data
.venv\Scripts\python.exe scripts\m795_run_all.py --execute
```

The final collection command is historical and must not be rerun: its reservation is retired and the collector refuses to overwrite its existing artifacts. Do not run `scripts/m795_aggregate.py`; no integrity-complete collection exists.
