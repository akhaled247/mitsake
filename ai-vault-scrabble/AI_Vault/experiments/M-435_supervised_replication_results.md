# M-435 results: supervised collection ended before cohort completion

## Disposition

**Collection incomplete; the entire seed block is retired.** Five five-game batches completed (the training batch and four validation batches). A sixth validation trace was started but has no completed batch manifest, and the aggregate collection manifest was never written. The supervisor/session handle subsequently disappeared and no M435 collector process remains. The reserved block 20267380–20267474 is retired under the no-retry rule.

The five completed manifests report 25 complete games and 299 decision rows in total. Their batch durations were 775.642, 1,439.242, 3,151.058, 2,143.313, and 1,049.795 seconds respectively, each under the 3,600-second batch cap. The partial sixth trace is retained but was not parsed or audited. No public eligibility audit, treatment comparison, validation outcome inspection, or test access occurred.

The run stopped before the registered 14,400-second outer cap. The available artifacts establish that the collector/session ended unexpectedly during validation batch 05; they do not identify why. Treat this as an incomplete collection, not an algorithmic result. Keep the M431 feature opt-in/default-off and leave champion/EX-182 unchanged.

## Runtime finding

The tested outer supervisor prevented the earlier idle-sleep episode, but the run still did not leave a complete aggregate artifact. In addition, five games took 3,151 seconds in the slowest completed batch, so a 95-game corpus is not reliably compatible with a four-hour run budget. The next experiment should reduce opponent-call cost and supervise each five-game batch as its own process with an external one-hour kill deadline, while preserving the registered cohort filter and analysis gate.

## Artifacts

- Preregistration: `M-435_supervised_high-branching_replication_preregistration.md`
- Freeze: `M-435_implementation_freeze.json`
- Completed batch manifests: training-01, validation-01 through validation-04
- Partial trace: `traces/M-435_validation-05.jsonl` (not parsed)
- No aggregate manifest exists; no public audit or analysis was run.

## Hashes

- Freeze: `71a75136f8408024414caa51b2ec2bb5942bc38d829af6dda3b0571200db3a7a`
- Training manifest: `5ed95eef42102b5e709128d89878e59215fc8c0c57cb36f2c85e6deac46aab7d`
- Validation 01 manifest: `d6752df973aa025c17c2445bcea939fb08b88803c647cbb83c60ff2e3fbc4017`
- Validation 02 manifest: `9c0d454f1a5082761a684560469a0060d5c5fde518b145de303e5b49aa26252b`
- Validation 03 manifest: `fd0bc844131c0c9d32e90d8374353673ad540f9050dff0ea516aa169570abb40`
- Validation 04 manifest: `3d242183f3891488f051d9f4c70bdd53c9cda0136155d0c8e26c2edd279ac644`
- Partial validation 05 trace: `1c21ce95f064a72ae961daecd7cc408fa5c9633169e8eb58e830df2933b7ae13`
