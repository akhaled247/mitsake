# M1371 closeout — positive point estimate, registered gate not met

**Disposition: no ladder-clear claim.** The prospective 20-cluster current-champion panel against Macondo v1.0.8 SIU `go auto` passed the blind audit. Mitsake scored 23 wins, 0 draws, 17 losses with mean spread +23.225. The seed-cluster bootstrap 95% interval was [-16.725,+62.650], so the registered lower-bound requirement failed despite the point estimate exceeding +8.

Both engines used one worker and the same 2,000 ms per-decision cap. Mitsake used 828.5 ms/game on average; Macondo used 21,238.8 ms/game. The result is a positive but noisy fair-clock signal, not evidence that Mitsake beats every Macondo ladder rung. `go auto` is reported literally and not relabeled `SIMMING_BOT`.

The next replication keeps the same gates and configuration but uses an independent 129-cluster block. Sample size uses M1371's cluster spread SD of 94.05 and mean +23.225: the normal approximation needs about 64 clusters just for the point-estimate lower bound to reach zero and about 129 for 80% power if that effect replicates. The large independent replication is intended to distinguish a real gain from M1371's sampling noise.

Evidence: `M1371_results.md`, `M1371_summary.json`, `M1371_main_audit.json`, source freeze, and raw panel records.
