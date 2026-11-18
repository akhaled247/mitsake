# M689 Tier 1 retry 1 amendment

**Date:** 2026-11-16, before retry execution and before any runtime seed use.

The initial focused test run failed only in the test assertion that compared a native move object directly to Python-generated move objects. Native moves intentionally omit the redundant `words` metadata, while the frozen M689 criterion is move legality and deterministic support, not object metadata equality. The runtime preflight already checks legality by `placement_key()`. Correct the test to compare placement keys against the legal Python move set. No candidate algorithm, native ordering rule, fixture, runtime gate, seed, or acceptance criterion changes. Preserve the original failed run and its hashes; record the correction-only rerun separately.
