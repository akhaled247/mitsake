# M789 screen closed; M790 source audit

## Authoritative state

- Owner objective remains established-method integration that demonstrates competitive strength over pinned Macondo SIMMING with less total Mitsake thinking time, on equal hardware and worker count.
- Champion and production defaults remain unchanged. No commit or push.
- M789 is closed after all five paired seed clusters passed integrity. Its seeds 20297456-20297460 are consumed and retired.
- Next fresh official seed is 20297461, but **no seed is reserved**. M790 begins with source audit and mechanism/correctness design.
- Current route: inspect pinned Macondo v0.13.9 Stop99 and current Mitsake search/stopping loops; preregister only if a compatible utility, calibration oracle, compute bound, and competitive path are clear.

## M789 result

- Bank-minus-fixed cluster spread delta: +19.9; two-sided Student-t 95% CI [-88.96,+128.76], n=5.
- Bank absolute mean spread: -27.7 across ten games; not crushed at the registered -40 threshold, but no strength claim.
- Mitsake decision-wall ratio: 1.161, 95% CI [1.141,1.181].
- Whole-process CPU ratio: 1.154, 95% CI [1.132,1.175].
- Strength advancement gate failed and both resource point estimates worsened. Do not confirm, promote, or repeat this policy unchanged. The interval is too wide to reject every game-clock allocation mechanism.

## Analysis integrity note

All five clusters passed panel/process integrity and seat swaps. The preregistered frozen analyzer stopped before writing because it looked for `games_detail.game_index`, while the frozen panel schema uses `index`. Frozen `m789_aggregate.py` was not edited; its hash matches the source freeze. A separate recovery analyzer changes that field lookup, adds shared-pairing/opposite-seat assertions, and preserves all registered summaries, thresholds, and inference. It generated `experiments/M-789_aggregate.json`; details and hashes are in `experiments/M-789_disposition.md`. Recovery analyzer: `mitsake/scripts/m789_aggregate_recovery.py`.

## Reproduction / continuation

Recreate the one-shot aggregate only from preserved M789 data:

```powershell
cd C:\GitHub\scrabble\mitsake
& .\.venv\Scripts\python.exe .\scripts\m789_aggregate_recovery.py --execute
```

The output already exists and the command refuses overwrite. Never rerun the retired M789 seed block.

For M790, read the current owner mission and gap matrix, then inspect the pinned Macondo `montecarlo/stopping_condition.go` and `ai/bot/elite.go` at v0.13.9 alongside Mitsake's production search and optional allocator loops. Resolve whether the existing SearchAgent's target is score spread or win probability and whether confidence bounds over move win rates are sound for that target. Build a small deterministic calibration/decision fixture before any fresh seed reservation. Do not assume Stop99 is directly transferable. Update H-M790 and the phase route with a concrete falsifiable design after that audit.

## Artifacts

- `experiments/M-789_disposition.md`
- `experiments/M-789_aggregate.json`
- `experiments/M-789_collection_progress.jsonl`
- `experiments/M-789_data/20297456-20297460/`
- Frozen preregistration, reservation, source freeze, startup logs, and frozen scripts under `experiments/M-789_*`
- Focused game-time-bank tests passed earlier; no new tests were run for this analysis-only closeout.

