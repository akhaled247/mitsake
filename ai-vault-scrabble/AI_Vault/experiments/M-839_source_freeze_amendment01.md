# M839 source-freeze amendment 01: malformed PowerShell booleans

**Date:** 2026-11-22. This correction was made before the registered source-seed frame, fixture generation, or outcome evaluation.

The first source-freeze JSON (`M-839_source_freeze.json`) correctly recorded all source hashes, seed bounds, and caps, but its two intended boolean fields serialized as empty objects because the PowerShell hashtable used bare `True` tokens rather than `$true`. Readback caught the schema error immediately. No source seed, local game, or outcome was touched. Preserve v01 unchanged as evidence of the protocol repair. The corrected freeze is `M-839_source_freeze_v02.json`; it repeats and verifies the same frozen source hashes, sets valid JSON booleans, and includes this amendment hash. No hypothesis, code, seed frame, threshold, or experiment procedure changed.
