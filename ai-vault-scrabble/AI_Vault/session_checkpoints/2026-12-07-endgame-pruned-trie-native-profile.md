---
title: Native endgame pruned-trie bounded timing screen results
audience: agent
agent_load: default
date: 2026-12-07
---

# 2026-12-07 native endgame pruned-trie profile

Diagnostic-only bounded path. Prereg: `2026-12-07-endgame-pruned-trie-native-preregistration.md`. No production/default/global-trie change, games, Macondo, benchmark, or official seed. Artifacts omit racks, boards, moves, words, winners, and score values. Construction is included in total wall time.

- Status: **NO_CANDIDATE**
- Candidate: **none**
- Diagnostic RNG: **0**; threshold **6**; budget **5000** ms; repeats **5**; bootstrap B **10000**.
- Timed solves recorded: **80** / 80.
- Knob: `prune_endgame_trie` False vs True; `root_order=0`; `internal_order=0`; `streaming=False`; `tt_action_ordering=False`; `fallback_policy=0`; `preserve_completed_root_action=False`.

## Primary (total wall_ms treatment/control, includes prune build)

- Geomean of 8 position medians: **1.5242954524708163**
- Bootstrap 95% CI: **[1.0200571147049422, 2.3996845539974636]**
- Max position median ratio: **4.820991754125784**
- Gates: geomean<=0.90 False; CI upper<1.0 False; worst position<=1.25 False.

| position_id | trace | turn | median_ratio | control_median_ms | treatment_median_ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | `20298092` | 22 | 2.8565233906157603 | 3.2521000830456614 | 9.289699955843389 |
| 1 | `20298093` | 22 | 0.9911611447183485 | 44.971900060772896 | 44.57439994439483 |
| 2 | `20298094` | 22 | 1.8095048339557382 | 5.525600048713386 | 9.998599998652935 |
| 3 | `20298095` | 24 | 4.820991754125784 | 1.4720000326633453 | 7.096500019542873 |
| 4 | `20298104` | 24 | 1.9558804167619788 | 6.115199998021126 | 11.960599920712411 |
| 5 | `20298107` | 20 | 0.9636546780618385 | 284.42449995782226 | 274.0869999397546 |
| 6 | `20298109` | 24 | 0.7673739311762731 | 427.90690006222576 | 328.3646000782028 |
| 7 | `20298110` | 20 | 0.8158386358021513 | 487.9650000948459 | 398.1006999965757 |

## Secondary (descriptive)

- elapsed_ms geomean of position medians: **0.7009514900066603** CI [0.5840510478015732, 0.8031810620052069]
- nodes geomean of position medians: **1.0** CI [1.0, 1.0]
- prune_build_ms: ratio_undefined=true (non-positive paired values)
  - position 0: control_median=0.0 treatment_median=7.0084
  - position 1: control_median=0.0 treatment_median=6.6695
  - position 2: control_median=0.0 treatment_median=6.009600000000001
  - position 3: control_median=0.0 treatment_median=6.1831000000000005
  - position 4: control_median=0.0 treatment_median=6.3537
  - position 5: control_median=0.0 treatment_median=15.513900000000001
  - position 6: control_median=0.0 treatment_median=6.974
  - position 7: control_median=0.0 treatment_median=7.0097
- pruned_node_count: ratio_undefined=true (non-positive paired values)
  - position 0: control_median=0 treatment_median=291
  - position 1: control_median=0 treatment_median=766
  - position 2: control_median=0 treatment_median=196
  - position 3: control_median=0 treatment_median=266
  - position 4: control_median=0 treatment_median=317
  - position 5: control_median=0 treatment_median=5267
  - position 6: control_median=0 treatment_median=729
  - position 7: control_median=0 treatment_median=771

## Integrity

- All complete no fallback: **True**
- Score-diff parity all pairs: **True**
- Legal action parity all pairs: **True**

## Limitations

Local public-state reconstruction and bounded diagnostic exact replays. Not a game, not paired court, not Macondo, not promotion, and not a production-default or process-global trie change. Passing this screen does not change champion/defaults.

## Post-screen test validation

- `PYO3_PYTHON=../.venv/Scripts/python.exe`, `PYTHONHOME` set to the installed CPython base, then `cargo test`: **145 passed, 4 ignored**. Initial Cargo attempts without `PYTHONHOME` failed because the embedded interpreter could not import `encodings`; the configured environment resolved the runner issue.
- `.venv/Scripts/python.exe -m pytest --tb=line --override-ini addopts= -q`: **1688 passed, 3 skipped** in **789.38s**.
- Passing tests do not change the **NO_CANDIDATE** timing result. The candidate source is being reverted because all preregistered total-wall gates failed.

