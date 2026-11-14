# M488 results ? inference-simming frontier screen

Five preregistered games (seeds 20268223?20268227) completed in 125.2 seconds. All five were complete and legal under NWL23; the frozen opponent was Macondo v0.13.9 `SIMMING_INFER_BOT` with a 1.2-second decision context and one simulation thread. The 130 turn records cover 65 decisions per agent.

| Seed | Mitsake started | Mitsake spread | Result |
|---:|:---:|---:|:---:|
| 20268223 | yes | +114 | W |
| 20268224 | no | -138 | L |
| 20268225 | yes | +7 | W |
| 20268226 | no | +117 | W |
| 20268227 | yes | -29 | L |


Mean spread was **+14.2 points/game** (SE 47.75; two-sided 95% t interval, df=4: [-118.4, +146.8]). Mitsake won 3/5. Seat-start means were +30.7 over three games when Mitsake started and ?10.5 over two games otherwise. This screen is inconclusive and not a strength claim; it did not meet the preregistered crushed criterion, so the fresh M489 characterization proceeded.

Mitsake decision elapsed time: median 1012 ms, p90 1326 ms, max 2491 ms. Macondo end-to-end decision elapsed time: median 1093.1 ms, p90 1171.4 ms, max 1230.6 ms. These are observed wrapper timings; no claim of exact compute equivalence follows from wall time alone.

Artifacts: `M-488_results.json`, `M-488_turns.jsonl`, `M-488_preflight.json`, and `M-488_implementation_freeze.json`. The result panel's stored interval uses a normal approximation; the preregistered t interval above is used for interpretation.
