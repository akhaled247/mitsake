# M-1034 source selection (2026-12-13)

## Context

M-1033 closed with 0/12 root action change on late-bag phase-stream reply. M-1032 authorized **non-allocator** inner/reply mechanisms targeting rank noise under fixed **12×64** work.

## Selected

**`counter_score_min_top4`** — score-based pessimistic opponent reply among top-4 score lines. Distinct from M-1007 equity threat-min, M-1022 spread-min, M-1012 opp-leave-min, M-1024 own-leave-max, M-1029 reply `max_equity`, M-1033 phase-stream.

## Not selected

| Idea | Reason |
| --- | --- |
| `spread_min_top4` retune | M-1022 failed; user exclusion |
| `equity_softmax_*` reply screens | M-1033 phase-stream failed; stream family deferred |
| `rack_point_control_variate` | requires parallel rollouts; work-model change |
| `counter_search*` | EX-224 closed |
| Allocators | M-1032 audit closed |