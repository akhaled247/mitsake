# M494 results ? paired 10s rack-inference ablation

All 40 games completed on 20 common fresh seeds, with the same starting-seat assignment within each pair. Both arms were legal and untruncated under NWL23; no helper timeout or panic occurred. Plain arm wall time 2421.6s; inference arm 2483.1s.

| Seed | Plain Mitsake spread | Inference Mitsake spread | Paired difference (infer ? plain) |
|---:|---:|---:|---:|
| 20268298 | -81 | -81 | +0 |
| 20268299 | -257 | -183 | +74 |
| 20268300 | +140 | +206 | +66 |
| 20268301 | +157 | +157 | +0 |
| 20268302 | +59 | +59 | +0 |
| 20268303 | -193 | -193 | +0 |
| 20268304 | +177 | +141 | -36 |
| 20268305 | -85 | -48 | +37 |
| 20268306 | -112 | -112 | +0 |
| 20268307 | -17 | -17 | +0 |
| 20268308 | +94 | +94 | +0 |
| 20268309 | +23 | +38 | +15 |
| 20268310 | -60 | +125 | +185 |
| 20268311 | -216 | -216 | +0 |
| 20268312 | -209 | -208 | +1 |
| 20268313 | -46 | -224 | -178 |
| 20268314 | -38 | -38 | +0 |
| 20268315 | -9 | +138 | +147 |
| 20268316 | +98 | +98 | +0 |
| 20268317 | -138 | -138 | +0 |

Primary paired difference averaged **+15.55 Mitsake points/game** (SE 15.85; 95% paired t interval, df=19 [-17.61, +48.71]). The interval crosses zero and both preregistered effect criteria fail: **inconclusive**. Point estimate favors the plain Macondo policy by 15.55 points in this sample, opposite the predicted inference benefit, but this is not statistically supported. There were 2 negative, 7 positive, and 11 zero paired differences.

Arm summaries: plain Mitsake 7?13, mean spread -35.65; inference 9?11, mean spread -20.10. These unpaired arm summaries are secondary; the registered paired contrast is primary. No official ladder, default, or champion change.
