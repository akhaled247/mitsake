---
title: Exact-endgame PVS diagnostic screen results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame PVS profile

Diagnostic-only. Prereg: `2026-12-07-exact-endgame-pvs-preregistration.md`. No engine edits, games, benchmark, or official seed. Artifacts omit racks, boards, moves, words, winners, and M951 scores.

- Status: **NO_CANDIDATE**
- Candidate: **none**
- Diagnostic RNG: **0**; threshold **6**; budget **5000** ms; repeats **5**; bootstrap B **10000**.
- Timed solves recorded: **80** / 80.

## Primary (exact_seconds treatment/control)

- Geomean of 8 position medians: **0.7002630638764611**
- Bootstrap 95% CI: **[0.4223087979625289, 1.0303683821909442]**
- Max position median ratio: **1.0862191679370592**
- Gates: geomean<=0.90 True; CI upper<1.0 False; no position>1.25 True.

| position_id | trace | turn | median_ratio |
| ---: | --- | ---: | ---: |
| 0 | `20298092` | 22 | 1.0340555975476609 |
| 1 | `20298093` | 22 | 1.0862191679370592 |
| 2 | `20298094` | 22 | 0.9715942516177829 |
| 3 | `20298095` | 24 | 0.9810090159217342 |
| 4 | `20298104` | 24 | 1.074507164150399 |
| 5 | `20298107` | 20 | 0.9637777443538275 |
| 6 | `20298109` | 24 | 0.15179238823023625 |
| 7 | `20298110` | 20 | 0.3435850563342392 |

## Secondary (descriptive)

- Wall ms geomean of position medians: **0.7016502400316855** CI [0.42517195841143174, 1.0318783601384405]
- Nodes geomean of position medians: **0.6291715312329933** CI [0.33068343142753404, 1.008453634481001]

## Integrity

- All complete no fallback: **True**
- Score-diff parity all pairs: **True**
- Legal action parity all pairs: **True**

## Limitations

Local public-state reconstruction and SearchAgent exact replays. Not a game, not paired court, not Macondo, not promotion. Passing this screen does not change champion/defaults.

