---
title: Opt-in Macondo match end-to-end decision wall
audience: agent
agent_load: default
---

# 2026-12-06 Macondo end-to-end decision-wall measurement (not a strength cycle)

## Decision

Added backward-compatible `collect_decision_wall=False` on `play_search_vs_macondo`. Default result keys and unwrapped `choose` path unchanged. When True, a per-turn wrapper times `agent.choose(view)` with `time.perf_counter` for both seats; move apply and turn observers are outside the interval. Diagnostics still use the unwrapped SearchAgent. **No champion/default change. No seeds. No panel. No commit.**

## Fields (opt-in only)

- `mitsake_end_to_end_decision_wall_ms_by_decision`
- `mitsake_end_to_end_decision_wall_ms_total`
- `macondo_end_to_end_decision_wall_ms_by_decision`
- `macondo_end_to_end_decision_wall_ms_total`

Macondo samples include subprocess startup, IPC, and parsing; they are not engine-only BestPlay.

## Test

`mitsake/.venv` `pytest tests/test_macondo_decision_wall.py -q` — **1 passed**. Toy lexicon; fake delayed pass agents; no NWL23, logs, JSON, or official seeds.

## Files

- `mitsake/scrabble_engine/macondo_match.py`
- `mitsake/tests/test_macondo_decision_wall.py`
