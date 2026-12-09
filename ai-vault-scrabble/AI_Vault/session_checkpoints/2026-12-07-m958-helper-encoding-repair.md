---
title: M-958 helper UTF-8 capture repair
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 M-958 helper encoding repair (no match)

Windows traced helper capture no longer uses `text=True` / locale cp1252. stdout/stderr bytes decode as UTF-8 with `errors="replace"` (U+FFFD). SHA-256 hashes never call `.encode()` on `None`. Trace `returncode` is an int (`-1` if unreaped); `capture_status` / `capture_error` record capture failures.

POSIX wait4 path uses the same UTF-8 replacement decode.

Focused pytest: 8/8 encoding+repair tests; 24/24 `test_macondo_cgp_bot.py`. No Go/Rust/benchmark/seed/M-958 artifact edits. Next confirmation still needs a new preregistration and unused seeds from **20299135**. Do not reuse `20299095–20299134`.


**Disposition:** This helper patch passed focused and full pytest but was later removed by the M-959 strict git reset --hard HEAD after the treatment arm failed the 6s cap/integrity gate. Current tracked macondo_client.py is restored to HEAD; the M-958 and M-959 seed blocks are retired. The checkpoint documents a passed then reverted attempt, not current source state.
