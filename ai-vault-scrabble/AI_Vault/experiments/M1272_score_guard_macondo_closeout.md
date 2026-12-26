# M1272 score-guard Macondo panel closeout

Date: 2026-12-21

## Registered external comparison

Both 80-game arms (40 shared seat-swapped clusters) passed independent legal
replay and clock audits with zero errors. The source and dependency freeze
verified 223 source files and 513 present dependencies. Seeds 20302827-20302866
were consumed after the registered paired analysis completed.

Guarded-minus-raw paired match-point delta was -0.00625, with 95% cluster
bootstrap CI [-0.1250,+0.10625]. Raw W-D-L was 29-0-51; guarded was 28-1-51.
Paired mean spread difference was -0.1125, CI [-22.0625,+21.8000]. Neither
registered external signal gate passed. This is no demonstrated gain, not
evidence that the guard is harmful. No champion default changed.

## Clock use

Both engines requested 2,000 ms per decision and passed the symmetric 2,050 ms
elapsed audit cap. Descriptive per-decision timing from the hashed actor turn
telemetry shows that native depth-one 6x4 SearchAgent usually finishes far
before the cap:

- Raw / guard off: 1,007 decisions; median 55.756 ms, p95 189.991 ms, mean
  80.606 ms; 8 decisions exceeded 500 ms and 5 exceeded 1,000 ms.
- Guarded: 947 decisions; median 54.885 ms, p95 203.452 ms, mean 78.741 ms;
  9 exceeded 500 ms and 1 exceeded 1,000 ms.
- Mean game-total SearchAgent time was 1,014.6 ms raw and 932.1 ms guarded.
  Macondo averaged 17,558.0 ms per game across the two arms.

The common per-decision cap was matched, but realized game-total thinking time
was not. Future strength comparisons must keep reporting both. Uniformly
raising trial count is not the default next move; M1258 found no external gain
from 6x64 over 6x4 despite its much higher SearchAgent time. The next search
work should test selective computation on uncertain decisions and validate
root choice against independent held-out worlds.

The clock-only distribution and input hashes are in
`M1272_clock_usage_diagnostic.json`; registered paired results are in
`M1272_summary.json` and `M1272_results.md`.
