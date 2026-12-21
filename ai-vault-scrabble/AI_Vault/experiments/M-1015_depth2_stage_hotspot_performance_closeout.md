# M-1015 — serial depth-2 stage hotspot performance closeout

**Status:** CLOSED / GATES_FAILED / MECHANISM REVERTED.

## M-1014 duplicate stop (same session)

**M-1014** closed as **DUPLICATE OF EX-200** before any execute; see `M-1014_depth2_leave_weighted_rack_sample_closeout.md`.

## Phase 1 — profile / selection

**Method:** `diagnostic_depth2_stage_timing=True` on development fixtures **101510007–101510057**; serial **12×64** court per prereg.

**Hotspot (median time-share):** `trial_body` (**0.982** of wall); `inner_movegen` **0.942**; `cross_mask` **0.011**; `refill_draw` **0.011**.

**Frozen map applied:** `trial_body` → `search_depth2_reuse_cross_mask_buffer` (in-place `pack_cross_masks_into` on full mask rebuilds in depth-2 trial ply updates).

Artifacts: `M-1015_profile.json`, `M-1015_profile.md`.

## Phase 2 — held-out performance

**Cohort:** **101610007–101610117** (12); one execute per prereg.

| Metric | Result |
| --- | --- |
| Action parity (all positions) | **12/12** digest match control vs treatment |
| `simulations` | **768** every arm |
| Wall geomean ratio | **0.9936** |
| Wall 95% bootstrap CI | **[0.9758, 1.0079]** |
| Wall worst ratio | **1.0324** |
| CPU geomean ratio | **0.9955** |

**Gates:** wall geomean **≤ 0.95** **fail**; CI upper **< 1.00** **fail**; worst **≤ 1.25** **pass**; correctness **pass**.

**Verdict:** **NOT_SUPPORTED** — mask-buffer reuse does not clear the prospective speed gate despite small per-position jitter (best position **~0.916** wall ratio).

## Scoped revert

M-1015-only `search_depth2_reuse_cross_mask_buffer` / `pack_cross_masks_into` wiring removed from `board.rs`, `search.rs`, `lib.rs`, `agents.py`, `native_bridge.py`. Runners, prereg, profile, and performance JSON retained.

## Interpretation (not strength)

Dominant cost is **trial-body movegen** (~94% inner_movegen), not cross-mask rebuild (~1%). The selected optimization targeted the wrong sub-stage inside the preregistered `trial_body` bucket; do not infer playing strength from this screen.

## Next step

**M-1008** showed **v0.13.8 `macondo-level5-prob`** is integrity-clean for retained **M-1005** CRN partial draw (block **20301395–20301434** consumed; no Macondo support vs control on spread). **SIMMING/elite** routes remain blocked on context-deadline integrity until separately fixed.

Dominant cost is **inner trial movegen** (~94% `inner_movegen` share), not cross-mask (~1%). **`incremental_cross_masks` is closed and excluded** for follow-on local performance work: **EX-232** confirm mean **−2.35** (95% CI **−44.00, +39.30**), score rate **0.50** — **ambiguous confirm; no rung advancement** (`EX-232_incremental_crossmask_results.md`); also **M-993** parallel incremental path **NOT_SUPPORTED**. Do not retune **101610xxx** cross-mask buffer cohort. Next distinct **inner_movegen** hypothesis only (not EX-232 / not M-992–M-993 / not M-1002 / not EX-245 movegen-context cache); external strength needs fresh prereg and seeds (**20301435+**).