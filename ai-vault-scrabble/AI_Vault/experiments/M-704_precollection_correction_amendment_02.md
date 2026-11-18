# M704 pre-collection correction amendment 02

**Date:** 2026-11-17. **Timing:** after the initial source freeze and seed reservation, but before any seed invocation or benchmark output.

The development collector correctly refused to launch because its freeze validator expected stage ranges under `stage_seeds`, while the freeze writer recorded them under `profiles`. The attempt exited before creating a collection manifest or any panel output; no seed was invoked. Preserve the initial freeze and refusal as invalid pre-collection artifacts.

Correct the freeze schema at its producer and validate the stage-to-profile seed mapping in Tier1. Run a fresh seed-free Tier1 retry, then produce a superseding implementation freeze with the corrected field. Keep the preregistered seeds unchanged. The updated collector must verify all original source and binary hashes and the corrected exact mapping before launching. Confirmation remains conditional and unopened. No method, evaluation, or statistical threshold changes.
