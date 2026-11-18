# M705 pre-collection correction amendment 04

**Date:** 2026-11-17. **Timing:** after Tier1 retry2 and before seed reservation or collection.

The final selector audit tightened validation of the preregistered alternating-seat schedule: verify per-game search seat against EX043's `game_index` rule and panel start-seat metadata, not only the aggregate 20/20 count. Preserve retry2. Factor the deterministic seat mapping into a pure helper, add a Tier1 fixture for both seats, and run the full seed-free gate as retry3. This validates the already frozen schedule and does not alter it or any experimental metric. No seed was invoked.
