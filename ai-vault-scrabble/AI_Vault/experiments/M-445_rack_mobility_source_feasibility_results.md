# M445 result: rack-mobility source feasibility

## Outcome

All 15 games completed on the five fresh paired seeds. The whole collection took 147.705 seconds. The mobility policy took 97.320 seconds for five games, within its 1,800-second cap.

| Policy | Qualifying game groups | Exact-eligible rows | High-branch rows | Maximum slate |
|---|---:|---:|---:|---:|
| Greedy | 2/5 | 8 | 2 | 18 |
| Static equity | 1/5 | 6 | 2 | 19 |
| Rack mobility | 4/5 | 13 | 5 | 20 |

Against greedy, mobility-only / greedy-only groups were 3/1 (one shared group, no neither); against equity they were 3/0 (one shared group, one neither). The registered pilot screen passed: mobility reached at least two qualifying groups and exceeded greedy by at least one net paired group.

## Interpretation

This is a promising source-generation feasibility signal, not a strength result. It does not establish statistical superiority, and it does not show that the chosen moves are strategically better. The mobility policy's 97-second runtime for five complete games is practical for a source pilot under the registered budget.

Proceed only to the preregistered fresh 30-seed confirmation using the existing M439 group-yield and paired exact McNemar/Holm criteria unchanged. Keep M431 opt-in/default-off; do not inspect action or value fields or change champion/default/EX-182.

## Reproduction and artifacts

Run the frozen M445 supervisor and then the public audit. The 65-input implementation freeze and hash manifests are in this directory. Public audit: `M-445_public_audit.json`; collection checkpoint: `M-445_collection_manifest.json`.
