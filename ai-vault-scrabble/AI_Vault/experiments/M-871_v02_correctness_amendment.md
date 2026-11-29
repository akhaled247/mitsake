
## Amendment 06 — v01 pretest stop and fresh-label correctness repair

**Registered before any v02 source edit, focused test, or game execution: 2026-11-22.** This is a protocol/correctness repair for the already registered M871 hypothesis, permitted under the Research Diversity Policy's correctness-repair exception. It does not change the primary family, source hypothesis, policy set, descriptor, scoring, archive rule, endpoints, gates, budgets, or analysis.

M871 source freeze v01 is preserved. Its focused suite stopped before any game seed because the deterministic replay fixture passed one excess positional argument to `_play_program`. The full old block **8711001-8711160 is retired**; zero game labels were invoked. The corrected test calls the helper with its frozen five-argument signature. No v01 labels, source, or results are reused.

Fresh block: bootstrap **8712001-8712064**; mutation/control **8712065-8712096**; held-out **8712097-8712160**. The exact-token and interval audit against `docs/plan/benchmark-seeds.md` and `ai-vault-scrabble/AI_Vault/EXPERIMENT_REGISTRY.md` returned zero overlaps for 8712001-8712160 (audit run before this amendment was appended). The original 900-second cap and maximum 256 games remain in force. v02 source hashes and exact commands must be frozen before tests. The same one-shot fail-closed sequence applies: focused tests once, then the runner once only if all tests and hashes pass. Any failure retires the entire fresh block; no repair/replay under these labels.

Classification of v01 remains test-harness invocation defect; no algorithm evidence. This repair does not reset or advance the substantive-family streak. M872 still must rotate away from Root if M871 reaches its algorithm test.
