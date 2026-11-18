# M616 results: empirical W/D/L objective versus spread

**Date:** 2026-11-14. **Family:** Evaluation/utility (streak 1). **Disposition:** Integrity passed; registered numerical gate inconclusive; comparison downgraded to exploratory due preregistration deviation. No objective/default/champion change.

## Frozen claim and execution

M616 compared the current `equity_score_union` root pool ranked by spread (A) with the same search ranked by the existing `empirical_win_prob` objective (B). The only intended arm difference was the objective. Both ran on paired NWL23 seeds 20270533-20270552 against pinned Macondo v0.13.9 SIMMING_BOT, 20 terminal games per arm, with the frozen EX-182 settings. Both panels completed with zero truncations. Combined elapsed collection time was 2,075.00 seconds (A 1,051.45s; B 1,012.26s).

## Integrity and preregistration deviation

The registered analyzer reports integrity **PASS**: exact seed coverage, matching frozen court inputs apart from the objective, terminal games, no rack telemetry, and all 20 frozen implementation/input hashes verified. The collection manifest SHA-256 is `98453b160d6c40c0c237d1478e411c9ab85c5195c212b615afdf0770512b59b2`; implementation-freeze SHA-256 is `0d9bfa7c32058a991d3e86e6eb76fa3eb5866fa55f0812394d1e4603e5468932`.

The collector streamed A's individual spreads and aggregate summary to stdout before B completed, contrary to the preregistered no-inspection rule. A's outcomes were therefore visible early. The frozen run was not changed, but the violation cannot be undone. The preregistered arithmetic is retained for audit; the whole comparison is **exploratory and non-confirmatory**, regardless of its numeric gate. See `M-616_protocol_deviation_amendment.md`. No independent confirmation may use this seed block.

## Results

| Arm | W-D-L | Mean spread | 95% panel CI | Full trials | 1.2s cap hits | Panel time |
|---|---:|---:|---:|---:|---:|---:|
| A: spread | 13-0-7 | +65.05 | [+18.13,+111.97] | 27,007 | 108 | 1,051.45s |
| B: empirical W/D/L | 14-0-6 | +41.60 | [+8.04,+75.16] | 27,005 | 93 | 1,012.26s |

Paired spread differences B-A by seed were `[-226,-158,-170,-86,-26,-50,-80,-31,-75,-6,181,43,74,35,50,192,33,26,-105,-90]`. Their mean was **-23.45 points**, with the preregistered paired t 95% CI **[-73.71,+26.81]** (df=19). This is inconclusive under the frozen rule; it misses the required mean >=+8 and lower bound >0. The B arm had one more win in the descriptive W/D/L count, but lower mean spread; the secondary W/D/L count does not replace the primary criterion. Both arms' absolute panel intervals were above zero against this pinned opponent, a court diagnostic only and not evidence that B improves over A or authority to promote.

The objective mechanism ran at essentially matched completed rollout work (27,005 vs 27,007 trials); B had fewer cap hits (93 vs 108) and lower panel time, but these descriptive differences do not demonstrate strategic improvement. No implementation correctness failure was indicated by the two focused Rust tests and the integrity audit.

## Interpretation and next work

This 20-pair panel does not establish that the W/D/L objective improves general competitive strength. The estimate is noisy and points toward lower spread, while the observed win count is slightly higher; the data do not resolve the tradeoff. Because A was exposed before B finished, none of these numbers may be presented as confirmatory. Do not tune the objective on this cohort or change the default/champion. A future test needs fresh seeds, captured output, and independent confirmation under the existing promotion court.

## Reproduction and artifacts

- Preregistration: `M-616_empirical_win_objective_preregistration.md`.
- Immutable input/source freeze: `M-616_implementation_freeze.json`.
- Deviation record: `M-616_protocol_deviation_amendment.md`.
- Collector and analyzer: `mitsake/scripts/m616_collect_objective_panel.py`, `mitsake/scripts/m616_analyze_objective_panel.py`.
- Raw panels and turn streams: `bench-external/M-616_A_spread_20270533_20270552.json` and `_turns.jsonl`; `bench-external/M-616_B_empirical_win_20270533_20270552.json` and `_turns.jsonl`.
- Collection manifest: `M-616_collection_manifest.json`; frozen analysis output: `M-616_objective_analysis.json`.
- Re-run the analyzer from `mitsake`: `.venv\\Scripts\\python.exe scripts/m616_analyze_objective_panel.py`.
