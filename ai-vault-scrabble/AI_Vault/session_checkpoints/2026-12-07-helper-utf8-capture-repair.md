---
title: Macondo helper UTF-8 capture repair
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 helper UTF-8 capture repair (no match)

Working-tree reliability fix only. No M-958/M-959 runner, prereg, seed, or experiment artifact edits. No Macondo games, no seed consume/reserve, no Rust/Go.

`mitsake/scrabble_engine/macondo_client.py`: helper stdout/stderr decode as UTF-8 with `errors="replace"` (Windows traced `Popen`, POSIX file capture, and `subprocess.run` CGP/hasty/bot paths). SHA-256 and failure messages treat `None` streams as empty so a capture failure cannot raise `.encode()` on `None`.

Focused pytest: `mitsake/.venv/Scripts/python.exe -m pytest tests/test_macondo_cgp_bot.py -q` → **30 passed**. Encoding subset 6/6. No full suite, no benchmark.

Limitation: replacement turns invalid bytes (e.g. `0x8d`) into U+FFFD; ASCII/JSON protocol lines still parse. This does not re-run M-958/M-959 or prove a later Macondo panel will pass integrity.

## Final status after route-gate repair

The helper implementation was reset twice while correcting unrelated routing failures: first the lifecycle test found a stale next-seed pointer, then the dashboard test found the current LOOP had been marked `DONE`. Routing now records the active M-959 follow-up and next seed 20299175. The helper implementation was then re-applied in the two source/test files only. Focused `test_macondo_cgp_bot.py`: **30 passed**. Full Mitsake pytest: **1665 passed, 3 skipped** in **856.99s**. No seed or match was run, and no benchmark was run because this reliability-only fix does not change engine search or root-harness metrics. Current helper source is present in the working tree, uncommitted; no default or strength claim.
