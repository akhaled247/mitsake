---
title: Exact-endgame TT action-order diagnostic screen results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 exact-endgame TT action-order profile

Diagnostic-only bounded path. Prereg: `2026-12-07-exact-endgame-tt-action-order-preregistration.md`. No engine edits, games, benchmark, or official seed. Artifacts omit racks, boards, moves, words, winners, and M951 scores. Not unbounded-production evidence.

- Status: **NO_CANDIDATE**
- Candidate: **none**
- Diagnostic RNG: **0**; threshold **6**; budget **5000** ms; repeats **5**; bootstrap B **10000**.
- Timed solves recorded: **80** / 80.
- Knob: `tt_action_ordering` False vs True; `root_order=0`; `internal_order=0`; `streaming=False`; `fallback_policy=0`; `preserve_completed_root_action=False`.

## Primary (elapsed_ms treatment/control)

- Geomean of 8 position medians: **1.012645090392708**
- Bootstrap 95% CI: **[0.9747899704524449, 1.0524412709842839]**
- Max position median ratio: **1.1013364063864985**
- Gates: geomean<=0.90 False; CI upper<1.0 False; worst position<=1.25 True.

| position_id | trace | turn | median_ratio |
| ---: | --- | ---: | ---: |
| 0 | `20298092` | 22 | 1.021175530498091 |
| 1 | `20298093` | 22 | 1.0880735080654016 |
| 2 | `20298094` | 22 | 0.9525531996767614 |
| 3 | `20298095` | 24 | 0.9293265749456916 |
| 4 | `20298104` | 24 | 1.1013364063864985 |
| 5 | `20298107` | 20 | 0.990973599027349 |
| 6 | `20298109` | 24 | 1.0121101296519746 |
| 7 | `20298110` | 20 | 1.0177286662415945 |

## Secondary (descriptive)

- nodes geomean of position medians: **1.0** CI [1.0, 1.0]
- tt_action_probes: ratio_undefined=true (non-positive paired values)
- tt_action_hits: ratio_undefined=true (non-positive paired values)
- tt_action_promotions: ratio_undefined=true (non-positive paired values)

## Integrity

- All complete no fallback: **True**
- Score-diff parity all pairs: **True**
- Legal action parity all pairs: **True**

## Limitations

Local public-state reconstruction and bounded diagnostic exact replays. Not a game, not paired court, not Macondo, not promotion, and not a transfer check onto unbounded production SearchAgent exact. Passing this screen does not change champion/defaults.

