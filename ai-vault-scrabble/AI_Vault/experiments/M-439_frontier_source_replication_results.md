# M439 fresh frontier-source replication

## Result

All 90 games completed across the three policies on 30 fresh paired seeds in 323.122 seconds. All 16 frozen inputs verified before launch, each policy remained under its 900-second cap, and the public-summary audit passed.

| Policy | Exact-eligible rows | High-branch rows | Qualifying groups | Maximum slate |
| --- | ---: | ---: | ---: | ---: |
| Greedy score | 61 | 10 | 9/30 | 20 |
| Static equity | 54 | 11 | 9/30 | 24 |
| Frontier seeking | 104 | 12 | 11/30 | 18 |

Frontier qualified 11/30 groups, below the preregistered 12-group minimum. It qualified two more groups than either control, but the paired differences were weak: frontier-only/control-only counts were 6/4 against greedy and 8/6 against equity. One-sided exact McNemar p-values were 0.377 and 0.395; both Holm-adjusted p-values were 0.754. The source-confirmation gate failed.

The frontier policy generated more exact-eligible rows but only a small increase in high-branch rows; its maximum slate was lower than either control. This suggests frontier size alone is an incomplete proxy for move-slate width. It does not establish that the policy is useless in every regime, but it is a no-go for generating an M431 evaluation cohort under the registered criterion.

No action identities, candidate values, score outcomes, validation data, or test data were analyzed. No strength inference follows. M431 remains opt-in/default-off; champion and EX-182 gates are unchanged.

## Reproduction

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m439_generator_supervisor.py
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m439_generator_public_audit.py
```

Artifacts include the preregistration, 16-input freeze, aggregate and policy manifests/traces, public audit with paired tests, and decision JSON.
