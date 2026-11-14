# M491 results ? 3s inference-simming characterization

All 20 preregistered games on seeds 20268253?20268272 completed in 965.6s. All were NWL23, untruncated, and telemetry covers 503 decisions. Macondo v0.13.9 `SIMMING_INFER_BOT`, one thread, used a configured 3,000ms decision context; no deadline panic occurred.

| Seed | Mitsake started | Mitsake spread | Result |
|---:|:---:|---:|:---:|
| 20268253 | yes | -29 | L |
| 20268254 | no | -64 | L |
| 20268255 | yes | -16 | L |
| 20268256 | no | +167 | W |
| 20268257 | yes | +46 | W |
| 20268258 | no | -122 | L |
| 20268259 | yes | +122 | W |
| 20268260 | no | +100 | W |
| 20268261 | yes | +197 | W |
| 20268262 | no | -79 | L |
| 20268263 | yes | -19 | L |
| 20268264 | no | -34 | L |
| 20268265 | yes | -124 | L |
| 20268266 | no | +41 | W |
| 20268267 | yes | +126 | W |
| 20268268 | no | +122 | W |
| 20268269 | yes | -172 | L |
| 20268270 | no | -35 | L |
| 20268271 | yes | -96 | L |
| 20268272 | no | -99 | L |

Mean spread **+1.60 points/game** (SE 24.01; two-sided 95% t interval df=19 [-48.66, +51.86]). Record: 8 wins, 12 losses. The interval crosses zero and both preregistered advantage/disadvantage criteria fail: classify inconclusive. The predicted Macondo advantage is not supported by this sample, but is not falsified. No strength claim, promotion, or default/champion change.

Per-decision wrapper time includes process overhead and can exceed the nominal 3,000ms context. Mitsake median/p90/max: 846.6/1942.8/3218.1ms. Macondo median/p90/max: 3099.4/3164.1/3359.3ms. The panel JSON interval uses a normal approximation; interpretation uses the preregistered t interval.
