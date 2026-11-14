# M490 results ? matched 3s inference-simming screen

All five preregistered games (20268248?20268252) completed in 243.5s. There were no truncations; telemetry contains 133 decisions across five unique seeds. Macondo v0.13.9 NWL23 `SIMMING_INFER_BOT` returned valid actions throughout at a configured 3,000ms context. The 3s run avoided M489's timeout/panic.

| Seed | Mitsake started | Mitsake spread | Result |
|---:|:---:|---:|:---:|
| 20268248 | yes | -15 | L |
| 20268249 | no | +51 | W |
| 20268250 | yes | +246 | W |
| 20268251 | no | -168 | L |
| 20268252 | yes | -11 | L |

Mean spread **+20.6 points/game** (SE 66.92; t95 df=4 [-165.2, +206.4]); win record 2-3. Seat means: Mitsake starting +73.3 (n=3); Macondo starting -58.5 (n=2). The interval is very wide and supports no strength conclusion. Per the preregistered screen (mean > -40 and score rate >.15), the block is not crushed and a separately preregistered fresh characterization may proceed.

Observed Mitsake decision time median 727.5ms, p90 1720.0ms, max 2851.2ms. Macondo end-to-end wrapper time median 3099.1ms, p90 3190.2ms, max 3346.9ms. These wrapper times include process overhead; the nominal 3s context cap is not a hard bound on end-to-end wall time.

The panel JSON's interval uses a normal approximation; the interpretation above uses the preregistered t interval. No official ladder/default/champion change.
