# EX-178 — throughput closure (OQ-T1, M-77)

**Ladder:** rung 13 remains **BLOCKED** regardless of positive confirm means until **`significant_win`** on a preregistered confirm.

## OQ-T1 dual gate

| Gate | Criterion | Result |
| --- | --- | --- |
| Micro-bench | ≥1.3× median ms/decision rust vs python on union court fixture | **PASS** — **2.78×** (`M-75_bench_search_wall_results.md`) |
| Whole-game SC-RUN | Median wall/game ≥20% below EX-171 SC-RUN (~209 s mean → target ≤167 s median) | **FAIL** — EX-178 SC-RUN median **850 s/game** (high Macondo/sim variance; one game **130 s**) |

**Artifacts:** `bench-external/EX-178_scrun_20263351_4games.json`, `bench-external/EX-171_scrun_20263301_4games.json`

## Strength (SC-RUN / confirm only)

| Panel | Mean spread (95% CI) | Gate |
| --- | --- | --- |
| EX-178 SC-RUN 4g | **+57.75** (−21.9 to +137.4) | ambiguous |
| EX-178 confirm 10g | **+21.9** (−54.7 to +98.5) | ambiguous |
| EX-178 main 20g | **−18.2** (−70.7 to +34.3) | ambiguous |

## Diagnostics (M-71)

Future EX-043 JSON includes `search_diagnostics` (cap-hit fraction, mean ms/decision). Not present on EX-178 artifacts (pre-M-71).
