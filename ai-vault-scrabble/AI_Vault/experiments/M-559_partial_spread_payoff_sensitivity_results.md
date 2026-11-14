# M559 results: bounded common-completion sensitivity

**Status: sensitivity gate not supported; policy remains unidentified.** The 96 frozen M558 branches mapped one-to-one to M556 legal transition records. All retained 12 rack tiles with an empty bag; 24 had exact immediate go-out spreads and 72 remained unknown.

The conservative envelope used at most 12 scoring plays, each bounded by one 15-tile main word and seven 15-tile cross-words (each capped at 150 raw tile points times the maximum 3x letter and 3x word multipliers), plus a 50-point bingo. This gives 10,850 points per play, 130,200 future score per player, and a further 240-point absolute endgame spread adjustment. Unknown leaves ranged from -130,593 to +130,290 spread across the recorded states. This is intentionally loose and does not predict actual outcomes.

| Common unknown completion | Maximin value | Max primal/dual gap | H11 marginal interval width across all 12 rack worlds |
|---:|---:|---:|---:|
| -130,593 (lower) | -97,938.0014 | 0 | 1.0 for every rack |
| -151.5 (midpoint) | -107.8960 | 1.42e-14 | 1.0 for every rack |
| +130,290 (upper) | +97,724.2514 | 1.46e-11 | 1.0 for every rack |

All 4096x4 games passed row/column feasibility and the registered 1e-7 duality-gap limit. For every rack in every scenario, the full set of equilibrium row strategies permits an H11 probability anywhere from 0 to 1. No per-rack equilibrium intervals separated across scenarios (maximum separation 0; registered material threshold 0.05). Therefore the proposed common-completion sensitivity signal was not supported, and the partial payoff construction does not identify a rack policy. The very broad intervals also mean no stable policy conclusion follows from the known leaves.

**Limits:** this is only the registered reduced game. It assigns one common value to all unresolved branches, chooses the best immediate go-out whenever one exists, and omits other legal continuations. The bound is conservative, not informative. This does not show invariance under arbitrary branch-specific values, identify the correct policy, or measure strength.

Reproduce:

```powershell
mitsake/.venv/Scripts/python.exe mitsake/scripts/m559_partial_spread_payoff_sensitivity.py
```

Artifacts: preregistration, implementation freeze, runner, raw `M-559_partial_spread_payoff_sensitivity.json`, integrity audit, and this report. No seeds, production defaults, champion, or EX-182 court changed.

**Disposition:** close this constructed signaling-position line. The exact payoff work is useful for demonstrating where the information is missing, but the 72 unresolved continuation values and 6-second exact-search failure make another pass on this fixture poor value. Return to broad engine weakness discovery, beginning with a source-backed audit of the current frozen Macondo ladder baseline and the largest verified gap to strong opponents.
