# Session 52 — SC1-close EX-045 runtime STOP

**Date:** 2026-10-17  
**git:** `f55bba23cdef6c55f89adc533834a3d698c8dd60` (dirty: tasks, vault, scripts)

## Done

- **SC1-1–SC1-3:** Bootstrap, EX-045 prereg + seeds, `scripts/ex045_depth2_rust.py` + tests
- **SC1-4:** Profile rust ratio **0.638** ≤ 2.05 — `EX-045_depth2_rust_profile_results.md`
- **SC1-5:** Probe STOP_AT_RUNTIME_GATE conservative **3157 s** — `EX-045_depth2_rust_probe_results.md`
- **SC1-6/7/9:** Skipped per gates
- **SC1-8:** D-045 NO_ADOPT
- **SC1-10:** HALT report below

## Commands (rust, project venv)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/ex045_depth2_rust.py --stage profile ...
.\.venv\Scripts\python.exe scripts/ex045_depth2_rust.py --stage probe ...
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

## Gates

- pytest (venv): **285 passed**, 1 skipped (session end)

`LOOP|status=HALTED|reason=runtime|open_tasks=0|initiative=SC1-close`

`DONE|SC1-close|result=HALT_runtime|decision=D-045|tests=pytest_285_pass|experiment=EX-045|artifacts=AI_Vault/experiments/EX-045_depth2_rust_*;DECISION_LOG.md#D-045|next=new_EX_lower_depth2_cost|src=session52`

### Plain language summary

We tried to close **P1 / SC-1** by testing **depth-2 search** (one extra rollout ply) against the current champion **depth-1** bot, all on the **Rust engine** path you asked for, with fresh seeds starting at `20261761`.

A quick **three-position profile** passed easily (depth-2 was not dramatically slower on those fixtures). The required **timing probe** (four games at depth 1 plus four at depth 2) projected a full paired 40-game study at about **53 minutes** on the conservative formula, above the vault **20-minute** ceiling. We **stopped there**, as preregistered: no 10-game prefix, no 40-game adoption panel, and **no strength claim** for depth-2. Champion defaults stay **depth 1**. Open-source Macondo retests were not started (OSS gate still closed).

### What you should do next

1. **Do not rerun EX-045** at `rollout_depth=2` and cap 2500 ms without a **new `EX-###`** and prereg; `D-045` records STOP_AT_RUNTIME_GATE.
2. **Pick the next hypothesis** if you still want depth-2: e.g. lower `rollout_depth_ms_cap`, fewer candidates/trials, or a cheaper second-ply generator — each needs its own runtime probe on **new** seeds.
3. **Keep using** `.venv\Scripts\python.exe` and `SCRABBLE_ENGINE=rust` for long runs so the native wheel matches the repo (system Python can load a stale `scrabble_native`).
4. **Say if you want EX-046 OSS prefix anyway** (overrides default); otherwise SC-2 stays blocked until a future internal prefix passes SC-INT.
5. **To resume SC1-close:** only after you choose a new experiment id and update `tasks/todo.md` / prereg — this initiative HALTED at SC-RUN, not at SC-1 strength bar.
