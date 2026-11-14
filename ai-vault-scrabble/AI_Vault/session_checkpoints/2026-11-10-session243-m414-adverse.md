# Session 243 ? M-414 independent-start KG rejected

## Objective and preregistration

M-414 reran M-413's independent per-challenger paired KG warm-start treatment on a fresh cohort, keeping five methods, 96 discovery evaluations/method/root, 128 independent holdout worlds/root, ten game clusters, and the 240s/root cap. Preregistration fixed the primary contrast as independent-start KG minus common-start KG holdout regret, with a follow-up threshold of mean <= -1 and game-cluster 95% upper endpoint <0. Bootstrap seed: 4140001.

## Collection and integrity

- Macondo v0.13.8 `macondo-simming`; seeds 20267145?20267154; ten serial games completed, zero truncated.
- Panel: 3 wins/7 losses, mean spread -44.5. Match outcomes were not used for candidate selection/evaluation.
- M310: pass, 10/10 valid games, 237 trace rows, 117 search turns, 117 unseen-multiset checks, zero exclusions and privacy violations.
- Root selector: 30 roots, ten per frozen phase, 12 candidates/root. The progress manifest recorded the complete root roster before root 0 was evaluated.

## Results

All 30 roots completed under the registered caps: per-root min 29.47s, max 201.84s, sum 1,630.20s; five methods each received exactly 96 calls/root and every 128 x 12 holdout return vector was retained.

Primary: independent-start minus common-start mean regret +2.7103 points; game-cluster bootstrap 95% [+1.2811,+4.2142]. The gate failed adversely, falsifying the independent-start benefit prediction. Overall regrets: independent uniform 4.872, paired uniform 3.472, paired sequential 1.724, common-start KG 1.764, independent-start KG 4.474. Independent-start was materially worse in the middle phase (mean regret 6.440 vs 1.217 common-start). Phase summaries are descriptive.

Disposition: reject independent challenger streams for this KG rule. This is fresh-position move-identification evidence, not playing-strength evidence. Do not tune on M-414 roots or promote an allocator. Champion/default, M-380/M-407 no-go decisions, and EX-182 remain unchanged.

## Durable artifacts

- `experiments/M-414_independent_stream_knowledge_gradient_preregistration.md`
- `experiments/M-414_implementation_freeze.json`, `M-414_analysis_freeze.json`, `M-414_analysis_manifest.json`
- Panel `experiments/bench-external/M-414_observation_20267145_10games.json`; trace `experiments/traces/M-414_observation_20267145.jsonl`; M310 audit `experiments/M-310_live_data_audit_20267145_M414.json`
- Full results and 30-root progress journal: `experiments/M-414_independent_stream_knowledge_gradient_results.json[.progress.jsonl]`; report `experiments/M-414_independent_stream_knowledge_gradient_results.md`
- Runner: `mitsake/scripts/m414_independent_stream_knowledge_gradient.py`

## Continuation

Next hypothesis HY-M415: Top-Two Probability sampling. Russo (2016) chooses between the two actions with highest posterior probability of being optimal; transfer is uncertain under paired rack-conditioned returns and fixed-budget Scrabble rollouts. Preregister shared two-world paired starts, 96 equal-budget calls, paired sequential as primary comparator, common-start KG as a secondary mechanism comparator, and 128 independent holdout worlds. Use only fresh seeds starting 20267155; no tuning/reuse of M-410?M-414 roots.

Reproduction from `mitsake/`: run the M-414 panel/audit/analysis commands in its preregistration. M-414 is complete; proceed to M-415 only after freezing its implementation and gates.
