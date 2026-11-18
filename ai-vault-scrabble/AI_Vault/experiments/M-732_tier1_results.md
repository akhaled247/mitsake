# M732 Tier 1 verification

**Date:** 2026-11-17. Seed-free. No Macondo panel or target seed was launched.

- 33 focused tests passed across M732 collection/reconciliation, M729 amendment and one-shot behavior, supervisor success/failure/timeout/stale-worker cases, atomic file handling, and frozen M706 profile reply behavior.
- Python compilation passed for the M732 collector, analyzer, Tier 2 preflight, freeze writer, reconciler, generic runner, supervisor, and relevant engine modules.
- EX043 and generic supervisor CLI help passed. The M732 command builder asserts all frozen panel budget and reply flags.
- The new collector uses append-only JSONL events and writes its single final manifest only after child processes exit. Runtime source inspection confirms it never reads a live manifest; reconciliation refuses a live collector and never relaunches.
- M732 event append and interrupted-run reconciliation tests passed. Existing fake-child tests cover success, nonzero empty-output failure, timeout, and stale-worker reconciliation.

**Gate:** PASS. Proceeded to the preregistered seed-free Tier 2 only. This is correctness and runner-feasibility evidence, not playing-strength evidence.
