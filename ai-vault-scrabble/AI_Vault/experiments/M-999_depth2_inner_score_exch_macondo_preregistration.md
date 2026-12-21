# M-999 — phase-2 paired Macondo: depth-2 inner `score_exch` vs `score`

**Status:** PREREGISTERED **before** any M-999 official-seed reservation, registry mutation, panel invocation, or strength analysis. Documentation and runner registration only at route open; **no engine behavior or source edits** at registration time.

## Why M-999 exists (not a post-result criterion change)

| Prior artifact | Disposition | M-999 reuse policy |
| --- | --- | --- |
| **M-998 phase 1** | Local screen **GATES_PASSED** | **Eligibility evidence only:** `M-998_profile.json` / `M-998_profile.md`; fixtures **99810007–99810117**; activation **12/12**, action change **4/12**, wall geo **0.9667768**, worst **1.4240562**; focused **3** Rust + **9** pytest pass. Not Macondo strength. |
| **M-998 phase 2** | **INTEGRITY STOP** before first game | Block **20301095–20301194** permanently **INVOKED_RETIRED**; baseline arm exit **1** (`PYTHONPATH` omitted `isolated_native_site`); no outcomes. Closeout `M-998_phase2_integrity_stop.md`; audit `M-998_integrity_audit.json`. **Never** reuse that block or treat M-998 phase 2 as measured FAIL/PASS. |
| **M-969** | Integrity stop (same mechanism family) | Block **20299875–20299974** **INVOKED_RETIRED**; no strength posterior. |
| **M-968** | Strength **FAIL** on `score` inner eval | Seeds **20299775–20299874** retired; baseline arm definition unchanged here. |

**M-999** repeats the **prospectively frozen** M-998 phase-2 **match settings and advance gates** under a **new ID**, **corrected panel runner env wiring**, **repeated full source JSON/tree audit before invoke**, and block **20301195–20301294** (**planned, not reserved** at registration).

## Mechanism (unchanged from M-998)

- **Treatment:** opt-in `depth2_inner_eval=score_exch` (inner simulation exchanges when keep-leave strictly beats max-score play equity; **bag ≥ 7**).
- **Control:** `depth2_inner_eval=score`.
- **Only** inner eval differs; same candidate worktree/build as M-998 phase-2 source freeze (`M-998_phase2_source_freeze.json` bundle hashes; M-999 freeze `M-999_phase2_source_freeze.json`).

**No** champion promotion or production default from this route.

## Pre-registration collision scan (official block)

Exact full-tree text scan (no-ignore, excluding allowlisted route docs) for official seeds **20301195–20301294** at route open: **no hits**.

Repeat **immediately before** reservation and invoke: full experiment-directory JSON seed collision scan plus recursive full-tree scan in `M-999_run_panel.py` (`--validate-only`).

Local fixture seeds **9981xxxx** remain diagnostics only and are **not** part of this block.

## Frozen paired Macondo court (phase 2 only)

Invoke only after: (1) M-998 phase-1 eligibility on file; (2) complete M-999 phase-2 source freeze hash verification; (3) `--validate-only` pass; (4) lifecycle row **20301195–20301294** `RESERVED_NOT_INVOKED` immediately before first arm.

| Item | Frozen value |
| --- | --- |
| Official seeds | **20301195–20301294** (**100** clusters; **planned, unreserved** at prereg) |
| Games | **200** per arm; **two** seat-swapped games per cluster; shared seeds across control/treatment |
| Control | `depth2_inner_eval=score` |
| Treatment | `depth2_inner_eval=score_exch` |
| Opponent | Pinned Macondo **v0.13.9** `SIMMING_BOT` / **`macondo-elite`** / NWL23 / WESPA |
| Workers | **1** each side |
| Ceilings | Matched **5000 ms** per decision |
| Search package | Depth **2**; **12** candidates × **8** trials; `equity_score_union`; `max_score` reply; **spread** objective; `uniform` allocator and rack model; **legacy** rollout utility |
| Wrapper | `mitsake/scripts/m962_outcome_blind_panel.py` (outcome-blind) |
| Native | Isolated `isolated_native_site` `.pyd` only (not shared venv site-packages) |

**Report:** paired cluster mean spread Δ with two-sided **95% Student-t** CI (cluster level); final-score W-D-L and match points; whole-game decision wall accounting.

**Advance strength finding only if:** mean paired spread Δ **≥ +8**, two-sided 95% cluster Student-t CI **lower bound > 0**, and mean paired match points **> 0**. **No** default or promotion claim from this route alone.

## Runner and environment (prospective fix vs M-998)

`M-999_run_panel.py` must set **`PYTHONPATH`** to `isolated_native_site` **then** worktree `mitsake` (OS path separator) and **`PYO3_PYTHON`** to the pinned shared interpreter **before** `m962` worktree configuration. Frozen env recorded in `M-999_phase2_source_freeze.json` must match resolved invoke-time values.

## Artifacts (planned)

- Freeze: `M-999_phase2_source_freeze.json` (source bundle hashes align with M-998 phase-2 freeze).
- Runner: `M-999_run_panel.py`.
- Panel outputs only after reservation + invoke under separate launch record.

## Limitations

- Twelve local midbag positions are development screening, not independent Macondo confirmation.
- M-998 phase-2 integrity stop provides **no** competitive posterior.
- Planned block is **not** in `docs/plan/benchmark-seeds.md` until pre-invoke reservation.