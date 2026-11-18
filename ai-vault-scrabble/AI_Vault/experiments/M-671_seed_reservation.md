# M671 seed reservation

**Date:** 2026-11-16, after preregistration, current-source audit, focused validation, and implementation freeze; before any M671 panel launch or outcome access.

Reserve fresh competitive NWL23 Macondo v0.13.9 `SIMMING_BOT` seeds:

- Screen: **20296128-20296132**, five paired games per arm.
- Conditional confirmation: **20296133-20296152**, 20 paired games per arm. The block is reserved now but may be used only after the frozen screen integrity gate passes and the futility rule does not trigger.

The paired arms use the same seed and starting-seat assignment. Run control then treatment, sequentially. Each stage is one attempt; no retries, replacement seeds, pooling, or reuse. A launch, integrity, timeout, or source-freeze failure retires the affected complete block. If the screen futility rule triggers, retire the conditional confirmation block unused. Next fresh external seed after all reserved IDs: **20296153**.

The run script validates these exact stage ranges against `M-671_implementation_freeze.json` before launching. The source-freeze SHA-256 at reservation time is `e6f66f13873c2dadc906b5044c0accf36297e0679ce98ee31ec578da1f5c3b9b`. `benchmark_seeds.validate_panel_seeds` accepted both ranges; the shared ledger and experiment registry had no prior M671 reservation. No M595/M596/M598/M599 seeds or outcomes are reused.
