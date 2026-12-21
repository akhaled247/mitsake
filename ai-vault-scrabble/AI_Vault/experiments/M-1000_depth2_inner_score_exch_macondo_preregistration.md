# M-1000 — phase-2 paired Macondo: depth-2 inner `score_exch` vs `score` (10 s court)

**Status:** PREREGISTERED **before** any M-1000 official-seed reservation, registry mutation, panel invocation, or strength analysis. Route opened after **M-999 phase-2 INTEGRITY STOP** only; **no** M-999 strength outcomes or criteria were inspected when defining this route.

## Why M-1000 exists (not a post-result criterion change)

| Prior artifact | Disposition | M-1000 reuse policy |
| --- | --- | --- |
| **M-998 phase 1** | Local screen **GATES_PASSED** | **Eligibility evidence only:** `M-998_profile.json` / `M-998_profile.md`; fixtures **99810007–99810117**. Not Macondo strength. |
| **M-998 phase 2** | **INTEGRITY STOP** (pre-game `PYTHONPATH`) | Block **20301095–20301194** **INVOKED_RETIRED**; closeout `M-998_phase2_integrity_stop.md`. |
| **M-999 phase 2** | **INTEGRITY STOP** (nonempty Macondo `context_error` at decision 0, first game) | Block **20301195–20301294** **INVOKED_RETIRED**; no outcomes; closeout `M-999_phase2_integrity_stop.md`. **Not** FAIL/PASS on spread. |
| **M-968** | Strength **FAIL** on `score` inner eval | Baseline arm definition unchanged here. |

**M-1000** repeats the **same engine candidate** (`depth2_inner_eval=score_exch` vs `score`) and **the same strength advance gates as M-999** under a **new prospective 10 s** matched-ceiling court, **wrapper diagnostic** for exact `context_error` text (no engine behavior change), fresh block **20301295–20301394** (**planned, unreserved** at registration).

## Mechanism (unchanged)

- **Treatment:** opt-in `depth2_inner_eval=score_exch` (inner simulation exchanges when keep-leave strictly beats max-score play equity; **bag ≥ 7**).
- **Control:** `depth2_inner_eval=score`.
- **Only** inner eval differs between arms; source freeze `M-1000_phase2_source_freeze.json` (same worktree/native build as M-999 except **diagnostic-only** `m962_outcome_blind_panel.py` message).

**No** champion promotion or production default from this route.

## Pre-registration collision scan (official block)

Exact full-tree text scan (no-ignore, excluding allowlisted route docs) for official seeds **20301295–20301394** at route open: **no hits**.

Repeat **immediately before** reservation and invoke: experiment-directory JSON collision scan plus recursive full-tree scan routed in `M-1000_run_panel.py` (`--validate-only` only at open; **do not** run validator in registration step unless explicitly invoked later).

Local fixture seeds **9981xxxx** remain diagnostics only.

## Frozen paired Macondo court (phase 2 only)

Invoke only after: (1) M-998 phase-1 eligibility on file; (2) complete M-1000 phase-2 source freeze hash verification; (3) `--validate-only` pass; (4) lifecycle row **20301295–20301394** `RESERVED_NOT_INVOKED` immediately before first arm.

| Item | Frozen value |
| --- | --- |
| Official seeds | **20301295–20301394** (**100** clusters; **planned, unreserved** at prereg) |
| Games | **200** per arm; **two** seat-swapped games per cluster; shared seeds across control/treatment |
| Control | `depth2_inner_eval=score` |
| Treatment | `depth2_inner_eval=score_exch` |
| Opponent | Pinned Macondo **v0.13.9** `SIMMING_BOT` / **`macondo-elite`** / NWL23 / WESPA |
| Workers | **1** each side |
| Ceilings | Matched **10000 ms** per decision (Mitsake `search_total_decision_deadline_ms` and `search_rollout_depth_ms_cap`; Macondo `MACONDO_BOT_DECISION_TIMEOUT_SEC=10.0`) |
| Search package | Depth **2**; **12** candidates × **8** trials; `equity_score_union`; `max_score` reply; **spread** objective; `uniform` allocator and rack model; **legacy** rollout utility |
| Wrapper | `mitsake/scripts/m962_outcome_blind_panel.py` (outcome-blind; nonempty `context_error` must log **exact** string, no board/rack/score fields) |
| Native | Isolated `isolated_native_site` `.pyd` only |

**Report:** paired cluster mean spread Δ with two-sided **95% Student-t** CI (cluster level); final-score W-D-L and match points; whole-game Mitsake and Macondo decision wall accounting.

**Advance strength finding only if (unchanged from M-999):** mean paired spread Δ **≥ +8**, two-sided 95% cluster Student-t CI **lower bound > 0**, and mean paired match points **> 0**. **No** default or promotion claim.

## Runner and environment

`M-1000_run_panel.py` sets **`PYTHONPATH`** to `isolated_native_site` then worktree `mitsake` and **`PYO3_PYTHON`** to the pinned shared interpreter before `m962` configuration. Frozen env in `M-1000_phase2_source_freeze.json`. Outcome-blind integrity; Student-t analysis; no overwrite/warmup.

## Artifacts (planned)

- Freeze: `M-1000_phase2_source_freeze.json`
- Runner: `M-1000_run_panel.py`
- Bundle: `M-1000_phase2_worktree_vs_cf6cd80.patch`, `M-1000_phase2_source_bundle.zip`

## Limitations

- Twelve local midbag positions are development screening, not independent Macondo confirmation.
- M-999 integrity stop provides **no** competitive posterior.
- Planned block is **not** in `docs/plan/benchmark-seeds.md` until pre-invoke reservation.