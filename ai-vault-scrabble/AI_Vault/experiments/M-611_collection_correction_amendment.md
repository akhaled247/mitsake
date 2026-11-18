# M611 collection correction amendment

**Date:** 2026-11-14. The initial collection attempt on reserved seeds 20270453-20270472 failed at the first game before producing a game result. The global Windows Store Python imported a stale `scrabble_native` extension lacking `last_depth2_root_movegen_ms`; the turn stream exists as an empty zero-byte file and the panel manifest was not produced. Retire the entire original block under the no-retry rule; do not inspect or reuse any partial output.

Use fresh seeds 20270473-20270492 for a separately frozen retry1 cohort under the unchanged M611 hypothesis, state selector, panel settings, and statistical gates. Pin the interpreter to `mitsake/.venv/Scripts/python.exe` and include its native extension binary in the freeze. Before collection, verify that this interpreter imports `scrabble_native` with `last_depth2_root_movegen_ms`. The failed block is not pooled with retry1. No target rack labels or game outcomes were produced by the failed attempt.

