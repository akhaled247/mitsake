# M759 disposition: fixed-root parallel allocation screen

## Plain-language result

The equal-work comparison passed its integrity gates. On eligible decisions, both arms evaluated the same first 12 ranked roots with 96 evaluations, and all 16 worker counters reconciled. The treatment-minus-control mean-spread deltas were +72 and -28 on the two paired seed clusters, for a descriptive mean of +22. Both arms finished 1–3 W/L. This is a mixed, two-cluster signal; it does not establish stronger play.

M759 corrects M758's protocol failure. The paired allocator remains opt-in. The current champion and production defaults are unchanged.

## Frozen comparison and integrity

- Control: `parallel_uniform_fixed12`, eight independent trials per root.
- Treatment: `parallel_paired_sequential_halving`, staged shared-world schedule with visits `[2,2,2,2,2,2,6,6,6,14,26,26]` by root rank.
- Both used the same first 12 `equity_score_union` roots, 96 scheduled evaluations per active decision, NWL23, depth 2, a 6000 ms cap, 16 workers, and pinned Macondo v0.13.9 SIMMING.
- All eight games completed. Seat-swapped initial rack/bag fingerprints matched between arms for each seed; collector/helper CPU coverage and all 16 worker counters passed. Full/fallback accounting reconciled for every decision.
- Local checks covered two reachable positions with identical ordered root IDs and exact work, symmetric fail-closed behavior with fewer than 12 roots, deterministic replay, and cap fallback.

Game 0 in each seed cluster starts with Mitsake on the common initial board; its first ordered candidate root IDs matched across arms. Game 1 starts with Macondo, whose opening diverged between arms, so later public positions are not identical merely because the seed and initial tile fingerprints match.

## Results

| Seed | Uniform mean spread | Paired mean spread | Descriptive difference | Active decisions, uniform / paired |
|---:|---:|---:|---:|---:|
| 20297198 | -37.0 | +35.0 | +72.0 | 21 / 21 |
| 20297199 | -8.5 | -36.5 | -28.0 | 24 / 22 |

Pooled W/L was 1–3 for both arms. Neither arm had a cap hit or depth-1 fallback. Per-decision work was equal; total evaluations differed on seed 20297199 because the games diverged and produced different numbers of Mitsake decisions (2304 uniform, 2112 paired).

Across the two clusters, Mitsake CPU was 66.3 seconds uniform and 66.6 seconds paired. Mitsake decision wall was 15.0 seconds in each arm; paired was 1.2 seconds slower on seed 20297198 and 1.2 seconds faster on seed 20297199. These few games do not support a time or strength claim. Macondo CPU and game-total wall also varied with the divergent game trajectories.

No inferential interval is reported for two clusters. Do not pool these data into a confirmatory result or tune from individual seed outcomes.

## Interpretation and next action

The M759 pilot supports a clean, reproducible fixed-root comparison but gives an unstable strength signal and no demonstrated efficiency gain. The mechanism remains worth a fresh replication because one seed favored paired allocation and one favored uniform, while aggregate Mitsake decision wall was tied.

Next: run a preregistered eight-cluster replication on fresh seeds with the M759 package frozen, no interim looks or tuning, the same per-decision budgets, and the same validity audit. Treat the replication as development evidence; decide afterward whether a powered independent confirmation is justified. Continue capturing total game thinking time and opponent wall separately before claiming the integration-efficiency objective.

## Artifacts and reproduction

- Preregistration: `M-759_fixed_root_parallel_allocation_preregistration.md`
- Freeze and reservation: `M-759_source_freeze.json`, `M-759_seed_reservation.json`
- Integrity audit: `M-759_integrity_audit.json`
- Raw panels and process records: `M-759_data/<arm>/<seed>/`
- Aggregate: `M-759_aggregate.json`
- Reproduce audit: `cd mitsake; .venv/Scripts/python.exe scripts/m759_integrity_audit.py`
- Reproduce aggregate: `cd mitsake; .venv/Scripts/python.exe scripts/m759_aggregate.py`

Seeds 20297198–20297199 are retired. The next fresh official seed is 20297200. No promotion or default change is authorized.
