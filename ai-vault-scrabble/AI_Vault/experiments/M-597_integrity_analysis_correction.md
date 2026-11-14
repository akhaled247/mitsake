# M597 integrity-analysis correction

**Date:** 2026-11-14. The five-seed block is complete; no outcomes had been examined when this correction was made.

## Why the first audit stopped

The frozen analyzer correctly verified the three arms' frozen file hashes, exact seeds, terminal playouts, EX-182 settings, clean logs, and the 2-hour wall cap. It then marked the run invalid because its generic telemetry check required every search record to have exactly 12 roots and because it prohibited every cap-fill fallback.

Those two predicates misread the registered design. Twelve is the configured candidate maximum; each decision can have fewer legal roots. The frozen telemetry reports the actual root count and its corresponding visit vector. The preregistration also expressly allows a single final in-flight trial to cross the deadline. Such a call can be recorded as one fallback when the cap is hit. Neither case indicates missing or fabricated work.

No score, spread, W/D/L, or between-arm performance comparison was inspected before this correction. The initial diagnostics were restricted to root-count/vector alignment, visit/full/fallback accounting, fallback count, cap-hit status, and decision time needed to explain the integrity predicate.

## Correction and preserved gates

The separately named `m597_capfill_ex182_analysis_integrity_correction.py` retains all frozen hash, court, seed, terminal-game, clean-log, and aggregate wall checks. It requires each record's declared root count to equal the visit-vector length, requires visits to equal completed full plus fallback calls, and permits cap-fill at most one fallback only when that record reports a cap hit. It then applies the preregistered median per-record visit-range criterion, with the explicitly allowed in-flight cap crossing documented separately.

The candidate implementation, benchmark seeds, measured outcomes, and numerical gates are unchanged. The original frozen analyzer and freeze remain byte-for-byte intact. The corrected script's SHA-256 and this amendment's SHA-256 are embedded in the corrected integrity audit and results.

