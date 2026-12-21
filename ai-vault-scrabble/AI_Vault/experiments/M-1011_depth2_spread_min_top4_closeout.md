# M-1011 closeout — INTEGRITY FAIL / NO INFERENCE

**Status:** CLOSED **INTEGRITY FAIL / NO INFERENCE** (2026-12-13).

## Verdict

The first and only valid profile is `M-1011_profile.json` (written 2026-12-13 04:18:58 local). **Do not rerun or overwrite** this cohort.

| Gate / metric | Result | Inference |
| --- | --- | --- |
| `control_spread_min_zero_all_positions` | **false** | Integrity **fail** |
| `all_pass` | **false** | No valid integrity pass |
| Descriptive summary fields | present in profile | **Not valid for KEEP or strength** |

## Root cause (instrumentation)

The runner read `scrabble_native.last_spread_min_top4_activation_count()` as an **absolute cumulative** thread-local counter after each arm. The counter incremented on every `spread_min_top4_reply` invocation and was **not** differenced per `choose()` call. After treatment arms ran, later **control** rows observed non-zero cumulative counts (e.g. position 2 control **2560** vs treatment **1280** on position 1), so the zero-control gate failed for process-order reasons, not mechanism isolation.

## Interrupted duplicate

A second `--execute --overwrite` began after the first profile was written; it was **interrupted** and produced **no replacement profile**. Partial state from that run is **not** evidence.

## Disposition

- **M-1011 `spread_min_top4` engine hunks scoped-reverted** from `search.rs`, `lib.rs`, `agents.py` (unrelated dirty hunks preserved).
- Preregistration, raw profile, runner, and tests **retained** for provenance only.
- No Macondo / official seeds; no champion default change.

## Next

**M-1012** — distinct opponent-reply shaping (`opp_leave_min_top4`); activation measured as **per-call counter delta** around each `choose()`.