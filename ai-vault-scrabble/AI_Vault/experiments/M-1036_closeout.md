# M-1036 closeout — integrity stop before execute

**Disposition:** `RETIRED_STOP / NO INFERENCE / TREATMENT REMOVED` (2026-12-13).

## Liveness and cohort

The persisted process record was `execute_started`, `positions_completed: 0`, and `wall_seconds: 0.0`. No M-1036 Python runner was live during the audit; the only Python process was `python -m http.server 8766`. No profile or execute logs exist. The runner was disabled before invocation. The fixture cohort **103610007–103610117** is retired permanently; do not retry or convert it to a new protocol. No official seeds or Macondo games were used; **20301475** remains unchanged.

## Proven mechanism defect

In `select_opp_bingo_threat_max_top4_reply`, the detector received `remaining_letters` immediately after the opponent's play, before the opponent refill. `rack_supports_bingo_pattern` accepts only exactly seven tiles, so any reply leaving fewer than seven tiles made every candidate's bingo predicate false, even when the post-refill rack could form a bingo.

The fallback tie-break was also reversed. `cmp_score_rank(a, b)` returns `Less` when `a` has the higher score (`b.score.cmp(&a.score)`); treating `Greater` as preferred therefore selected lower-scoring replies when all bingo predicates were false. The activation counter could report treatment activity from this artificial score inversion. These two source-level defects invalidate the registered activation/effect interpretation before any execute evidence.

## Source disposition

Removed only M-1036's Rust treatment, activation telemetry, native binding, and Python `SearchAgent` opt-in. Existing unrelated dirty Rust/Python changes were preserved. The preregistration, source-selection memo, runner, and focused test remain as provenance; the runner now refuses validate/execute and the fixture cohort cannot be invoked. `M-1036_process_status.json` records this stop. No M-1036 profile was produced.

## Limits and next work

This is a source audit, not a measured search result, strength result, or evidence that the corrected bingo concept would fail. Any corrected implementation would require a materially new preregistration and fresh fixtures; it must model the refill before testing a seven-tile rack and use an order-preserving score tie-break.
