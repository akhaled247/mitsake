# 2026-11-16 checkpoint: M671 frozen and ready for screen

## Authority and current state

- Active objective: improve Mitsake on fair NWL23 Macondo engine panels; no default/champion change without the established adoption gate. Formal EX-182 remains unchanged.
- Champion: `champion-guarded-legacy-depth1` (Rust depth 1, 6 candidates x 4 trials).
- M670 disposed at its preregistered exact-reference feasibility failure; no held-out labels were opened.
- M671 is a champion-relative exploration/adoption diagnostic for current-checkout E4+S8 settings, not formal EX-182. Historical M595/M596 source snapshots are unavailable and current source hashes differ, so inference is limited to the frozen current implementation.
- Primary family: Root candidate generation/action support; substantive-family streak = 1. After M671 disposition, form a new three-family slate before another hypothesis.
- No M671 panel data or outcomes existed at this checkpoint.

## Frozen procedure

Preregistration: `experiments/M-671_champion_relative_e4s8_preregistration.md`. Implementation/runtime freeze: `experiments/M-671_implementation_freeze.json`, SHA-256 `e6f66f13873c2dadc906b5044c0accf36297e0679ce98ee31ec578da1f5c3b9b`, 52 files. Preflight record: `experiments/M-671_preflight_validation.md`. Seed reservation: `experiments/M-671_seed_reservation.md`.

Focused analyzer tests (3), E4+S8 mechanism tests (2), existing Rust/Python parity suite (20), added E4+S8 parity test (1), Python compilation, CLI smoke, and freeze/source verification all passed as detailed in the preflight record. Both registered seed ranges passed shared-ledger validation.

- Screen: seeds 20296128-20296132, five paired games per arm; maximum stage wall 7,200s.
- Conditional confirmation: seeds 20296133-20296152, 20 paired games per arm; maximum stage wall 14,400s. Use only if screen integrity passes and futility does not trigger.
- Next fresh external seed: 20296153. Do not retry/reuse any launched stage.
- Screen futility: all five treatment spreads negative and mean <= -40; if triggered, confirmation retires unused. Confirmation pass: paired mean >= +8 and t95 df19 lower CI > 0. Apply the exact analyzer; do not alter frozen criteria.

## Exact continuation

From `C:\GitHub\scrabble\mitsake`, execute once:

```powershell
.venv\Scripts\python.exe scripts/m671_run.py screen
.venv\Scripts\python.exe scripts/m671_analyze.py screen
```

The first command may run up to two hours. Do not launch confirmation until the analyzer writes a valid authorization artifact. If authorized, execute once:

```powershell
.venv\Scripts\python.exe scripts/m671_run.py confirm
.venv\Scripts\python.exe scripts/m671_analyze.py confirm
```

On any run failure/timeout, preserve all outputs and retire the entire stage block; follow the analyzer/run manifest integrity procedure and do not retry. Archive a disposition and update seed ledger, registry, family streak, routing, and checkpoint after analysis. Do not inspect or tune against M669 held-out, M666 unopened, M667 closed, or any prior M595/M596/M598/M599 cohort.

No source changes are permitted to files in the implementation freeze. No commit, push, default change, or champion promotion has occurred. Workspace has extensive pre-existing user work; preserve it.
