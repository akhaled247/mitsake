---
title: Contiguous-trie-edges keep FAIL / REVERTED (pytest metadata gate)
audience: agent
agent_load: default
---

# 2026-12-06 contiguous-trie-edges — FAIL / REVERTED

## Decision

Keep **FAIL**. Full pytest failed before any match: `test_lifecycle_section_does_not_name_next_fresh_seed` (TASK still named next unused official seed **20298555** after reservation). Director introduced the stale pointer. **No benchmark invoked.** No speed or strength inference. No retry this cycle. Reverted **only** `mitsake/scrabble_native/src/trie.rs` to exact LF baseline. Restored installed venv `.pyd` from the pinned baseline zip after it matched the candidate SHA. No `git reset --hard`. No commit. **No champion/default change.** Not Macondo; not promotion. **No match currently running.**

## Hashes (exact)

| Object | SHA-256 / rev |
| --- | --- |
| HEAD | `d4f07ba4` / `d4f07ba4e522b980c80b48cebc75adea2bdd1149` |
| Candidate `trie.rs` raw (pre-restore) | `d422bab99266df144595beabe1e0c7811cc6812f468fb89a5203fc8ef7d45127` (9518) |
| Clean index / HEAD blob | `a810cc0473eed10ba312dc9af268d4baa38a1675` |
| Restored `trie.rs` LF | `594c59fd6972c51fc63649c40d77bae01df883a95b30b1a95af73f275209ddd0` (7517); `git diff --exit-code` exit **0** |
| Candidate installed `.pyd` (pre-restore) | `af64c7244857884bdc65bc0afac9ec83be6ada5c261d94ba5d03be939ecbac95` |
| Baseline zip `.pyd` member (before/after) | `fb7d856fa6a556aea4288b3e05d052d8589a14de0a066b4edbabda926f09554f` |
| Baseline zip | `3e07545deef49211d7cc0fe3ce4e2d2e068a820081fb857d812a237835915e44` |
| Candidate zip (retained, unused) | `14b65488ec186d662ad102ca58c99710317f8a2026c4da25ddd28acc94e6d238` |

## Tests (recorded this cycle; focused recheck only at closeout)

- Full Rust `cargo test`: **138 passed, 4 ignored**
- Release `maturin develop --release`: passed
- Full Mitsake pytest: **1605 passed, 1 skipped, 1 failed** (1056.28s)
- Closeout: only `tests/test_root_benchmark_harness.py::test_lifecycle_section_does_not_name_next_fresh_seed` (no full-suite retry)

## Artifacts

- Prereg: `ai-vault-scrabble/AI_Vault/experiments/BENCH-contiguous-trie-edges-preregistration.md`
- Candidate zip: `…/BENCH-contiguous-trie-edges-candidate.zip`
- Candidate manifest: `…/BENCH-contiguous-trie-edges-candidate.manifest.json`
- Baseline zip: `…/BENCH-scan-line-start-reach-baseline.zip`

## Seeds

Both lifecycle rows confirmed `RESERVED_NOT_INVOKED`, then marked **RETIRED** (no invocation; metadata gate). `20298555–20298594` and `20298595–20298634`. Next unused official seed **20298635** (TASK.md / this checkpoint only; not a ledger-table pointer). Do **not** reuse `20298311`–`20298634`.

## Lesson

Advance the TASK next-unused official seed pointer immediately when reserving, or reserve only after the suite. Do not leave the reserved base seed as TASK’s “next unused.”

Dirty tree otherwise preserved. No further match running.
