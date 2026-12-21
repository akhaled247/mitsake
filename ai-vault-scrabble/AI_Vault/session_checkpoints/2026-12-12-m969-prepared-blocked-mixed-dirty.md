# Session checkpoint — M-969 PREPARED / BLOCKED (mixed dirty)

**Date:** 2026-12-12. **LOOP ACTIVE.** Champion defaults unchanged. HEAD `cf6cd80f` dirty.

**Verdict:** **PREPARED / BLOCKED / NOT LAUNCHED / NO STRENGTH INFERENCE / NO COMMIT.** Partial M-969 files existed (prereg, freeze, launcher, untracked tests). `score_exch` is **new versus HEAD**, not pre-existing committed work. It is **not** a clean cycle-owned candidate: the same dirty `search.rs`/`agents.py` also carry closed BAI (`serial_top_two_ids_gk16`), rack-out settlement, and other unrelated native/Python deltas (`search.rs` +1083 lines vs HEAD). Freeze hashes matched that mixed snapshot. A Macondo panel from this checkout would confound the knob.

**Seeds:** **20299875–20299974** remain `RESERVED_NOT_INVOKED` (`docs/plan/benchmark-seeds.md` exact row). Next unused **20299975**. No `INVOKED_RETIRED`. Never reuse M-968 **20299775–20299874**.

**Pins (re-hash MATCH, not invoked):** helper `5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54`; macondo.exe `25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070`; NWL23.kwg `3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba`; NWL23.klv2 `37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa`; `.pyd` `ed46b73caa0e1a33d1370feb86e6f34d3afa5c8454e0cc77b928b468f089db6c`.

**Tests (focused only; not CONSTRAINTS retain/promote suite):** `mitsake/.venv` pytest `tests/test_m969_score_exch_inner.py` **3 passed**; `cargo test inner_exchange` **3 passed**. No full pytest/native gate. No panel. No commit.

**Next:** isolate `score_exch` (HEAD plus only that slice, or equivalent clean worktree), re-freeze, then consider the preregistered panel. Do not launch from this mixed tree. Do not peek M-967/M-965 outcomes. Do not retune M-968/M-966.
