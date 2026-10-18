# Implementation plan: S3 — OSS hardening + rust depth-2 mechanism

## Overview

**Initiative id:** `S3-oss-harden`  
**Spec:** [`docs/spec/strength-phase-s3.md`](../docs/spec/strength-phase-s3.md)  
**Capability map:** [`docs/spec/CAPABILITY-MAP-strength-s3.md`](../docs/spec/CAPABILITY-MAP-strength-s3.md)  
**Quality contract:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Task list:** [`todo.md`](todo.md)  
**Prior exit:** P1-OSS / EX-048 (**D-048**), EX-047 STOP (**D-047**) — [`archive/p1-oss-todo-done.md`](archive/p1-oss-todo-done.md) (to be archived from current todo)

**Goal:** (1) Statistically firmer Macondo lead on **new** seeds (**EX-049**). (2) Quackle opponent spike. (3) Rust **depth-2** rollout path for future strength EX without Python SC-RUN failure.

## Starting evidence (do not re-litigate)

| Fact | Source |
| --- | --- |
| Macondo EX-048 prefix **+11.5**, main **+24.1** (rust champion) | `EX-048_oss_baseline_rust_results.md`, **D-048** |
| EX-047 depth-2 @ 1200 ms cap SC-RUN **FAIL**; Δspread **−18.25** on probe | `EX-047_depth2_cap_rust_probe_results.md`, **D-047** |
| Depth-2 on rust uses **Python** rollout today | `agents.py` `_rust_rollout_eligible` depth==1 only |
| Quackle not run | `benchmark-opponents.md` |
| Forbidden / used seeds | `benchmark-seeds.md` |

## Architecture decisions

1. **EX-049** = Macondo panel only (no kwargs change); new seed block **20261901+**, **40 games** default for CI lower bound target.
2. **EX-050** (planned, not started in S3 slice 1) = first **strength** study using rust depth-2; requires **S3-D2** mechanism + SC-RUN probe in its own prereg.
3. **Quackle** = spike first (`benchmark-opponents.md` + optional script stub); prefix only if ENABLE-fair protocol is documented.
4. Optional harness tweak: `ex043_macondo_panel.py` accepts `--experiment-id` so JSON `experiment_id` matches vault (EX-048 JSON still says EX-043).
5. Archive completed P1 todo to `tasks/archive/p1-oss-todo-done.md` when S3 tasks are active.

## Dependency graph

```text
S3-0  Spec approval record (DECISION_LOG or checkpoint)
  └── S3-1  Archive P1 todo + bootstrap read
        ├── S3-2  EX-049 prereg + seeds
        │     └── S3-3  EX-049 Macondo 40-game run + results md
        ├── S3-4  Quackle spike (doc + smoke or HALT)
        └── S3-5  Rust depth-2 design note (fixtures, cap behavior)
              └── S3-6  Implement rust depth-2 + parity tests
                    └── S3-7  agents.py rust eligibility depth==2
S3-8  Checkpoint + pytest + vault registry updates
```

**Parallel:** S3-4 can run alongside S3-2 after S3-1; S3-5–S3-7 sequential.

## Standard gates (every implementation iteration)

```text
cd ai-vault-scrabble
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q
```

OSS runs: `$env:SCRABBLE_ENGINE='rust'`, cite artifact path and wall in results md.

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| EX-049 CI still crosses 0 | High | Preregister HALT; do not cherry-pick seeds; consider 60-game **EX-051** later |
| Quackle ENABLE mismatch | Med | Spike only; no strength claim |
| Rust depth-2 scope creep | High | S3-D2 = parity + eligibility only; strength in EX-050 |
| Macondo JSON experiment_id drift | Low | S3-2b optional CLI flag |

## Forbidden

- Rerun EX-048 seeds for “confirmation.”
- Python-only depth-2 paired panel as adoption path without new prereg.
- EX-036 `max_equity`, HY-001 retune, forbidden seeds.

## Human approval

**Spec:** `docs/spec/strength-phase-s3.md` — **pending approval** (2026-10-18).  
**Implementation:** Do not start **S3-2** (long runs) or **S3-6** (native code) until spec is approved in-thread.

---

## Archive: P1-OSS (COMPLETE)

See session checkpoint `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-10-17-session53-ex048-oss-pass.md` and completed tasks in `archive/p1-oss-todo-done.md`.
