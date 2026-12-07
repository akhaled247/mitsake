---
title: stack-score-spans preregistration only
audience: agent
agent_load: default
---

# 2026-12-06 stack-score-spans — prereg only

No implementation, reservation, tests, or paired/root arms. Seeds **20298475** and **20298515** remain unused (not `RESERVED_NOT_INVOKED`).

- Prereg: `ai-vault-scrabble/AI_Vault/experiments/BENCH-stack-score-spans-2026-12-06-20298475-preregistration.md`
- Candidate: **stack-score-spans** (`score.rs` only: stack `[T; BOARD_SIZE]` spans/faces in `cross_span`, `placement_score_total`, `placement_scored_play`)
- Proposed paired: **20298475–20298514** (base 20298475, n=40)
- Proposed supplemental root `benchmark.py`: **20298515–20298554** (base 20298515, n=40; descriptive only)
- TASK.md: proposed cycle named; seed ledger and RESEARCH_LOG results table unchanged
- Freeze: `BENCH-scan-line-start-reach-baseline.zip` SHA-256 `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44`
- Working `score.rs` SHA-256 `ADB08FF30C3A3ECFD0A42B3E58F544CD234B5E608FC6F9212C9D0BBC3A7ABBF6` = HEAD blob `24c078ae407abb454293e36448d1e35f7a4907a4` = freeze sidecar
- Dirty `search.rs` SHA-256 `6b9f09c8…` unchanged vs freeze; **not** this cycle’s delta
- Future outer JSON `status_porcelain` must redact filename tokens `20298475` and `20298515` (not match invocations)
- Prior keep/revert: last-board, start-reach, compact-maxscore-dedup all FAIL; throughput-only did not establish lower paired game wall

HEAD `d4f07ba4`. Dirty tree otherwise preserved. No match running.
