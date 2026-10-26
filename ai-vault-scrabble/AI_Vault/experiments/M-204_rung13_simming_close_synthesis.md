# M-204 — Rung 13 simming-close synthesis

**Phase:** `S-RUNG13-SIMMING-CLOSE` **DONE** (2026-10-25)  
**Lead court:** **EX-182** unchanged for promotion.

## Engineering shipped

| Track | Outcome |
| --- | --- |
| **Determinism harness v2** (M-190) | Dual-replay smoke **FAIL** on `20263571`; pin list in `M-190_determinism_harness_v2_results.md` |
| **Trace v2b** (M-191, M-198) | `macondo_reply` on harvest rows; late-batch JSONL (12 rows) |
| **Narrow rust reply** (M-192–M-194) | **HALT** — no EX-204 |
| **Endgame in search** (M-197) | Eligibility wired; tests green |
| **Inflection effort** (M-199–M-200) | **HALT** — profile only |
| **Offline fit v2** (M-201) | Proposed `search_leave_weighted_rack_sample=0.35` for EX-203 |

## Strength vs `macondo-simming`

| Panel | Mean spread (95% CI) | `classify_prefix_panel` |
| --- | --- | --- |
| **EX-200** confirm **10g** (0.25) | **−43.2** (−109.4 to +23.0) | **crushed** |
| **EX-203** SC-RUN **5g** (0.35) | **−11.8** (−117.8 to +94.2) | **ambiguous** |

**EX-200** 5g SC-RUN (prior phase) was **−5.0** (−70.5 to +60.5), **ambiguous**; 10g confirm **regressed** and triggered the crushed gate (mean ≤ **−40**). **EX-203** does not beat EX-200 5g on this block; no confirm scheduled.

## Ladder

Rung 13 remains **BLOCKED** — no **`significant_win`** on simming court. Leave-weight rack sampling is **not** promoted over EX-182.

## Owner next (not in-loop)

1. Fix determinism pins (M-147/M-190) before trusting long panels for adoption.  
2. New hypothesis + prereg if continuing Tier B (clock-smart, endgame EX, or different belief knob).  
3. Deferred rungs 14–18 per `tasks/todo.md` until ladder clear.
