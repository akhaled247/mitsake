# M1205 Macondo v1.0.8 cumulative clock p1 preflight closeout

**Verdict: PASS for clock enforcement and the p1 bridge route; no strength inference.** One preregistered seedless NWL23/English game completed at development seed `118500617`, one thread, Mitsake CUSTOM_BOT p1 (6 roots × 4 depth-one trials) and SIMMING_BOT p2 (`minSimPlies=2`).

The instrumented Macondo v1.0.8 runner (source commit `47c8c952c477f90d117659651773e526d16bb69e`, binary SHA-256 `83D537502A05945D050DE8D85196DB2676E108EA40E5C0C894B2504BC90E49C3`) emitted 23 valid timing rows. Both seat clocks had continuous remaining-time accounting, all per-call charges stayed within remaining time and turn caps, and each total stayed below 60,000 ms. Mitsake p1 used 6,808 ms over 12 decisions. Its 12 worker actions matched the 12 p1 timing rows; zero worker errors. Outcome fields were not inspected.

Preregistration: `M1205_macondo_v108_cumulative_clock_p1_preregistration.md`. Raw clock and worker evidence: `.tools/macondo-v1.0.8/m1205-cumulative-clock-p1/`. M1203 and M1204 startup-stop records document their retired development seeds and setup causes.