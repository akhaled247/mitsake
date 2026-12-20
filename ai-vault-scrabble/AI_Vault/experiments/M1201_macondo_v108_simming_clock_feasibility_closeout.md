# M1201 Macondo v1.0.8 SIMMING clock feasibility

**FEASIBILITY PASS; NO STRENGTH INFERENCE.** One unpaired NWL23 game completed at development seed `118500613`. Macondo emitted 23 timing records: SIMMING p1 took 12 decisions totaling **18,916.2 ms**; Mitsake p2 took 11 decisions totaling **5,987.6 ms** at the Macondo `BestPlay` boundary. The persistent worker traced 11 p2 actions, all for player index 1, with zero errors; engine-side worker time summed to **2,024.4 ms**. Both actor totals were below the preregistered 60,000 ms threshold.

This demonstrates one complete game under a 60-second-per-side feasibility ceiling with the current 6×4 diagnostic profile. It does not show equal actual resource use (Mitsake used less time), reliability across seat swaps or seeds, competitive strength, or a 60-second cumulative hard clock in the stock Macondo binary. No game outcome was inspected. M1199/M1200 config/instrumentation stops remain preserved.

Instrumentation provenance: source tag v1.0.8 commit `47c8c952c477f90d117659651773e526d16bb69e`, one `fmt.Printf` timing-only insertion around `PlayBestTurn`; binary SHA-256 `7db88795890454d7c5a338a47fadfe8a04154010d9768c363d8d025fd9f6bdf3`. Artifacts are in `.tools/macondo-v1.0.8/m1201-simming-clock-p2/`.
