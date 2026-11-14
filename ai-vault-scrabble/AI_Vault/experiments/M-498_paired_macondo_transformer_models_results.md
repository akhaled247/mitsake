# M498 results ? paired transformer-model comparison

All 80 games completed on 40 common fresh seeds with identical seat assignment within each pair. Both arms were legal and untruncated under NWL23; no model/runtime failures occurred. Default wall time 881.3s; self-play wall time 903.9s. Turn telemetry contains 974 default-arm and 989 self-play-arm events.

| Seed | Default Mitsake spread | Self-play Mitsake spread | Paired difference (self-play ? default) |
|---:|---:|---:|---:|
| 20268438 | -156 | -57 | +99 |
| 20268439 | +73 | +99 | +26 |
| 20268440 | +62 | -40 | -102 |
| 20268441 | +36 | -76 | -112 |
| 20268442 | -101 | -101 | +0 |
| 20268443 | -81 | -95 | -14 |
| 20268444 | +79 | -3 | -82 |
| 20268445 | -25 | -27 | -2 |
| 20268446 | -83 | -15 | +68 |
| 20268447 | -87 | -30 | +57 |
| 20268448 | +124 | -96 | -220 |
| 20268449 | +75 | -16 | -91 |
| 20268450 | +6 | +42 | +36 |
| 20268451 | -226 | -36 | +190 |
| 20268452 | +78 | -109 | -187 |
| 20268453 | -25 | -139 | -114 |
| 20268454 | +140 | +243 | +103 |
| 20268455 | +132 | +53 | -79 |
| 20268456 | +98 | +25 | -73 |
| 20268457 | +142 | +102 | -40 |
| 20268458 | -48 | -158 | -110 |
| 20268459 | +110 | +54 | -56 |
| 20268460 | -52 | -16 | +36 |
| 20268461 | -246 | -153 | +93 |
| 20268462 | -184 | -115 | +69 |
| 20268463 | +2 | +2 | +0 |
| 20268464 | -65 | -7 | +58 |
| 20268465 | -141 | -28 | +113 |
| 20268466 | -6 | -6 | +0 |
| 20268467 | -12 | +68 | +80 |
| 20268468 | -23 | +177 | +200 |
| 20268469 | +2 | +206 | +204 |
| 20268470 | +223 | +75 | -148 |
| 20268471 | -62 | -121 | -59 |
| 20268472 | +105 | +52 | -53 |
| 20268473 | +25 | +123 | +98 |
| 20268474 | +17 | +21 | +4 |
| 20268475 | -128 | +11 | +139 |
| 20268476 | -10 | +20 | +30 |
| 20268477 | +19 | +57 | +38 |

Primary paired difference averaged **+4.97 points/game** (SE 16.14; two-sided 95% paired t interval, df=39 [-27.68, +37.63]). There were 17 negative, 20 positive, and 3 tied pairs. The interval crosses zero, so the model effect is **inconclusive**. The predicted self-play advantage against Mitsake is not supported by this replication; the earlier M487 point estimate does not generalize here. No claim about universal model strength follows.

Against EX-182, default Mitsake was 20?20 (mean spread -5.33); self-play Mitsake was 18?22 (mean spread -0.35). These unpaired summaries are secondary. No official ladder, promotion, default, or champion change.
