# M677 preflight freeze-schema correction

**Date:** 2026-11-16. The initial local-runner launch exited during freeze validation with `KeyError: frozen_sources`; the source-freeze schema records the list under `sources`. The runner stopped before constructing a game or invoking any seed. No outcomes or rack labels were accessed and local seeds 6770001–6770020 remain unused.

Correct the metadata key lookup and supersede the initial snapshot with `M-677_runtime_implementation_freeze_v2.json`. The hypothesis, source-position selector, parity tolerances, runtime thresholds, and reserved local seed block are unchanged. Re-run tests and validate all v2 hashes before the single game-cohort attempt. Preserve v1 unchanged.
