# M705 Tier1 correction amendment 02

**Date:** 2026-11-17. **Timing:** after the initial seed-free Tier1 run and before any seed reservation or collection.

Six focused tests passed and one rack-distribution test failed because its synthetic particle fixture mixed a three-tile rack with a declared two-tile target rack size. Rack particles in one posterior must all match the public target rack size. Preserve the original FAIL result and log. Add an explicit rack-size invariant and correct the fixture to use equal-sized particles; rerun the full fixed command as retry1. This is a Tier1 correctness-fixture correction only. No M705 data, thresholds, state selector or hypothesis has been touched, and no seed was invoked.
