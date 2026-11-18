# M728 Tier1 correctness and configuration record

**Date:** 2026-11-17. The frozen M706 profile-reply implementation is reused as an opt-in M728 treatment; no reply logic or production default was changed.

- Python focused correctness and routing: `.\.venv\Scripts\python.exe -m pytest tests/test_m706_profile_reply.py -q` — **13 passed**. The suite covers the profile/phase schedules, native reply probability versus the independent full-legal softmax oracle at T2/T4/T6, legal SearchAgent decisions, and config rejection.
- Native Rust schedule semantics: `cargo test streamed_reply_temperature_tests -- --nocapture` from `mitsake/scrabble_native` — **2 passed**. HASTY T2 and SIMMING T6 remain phase-invariant; the shared map uses the projected public bag boundary.
- EX043 CLI check: `.\.venv\Scripts\python.exe scripts/ex043_macondo_panel.py --help` — passed; exposes the four required reply choices and settings.
- M728 runtime runner syntax check: Python `py_compile` — passed.

The Rust command emitted existing unused/dead-code warnings in `endgame.rs`, `evaluate.rs`, and `kwg.rs`; no test failed. This confirms the frozen reply semantics, not competitive strength.
