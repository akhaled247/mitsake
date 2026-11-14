# M493 results ? 10s paired feasibility screen

Feasibility gate **passed**. Both Macondo v0.13.9 policies completed all five games on common seeds 20268293?20268297, for 10/10 complete games total. Both arms had zero truncations, all recorded turns were legal, and neither helper timed out or panicked. Configured context was 10,000ms per decision with one simulation thread; subprocess safety timeout was 15s.

| Arm | Completed | Truncated | Panel wall time |
|---|---:|---:|---:|
| `SIMMING_BOT` | 5/5 | 0 | 640.5s |
| `SIMMING_INFER_BOT` | 5/5 | 0 | 634.5s |

Telemetry contains 238 decision events. M493 was preregistered for feasibility only, so no comparative strength statistic is calculated or interpreted. A fresh separately preregistered paired ablation may proceed at this configuration. Exact panel outputs are in `M-493_plain_results.json`, `M-493_infer_results.json`, and their turn JSONL files.
