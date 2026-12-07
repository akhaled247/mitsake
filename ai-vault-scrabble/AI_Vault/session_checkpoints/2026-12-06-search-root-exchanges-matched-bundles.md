---
title: Search-root-exchanges source-matched bundles and prereg amendment
audience: agent
agent_load: default
date: 2026-12-06
---

# Search-root-exchanges matched bundles (no invocation)

Pre-measurement amendment. No official seed, match, benchmark arm, commit, reset, or main-tree engine source edit. Seeds **20298895–20298934** and **20298935–20298974** remain **RESERVED_NOT_INVOKED**. Next unused **20298975**.

## Why

No outcome data were observed. v1 clean candidate vs frozen fused baseline was not source-matched: fused `search.rs` recorded size 476990 vs HEAD CRLF 477016 (**26 bytes**). v1 pytest **1630/4 fail/1 skip**. Failures: opening placement `(7,5,'T')` vs `(7,7,'T')`; union `depth2_trials_fallback_depth1` 4 vs 0.

## Fixed candidate (prior temp session; this session did not rebuild it)

Worktree `C:\Users\abdul\AppData\Local\Temp\scrabble-search-root-exchanges-clean-20261206-175116`. pyd SHA-256 `1afeb754de102191b21379507e66f01558c15db62cbf95ba7799220226074e44`. Targeted: cargo exchange **3** + union deadline **2**; four pytest nodes **5**; exchange pytest **8**.

## This session

Isolated detached baseline worktree `C:\Users\abdul\AppData\Local\Temp\scrabble-sre-matched-baseline-20261206` at `e72ac1e0`. Copied candidate native then removed exchange SearchRoot/helpers/branch/ABI/getter/test FFI. Kept ply-1 legacy refill and union pretrial deadline. `maturin build --release` only. Current main `scrabble_engine` copied into both source roots; 146 files byte-identical.

| Bundle | Zip SHA-256 | pyd SHA-256 | source digest |
| --- | --- | --- | --- |
| `BENCH-search-root-exchanges-matched-baseline.zip` | `7ff9fb10c12ac279ce8f1468a15d4b15fa9005d5811f1ae6186017ef17f06330` | `bd2ecc1cbbb25121d44ecf9e6853df3dedc08adb8e00070bf99e824c11bb81d4` | `545eff0afc190dcd594213da8f2b96288b967bc9c30669b00b7c0af8138369a4` |
| `BENCH-search-root-exchanges-matched-candidate.zip` | `4e23147dc5a4123610aded0d9f997332fadbe3944eb3663d855ba5a2da49b6a0` | `1afeb754de102191b21379507e66f01558c15db62cbf95ba7799220226074e44` | `fae4d6cceb38c8c9aa9c3e9137f1ba4b85074a15ac09acb625642fc6d5b7e697` |

`--validate-only --base-seed 20298895 --games 40`: `ok=true`; 148 non-native members identical; native bytes differ; changed compile inputs `lib.rs`, `search.rs`. Did not mark seeds.

v1 `BENCH-search-root-exchanges-clean-*.zip` retained as failed diagnostics; never use.

**Full cargo/pytest gates still due** before official measurement. Gates unchanged.
