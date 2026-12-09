---
title: Exact-endgame streaming diagnostic screen results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame streaming profile

Diagnostic-only bounded path. Prereg: `2026-12-07-exact-endgame-streaming-preregistration.md`. No engine edits, games, benchmark, or official seed. Artifacts omit racks, boards, moves, words, winners, and M951 scores. Not unbounded-production evidence.

- Status: **NO_CANDIDATE**
- Candidate: **none**
- Diagnostic RNG: **0**; threshold **6**; budget **5000** ms; repeats **5**; bootstrap B **10000**.
- Timed solves recorded: **80** / 80.
- Knob: `streaming` False vs True (existing streaming move generation); `root_order=0`; `internal_order=0`; `tt_action_ordering=False`; `fallback_policy=0`; `preserve_completed_root_action=False`.

## Primary (elapsed_ms treatment/control)

- Geomean of 8 position medians: **0.9765301158590919**
- Bootstrap 95% CI: **[0.6450748758397803, 2.0132400054418187]**
- Max position median ratio: **10.986792674799759**
- Gates: geomean<=0.90 False; CI upper<1.0 False; worst position<=1.25 False.

| position_id | trace | turn | median_ratio | control_median_ms | treatment_median_ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | `20298092` | 22 | 0.6191387238613097 | 2.9793 | 1.8446 |
| 1 | `20298093` | 22 | 0.637919244039663 | 45.0394 | 28.7315 |
| 2 | `20298094` | 22 | 0.7389199723392218 | 4.7721 | 3.5262000000000002 |
| 3 | `20298095` | 24 | 0.7763921113689095 | 0.6896 | 0.5354 |
| 4 | `20298104` | 24 | 0.5685791091770508 | 6.733099999999999 | 3.8283 |
| 5 | `20298107` | 20 | 10.986792674799759 | 291.55789999999996 | 3203.2862 |
| 6 | `20298109` | 24 | 0.6970116822475726 | 407.9352 | 284.3356 |
| 7 | `20298110` | 20 | 0.8382065587594107 | 489.30289999999997 | 410.1369 |

## Secondary (descriptive)

- nodes geomean of position medians: **1.6709841352121209** CI [0.9962525431572714, 4.134087030325763]
- generated_actions geomean of position medians: **0.3336181750414602** CI [0.20331482827980973, 0.6537797076530945]
- streamed_cutoff_nodes: ratio_undefined=true (non-positive paired values)
  - position 0: control_median=0 treatment_median=14
  - position 1: control_median=0 treatment_median=275
  - position 2: control_median=0 treatment_median=30
  - position 3: control_median=0 treatment_median=1
  - position 4: control_median=0 treatment_median=32
  - position 5: control_median=0 treatment_median=31419
  - position 6: control_median=0 treatment_median=2272
  - position 7: control_median=0 treatment_median=3214
- deadline_movegen_interruptions: ratio_undefined=true (non-positive paired values)
  - position 0: control_median=0 treatment_median=0
  - position 1: control_median=0 treatment_median=0
  - position 2: control_median=0 treatment_median=0
  - position 3: control_median=0 treatment_median=0
  - position 4: control_median=0 treatment_median=0
  - position 5: control_median=0 treatment_median=0
  - position 6: control_median=0 treatment_median=0
  - position 7: control_median=0 treatment_median=0

## Integrity

- All complete no fallback: **True**
- Score-diff parity all pairs: **True**
- Legal action parity all pairs: **True**

## Limitations

Local public-state reconstruction and bounded diagnostic exact replays. Not a game, not paired court, not Macondo, not promotion, and not a transfer check onto unbounded production SearchAgent exact. Passing this screen does not change champion/defaults.

