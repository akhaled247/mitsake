---
title: Exact-endgame generator-order diagnostic screen results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame generator-order profile

Diagnostic-only bounded path. Prereg: `2026-12-07-exact-endgame-generator-order-preregistration.md`. No engine edits, games, benchmark, or official seed. Artifacts omit racks, boards, moves, words, winners, and M951 scores. Not unbounded-production evidence.

- Status: **NO_CANDIDATE**
- Candidate: **none**
- Diagnostic RNG: **0**; threshold **6**; budget **5000** ms; repeats **5**; bootstrap B **10000**.
- Timed solves recorded: **80** / 80.
- Knob: `internal_order` 0 vs 4 (history-based sort vs preserve generator order); `root_order=0`; `streaming=False`; `tt_action_ordering=False`; `fallback_policy=0`; `preserve_completed_root_action=False`.

## Primary (elapsed_ms treatment/control)

- Geomean of 8 position medians: **1.4617367310722804**
- Bootstrap 95% CI: **[0.9630927649484039, 3.0643140561231834]**
- Max position median ratio: **17.76009221196275**
- Gates: geomean<=0.90 False; CI upper<1.0 False; worst position<=1.25 False.

| position_id | trace | turn | median_ratio | control_median_ms | treatment_median_ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | `20298092` | 22 | 0.9340011558466575 | 2.5955000000000004 | 2.4242 |
| 1 | `20298093` | 22 | 1.2650350945900626 | 42.64190000000001 | 53.9435 |
| 2 | `20298094` | 22 | 0.9643427785530813 | 4.9443 | 4.768 |
| 3 | `20298095` | 24 | 0.8996843212907752 | 0.5701999999999999 | 0.513 |
| 4 | `20298104` | 24 | 0.9941011183684103 | 5.3739 | 5.3422 |
| 5 | `20298107` | 20 | 17.76009221196275 | 275.71259999999995 | 4896.6812 |
| 6 | `20298109` | 24 | 0.9642846123485581 | 405.1307 | 390.6613 |
| 7 | `20298110` | 20 | 1.1942649708829662 | 502.1631 | 599.7158000000001 |

## Secondary (descriptive)

- nodes geomean of position medians: **1.6709841352121209** CI [0.9962525431572714, 4.134087030325763]
- alpha_beta_cutoffs geomean of position medians: **1.623050489064627** CI [1.0317467935402318, 3.5660155185085]

## Integrity

- All complete no fallback: **True**
- Score-diff parity all pairs: **True**
- Legal action parity all pairs: **True**

## Limitations

Local public-state reconstruction and bounded diagnostic exact replays. Not a game, not paired court, not Macondo, not promotion, and not a transfer check onto unbounded production SearchAgent exact. Passing this screen does not change champion/defaults.

