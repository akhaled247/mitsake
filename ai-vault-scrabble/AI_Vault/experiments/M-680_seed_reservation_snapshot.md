# M680 seed reservation snapshot

**Date:** 2026-11-16. **Seed block:** 180 fresh full NWL23 Macondo v0.13.9 SIMMING_BOT games, seeds 20296238-20296417 inclusive. **Freeze:** `M-680_implementation_freeze.json`, SHA-256 `977e2b1da399965f3442dc0f3f73f9f592a1cda9ba3de0813eec0eb0b91f9e88`.

Reservation occurs only after corrected exact full-rack prior oracle tests, corrected local runtime feasibility, and complete source/executable/data freeze. Split is contiguous by game index: 0-59 development, 60-119 validation, 120-179 heldout. At most one public-selected state per game; heldout requires at least 30 distinct eligible groups. One collection attempt, 7,200-second wall cap; any helper failure, timeout, incomplete game, replay/seed coverage issue, or integrity failure retires the full block with no replacement. Predictions freeze label-blind before rack-label scoring. No M642/M676 labels/outcomes or local feasibility states are reused.

Pre-reservation seed validation used `scrabble_engine.benchmark_seeds.validate_panel_seeds(20296238, 180)` and returned `None`. The prior ledger's next fresh Macondo seed was 20296238; this block is therefore reserved and the next fresh seed is 20296418. This snapshot records the prospective reservation independently of later ledger edits.
