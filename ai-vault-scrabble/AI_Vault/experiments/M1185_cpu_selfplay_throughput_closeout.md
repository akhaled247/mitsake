# M1185 CPU self-play throughput closeout

Status: complete feasibility measurement; no engine or default change.

The preregistered runner generated 120 complete NWL23 native-top-k games on four local processes: 40 greedy top-2, 40 stochastic top-4, and 40 stochastic top-8. Seeds 118500000–118500119 are unique and used only for data generation. Every game terminated within the 180-ply cap, `Game.apply` accepted each action, and the tile invariant passed at game end. The JSONL preserves 2,891 nonterminal post-move rows (24.09 per game).

End-to-end time was 14.046 s: 30,756 games/hour and 740,970 positions/hour on this machine. The preregistered 100,000 games/hour threshold was not met. At the measured rate, 27 million games would take about 878 hours (36.6 days), so reproducing a corpus of that scale by this recipe is not the next local research investment. This short run is a scaling estimate; it does not establish sustained throughput, training quality, or playing strength.

Input hashes: NWL23 `fe303b9bee29cfe56415913e8c16bdc7c457631297bb1b74d242b16461dd540b`; native extension `ae4b7d0916ca3a37df2ed67fecc731ebf0011614ccf0e2a8f0016455add92e51`; runner `83d476373fe40ace39a5306cabce6d4baf9995bd790d1de5378c29d0105814b9`.

Artifacts: `M1185_cpu_selfplay_throughput_preregistration.md`, `M1185_cpu_selfplay_throughput_games.jsonl`, `M1185_cpu_selfplay_throughput_results.json`, and `mitsake/scripts/m1185_cpu_selfplay_throughput_probe.py`.
