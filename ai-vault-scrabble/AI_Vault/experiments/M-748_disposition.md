# M748 disposition: real rank mismatch, no support gain, persistence deviation

**Date:** 2026-11-20. **Primary family:** Root candidate generation and action support (streak 2). **Scope:** one-root local feasibility/mechanism diagnostic; no playing-strength inference.

## Result

The frozen local NWL23 game at seed 7480001 produced an eligible ply-8 root with 94 legal moves. The 32-action static-equity pool, 16 pilot rack worlds, paired depth-2 evaluation, and 128 disjoint validation worlds completed in 25.94 seconds with 402,227,200 bytes peak working set. Native batch/scalar parity was exact on the registered 4x4 subset. The source freeze had no hash mismatches after execution.

Pilot/depth-2 transfer was weak on this root: mean Spearman correlation 0.261 (median 0.300, minimum -0.148), mean top-3 recall 0.271, and mean absolute rank shift 8.85 across the 32 actions. Despite this mismatch, both width-12 selectors retained the same 12 actions (in a different ordering), covered all observed pilot top-3 pairs, selected action 0 on the independent 128-world validation set, and had zero regret against the full 32-action reference. Treatment minus control regret was zero.

This is a useful counterexample to the assumption that rank mismatch alone makes conditional support valuable: on this root it did not change the support or decision. The M747 synthetic rank-reversal improvement did not transfer to a decision improvement here. A single root cannot estimate how often this pattern occurs.

## Protocol deviation and interpretation

The preregistration required durable persistence of the root digest, candidate identities, both supports, and pilot matrix before any deep values were computed. The runner computed and held those items in memory before deep evaluation but wrote the result artifact only in its finalizer, after all evaluation had completed. The durable pre-deep snapshot requirement was therefore not met. The registered output remains intact and is not rewritten; `M-748_postrun_integrity_audit.json` records the deviation and distinguishes it from the successful computational checks.

Disposition is **exploratory diagnostic with a protocol deviation**, not a fully protocol-compliant feasibility pass. Do not use its regret as confirmatory evidence or claim a selector improvement. The root and all generated rack worlds are retired. Do not rerun seed 7480001 or reuse its values. No Macondo benchmark seed was used or reserved.

## Preservation and next route

- Runner result: `M-748_tier2_results.json`; it reports its computational gate status and remains unchanged.
- Audit: `M-748_postrun_integrity_audit.json`.
- Preregistration and amendment: `M-748_real_scrabble_rank_transfer_preregistration.md`, `M-748_preregistration_amendment01_native_binary_freeze.md`.
- Executed source freeze: `M-748_implementation_freeze_v3.json`; earlier freeze files are retained and marked superseded.
- Reproduction command (one-shot seed is retired; do not rerun): from `mitsake/`, `.venv/Scripts/python.exe -m scripts.m748_watchdog`.

No champion, production default, EX-182 court, benchmark, or ladder state changed. Root-support family streak is 2. The next substantive experiment must use a different family; M749's three-family slate selects Compute allocation, sampling, and metareasoning.
