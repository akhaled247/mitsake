# M438 public endgame source-policy illumination pilot

## Result

All 15 self-play games completed across the three deterministic source policies on five paired seeds in 70.211 seconds. The 16-input implementation freeze verified before launch; all three policy batches passed their 900-second caps, and the public-summary integrity audit passed.

| Source policy | Exact-eligible rows | High-branch rows | Qualifying game groups | Paired seeds with a qualifying group | Maximum exact-eligible slate |
| --- | ---: | ---: | ---: | --- | ---: |
| Greedy score | 17 | 2 | 2/5 | 20267495, 20267498 | 18 |
| Static equity | 7 | 2 | 2/5 | 20267495, 20267499 | 20 |
| Frontier seeking | 16 | 6 | 4/5 | 20267496-20267499 | 18 |

The frontier policy produced qualifying game groups on two more paired seeds than greedy and static-equity policies in this small screen. It also produced six high-branch rows, compared with two for each control. This is an exploratory feasibility signal with only five paired games per policy; it is not a reliable source-rate estimate and does not establish statistical superiority.

No move identities, candidate values, score outcomes, validation data, or test data were analyzed. This result concerns reachable public endgame phenotypes only. It provides no evidence for M431 or competitive playing strength. A fresh source-feasibility replication is required before using frontier-seeking to produce a downstream evaluation cohort.

## Reproduction

```powershell
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m438_generator_supervisor.py
.\mitsake\.venv\Scripts\python.exe mitsake\scripts\m438_generator_public_audit.py
```

See the implementation freeze, aggregate manifest, three policy manifests/traces, public audit, and feasibility decision JSON in this directory.
