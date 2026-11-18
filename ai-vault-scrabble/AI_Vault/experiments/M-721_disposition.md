# M721 disposition: frozen pairwise ranker transfer

**Date:** 2026-11-17. **Family:** Data/opponent characterization (streak 1). **Result:** INCONCLUSIVE. No strength or production claim.

## Registered question

Does the frozen M719 root-normalized pairwise action ranker, trained only on M714 development roots and used without refitting, reduce fixed-support depth-2 simple regret on fresh current-SearchAgent roots versus static equity and frozen M714 ridge?

## Integrity and execution

- M719/M714 provenance, model checksums, deterministic inference, and complete result serialization passed Tier 1. M719 model SHA `864b87991c938241807b07d3bd42629c380ca930e968ad7c4ab5e3595d677d35`.
- Seed-free fixture 7210001 produced an eligible public SearchAgent root at turn 16, with 225 legal moves. Python/native top-12 parity passed; all 1,536 reference calls completed in 21.659s; peak worker RSS was 11.3 MiB. No numeric values from the fixture were retained.
- Implementation freeze SHA `c166831da3e257aa1edc66553ea4aa9628ecc1a5093377371f6701b28de4ed70`; 35 inputs frozen, including native extension SHA `119d3f0f873db3d3ca53d4ddbc492d63c293a4cc6040dc3835630d34a4966e20`.
- Reserved frame 7210201-7210500. The collector captured 20 public roots from 30 source games, cohort SHA `effeb1194cd0327d6a9dcdae7684e6cade9cea721fb0d82aa845e8dbe9006475`. Search seats were balanced 10/10; opponent profiles were 7 Greedy and 13 Random. No hidden opponent rack or ordered bag was serialized.
- All 20 roots completed 1,536 calls each (30,720 total) in 555.16s, within the 14,400s split cap. Result SHA `40c587420efa7ed0055e84611958538bcd3343d734b53e68f16cc7718cdc20a9`. Integrity analysis SHA `aebcc6577123fb43f57f128b55f72a28ffce3fdefb73f2de0e0384d0243bc4f7`.

## Outcome

Primary is pairwise-ranker regret minus equity regret; positive favors equity.

| Measure | Result |
| --- | ---: |
| Pairwise minus equity regret, mean | +0.765 points/root |
| Median | 0.000 |
| Root-bootstrap 95% interval | [-0.088, +1.824] |
| Pairwise minus M714 ridge regret | +0.093; 95% interval [-0.273, +0.504] |
| Reference-best action match: pairwise / ridge / equity | 45% / 55% / 60% |
| Model inference p95 | 0.418 ms |
| Root runtime p95 | 34.97 s |

The point estimate leans against the ranker, but the primary interval crosses zero and does not satisfy the evidence-against criterion. The advancement criteria also fail. Disposition is **INCONCLUSIVE**; do not refit, recalibrate, or retest on these roots. The result is limited to the first 12 equity-score-union actions and the frozen 128-world depth-2 reference.

## Seed disposition and limits

Retire used source seeds 7210201-7210230 and unused reserved seeds 7210231-7210500. Do not reuse M721 roots, values, or seed-free fixture values. No Macondo ladder seeds were used.

This result does not establish action-model transfer failure in general, whole-game playing strength, superiority over Macondo, or permission to change defaults, champion, or EX-182. Search-time compute was not compared between a live treatment policy and the champion.

## Reproduction

From `mitsake/`, using the frozen `.venv`:

```powershell
.venv\Scripts\python.exe scripts\m721_tier1.py   # already materialized; refuses overwrite
.venv\Scripts\python.exe scripts\m721_runtime_probe.py   # one-shot; already materialized
.venv\Scripts\python.exe scripts\m721_freeze.py   # one-shot; already materialized
.venv\Scripts\python.exe scripts\m721_reserve_seeds.py   # one-shot; already materialized
.venv\Scripts\python.exe scripts\m721_collect_roots.py   # one-shot; already materialized
.venv\Scripts\python.exe scripts\m721_run.py   # one-shot; already materialized
.venv\Scripts\python.exe scripts\m721_analyze.py   # one-shot; already materialized
```

The commands above reproduce stages only in a clean artifact copy; each writer deliberately refuses to overwrite the archived one-shot outputs. Frozen hashes and complete row data are in the adjacent M721 JSON/JSONL artifacts.
