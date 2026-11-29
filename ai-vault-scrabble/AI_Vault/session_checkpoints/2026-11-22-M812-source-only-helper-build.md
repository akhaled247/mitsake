# Checkpoint: M812 source-only helper build

M812 passed its source-only Linux compile gate on requested Colab T4. The 220-file, 818,541-byte allowlisted archive (`7d0882eb05e01f4642121b53f14f16005c330551d33abacd87df25e9c35404d6`) contained 211 non-test Macondo Go source files plus helper/frand modules and GPL license. No Macondo data/model/lexicon/binary/test fixture assets were packaged. Remote verification checked every file hash, resolved Macondo v0.13.9 to the local packaged source, and compiled the CGP helper under Go 1.27.2; no Macondo module fetch appeared. Helper SHA-256: `c7cad4ea9a4a733d4441daa38c28189e325da4bb2c99f41d20f1218ff476706f`. Cleanup confirmed.

First attempt failed only on a one-level-too-shallow relative replacement path; the runner path was corrected and the identical archive rerun. No matches, games, seeds or NWL23 files. This is infrastructure evidence only. M811's separate accidental implicit module-data fetch and cleanup are documented; M812 did not repeat it.

Next resolve the existing NASPA/NWL23 cloud-use rights from project records or owner, then finish asset-free Linux runtime and helper CPU/lifecycle telemetry preflight. Do not reserve seed 20297485 until the rights and zero-game preflight pass. M794 remains latest competitive screen and missed advancement. Champion/defaults unchanged.

See `experiments/M-812_disposition.md` and `external_runs/M812/`.
