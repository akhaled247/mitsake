---
title: Exact-endgame MTD(f) diagnostic screen results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame MTD(f) profile

Diagnostic-only bounded path. Prereg: `2026-12-07-exact-endgame-mtdf-preregistration.md`. No engine edits, games, benchmark, or official seed. Artifacts omit racks, boards, moves, words, winners, and M951 scores. Not unbounded-production evidence.

- Status: **NO_CANDIDATE**
- Candidate: **none**
- Diagnostic RNG: **0**; threshold **6**; budget **5000** ms; repeats **5**; bootstrap B **10000**.
- Timed solves recorded: **80** / 80.
- Knob: `root_order` 0 vs 14 (existing MTD(f)); `internal_order=0`; `streaming=False`; `tt_action_ordering=False`; `fallback_policy=0`; `preserve_completed_root_action=False`.

## Primary (elapsed_ms treatment/control)

- Geomean of 8 position medians: **0.745165412721466**
- Bootstrap 95% CI: **[0.41788266284655556, 1.161526323026175]**
- Max position median ratio: **1.6873822975517891**
- Gates: geomean<=0.90 True; CI upper<1.0 False; worst position<=1.25 False.

| position_id | trace | turn | median_ratio | control_median_ms | treatment_median_ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | `20298092` | 22 | 1.3266113911920336 | 2.4001 | 3.184 |
| 1 | `20298093` | 22 | 0.6527945758158173 | 44.0693 | 28.7682 |
| 2 | `20298094` | 22 | 1.036247495936803 | 5.2914 | 5.4832 |
| 3 | `20298095` | 24 | 1.6873822975517891 | 0.5841000000000001 | 0.9856000000000001 |
| 4 | `20298104` | 24 | 1.0341620910989096 | 5.1724 | 5.3491 |
| 5 | `20298107` | 20 | 0.8774887479552153 | 294.5909 | 258.5002 |
| 6 | `20298109` | 24 | 0.5677839391732978 | 423.6955 | 240.5675 |
| 7 | `20298110` | 20 | 0.12184592062604273 | 501.8699 | 61.1508 |

## Secondary (descriptive)

- nodes geomean of position medians: **0.9703205943661782** CI [0.4506623487630019, 1.7855775630857116]
- mtdf_passes: ratio_undefined=true (non-positive paired values)
  - position 0: control_median=0 treatment_median=2
  - position 1: control_median=0 treatment_median=2
  - position 2: control_median=0 treatment_median=2
  - position 3: control_median=0 treatment_median=2
  - position 4: control_median=0 treatment_median=2
  - position 5: control_median=0 treatment_median=3
  - position 6: control_median=0 treatment_median=21
  - position 7: control_median=0 treatment_median=3

## Integrity

- All complete no fallback: **True**
- Score-diff parity all pairs: **True**
- Legal action parity all pairs: **True**

## Limitations

Local public-state reconstruction and bounded diagnostic exact replays. Not a game, not paired court, not Macondo, not promotion, and not a transfer check onto unbounded production SearchAgent exact. Passing this screen does not change champion/defaults.

