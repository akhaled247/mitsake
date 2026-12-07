---
title: Lifecycle next-seed test reads TASK.md
audience: agent
agent_load: optional
---

# 2026-12-06 lifecycle next unused seed assertion

Stale `test_lifecycle_section_does_not_name_next_fresh_seed` forbade `20298315` anywhere in the lifecycle table. That block is now a **CONSUMED** historical row. Assertion now derives the next unused official seed from `TASK.md` (`20298355`) and checks only that token is absent from the lifecycle section. Consumed rows such as `20298315` are allowed.

Command: `mitsake/.venv` `pytest tests/test_root_benchmark_harness.py::test_lifecycle_section_does_not_name_next_fresh_seed -v`

Result: **1 passed**, exit 0.

No seed ledger, `TASK.md`, benchmark, or engine edits. Unrelated dirty work preserved. HEAD `d4f07ba4`.
