# M781 disposition: budget curve stopped at first integrity failure

**Status:** resource/integrity stop before the registered minimum; no budget comparison, strength estimate, or aggregate.

## Frozen protocol and execution

M781 compared the fixed M752 parallel depth-2 package at uniform 8, 16, and 32 trials per candidate against pinned Macondo v0.13.9 SIMMING. It used eight reserved paired seed clusters, required at least seven valid clusters for analysis, stopped at the first integrity failure, and prohibited replacements. The source freeze contains 196 entries. All three SearchAgent configurations constructed successfully and the seedless exact-command/native-loader preflight passed with zero game invocations.

Seeds 20297420-20297423 passed all-arm integrity and cross-budget initial-state pairing (24 games total). Seed 20297424 failed the frozen integrity gate: its `budget32` arm hit the 900-second arm watchdog at 900.080 seconds and produced no panel; `budget8` and `budget16` arms passed their arm checks, but the paired cluster was invalid. The cluster runner exited 1 after 2394.259 seconds. The runall collector recorded `STOP_FIRST_INTEGRITY_FAILURE`; seeds 20297425-20297427 were not invoked. Four valid clusters are below the preregistered minimum of seven.

The budget32 failure is an operational feasibility result for that arm/seed under the registered watchdog. It is not evidence about its strength or comparative wall/CPU performance. No outcome values from M781 have been opened or aggregated. Do not run `m781_aggregate.py`, retry seed 20297424, or use seeds 20297425-20297427. Retire the entire M781 block 20297420-20297427. No champion, default, confirmation, or promotion change.

## Interpretation and follow-up

M781 cannot select a budget because its sample stopped below minimum. The specific failure was the 32-trial arm watchdog, so the next feasible development comparison should omit that arm and compare 8 versus 16 trials on a new preregistered seed block. This follow-up must not reuse M781 artifacts as outcomes or treat the four valid clusters as a tuning sample. Keep the same absolute-strength and total-decision-wall selection gates, report CPU separately, and retain the one-shot/fresh-seed confirmation boundary. If the two-budget study does not identify a package that clears the gates, return to the ranked established-method gap matrix rather than scaling trials further.

## Reproduction and artifacts

Historical collector command (do not rerun): from `mitsake/`, `& .\\.venv\\Scripts\\python.exe .\\scripts\\m781_run_all.py --execute`. It exited 1 after the registered first integrity failure. Integrity-only progress and startup logs are in `M-781_collection_progress.jsonl` and `M-781_startup_logs/`; arm-level integrity records are under `M-781_data/20297424/`. The frozen protocol/source/reservation remain unmodified. The unified exec process is terminal; no process restart is authorized under this reservation.
