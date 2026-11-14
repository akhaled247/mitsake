# M474 results: seeded bounded-PVS Macondo screen

Date: 2026-11-12. Status: exploratory screen completed; advancement gate failed.

## Frozen comparison

The preregistered comparison used root order 0 versus 13, five paired NWL23 Macondo v0.13.8 games per arm, seeds 20268143?20268147, 16 simulation threads, the pinned seeded helper, the same master seed, 1,200 ms per Mitsake decision, and a 300 ms reserve. Preregistration and implementation freeze were not changed after outcomes. The combined supervisor completed in 1497.4s (cap 7,200s); both arms returned 0 and completed all five games.

## Outcomes

| Measure | Control | Treatment | Frozen gate |
|---|---:|---:|---|
| Games complete | 5/5 | 5/5 | both 5/5 |
| Search decisions | 62 | 56 | descriptive |
| Mitsake decision time total | 45950.1 ms | 45736.8 ms | per-game means within ?5% |
| Mean Mitsake decision time/game | 9190.0 ms | 9147.4 ms | pass (-0.46%) |
| Maximum Mitsake decision | 1003.9 ms | 1070.1 ms | <=1,200 ms; pass |
| Mitsake decisions above 1,200 ms | 0 | 0 | zero; pass |
| Exact-eligible decisions | 6 | 1 | >=5 total; pass (7) |
| Exact solver completions | 6 | 1 | treatment >= control+1; **fail** |
| Mean spread | -78.6 | -88.0 | paired delta > -40 |

Paired treatment-minus-control spread deltas by seed were [122, -97, -47, 30, -55]; mean -9.4 points (range -97 to +122). This clears only the preregistered non-crushing screen. It is not evidence of strength improvement. No illegal move or harness failure was recorded.

## Interpretation

The runtime and compute gates passed, but treatment exact completions were 1 versus 6 in control despite seven eligible decisions across both arms. The result falsifies the preregistered whole-game expectation of at least one additional treatment completion for this screen. Since eligibility occurred on different evolving game trajectories, the result does not isolate conditional solver efficiency on identical endgame positions. Do not repeat the same screen or proceed to the 20-game confirmation. Keep champion, defaults, and EX-182 unchanged.

The control and treatment results are descriptive five-game samples against one opponent configuration. The paired mean of -9.4 is noisy and supplies no general strength claim.

## Reproduction and artifacts

- Preregistration: [`M-474_seeded_pvs_screen_preregistration.md`](M-474_seeded_pvs_screen_preregistration.md)
- Freeze: [`M-474_implementation_freeze.json`](M-474_implementation_freeze.json)
- Raw panel files: [`M-474-panel/`](M-474-panel/)
- Supervisor: `M-474-panel/M-474_supervisor.json`
- Reproduction command is recorded in the preregistration.
