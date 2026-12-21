# M1177 closeout: immediate score opportunity cost across M1126 traces

**No large score-selection deficit found in the depth-2 arm.** The replay covered **1,893** Mitsake decisions in **160** games, regenerating the complete legal play set from each public board/rack and matching every recorded play by placements. All 160 game traces completed without a legality mismatch. Runtime was **193.78 s** under the local NWL23 lexicon (SHA-256 in results).

| Depth-2 outcome | Play turns | Mean max-score regret | Median regret | Tied max legal score |
|---|---:|---:|---:|---:|
| Mitsake wins | 525 | 2.30 points | 0 | 65.3% |
| Mitsake losses | 418 | 2.63 points | 0 | 58.1% |

Win-minus-loss mean-regret difference was **−0.33 points** (40-cluster bootstrap 95% CI **[−1.06,+0.38]**), which crosses zero. Max-score-tie rate was **+7.2 percentage points** higher in wins (CI **[+0.7,+13.7]**). This modest association may indicate that wins more often included a score-maximal play, but mean sacrificed score did not differ clearly and the outcome split is confounded by racks and board states. It does not justify a score bonus or prove that a different move would improve wins.

Control showed the same direction for tie rate (+6.1 pp, CI **[−0.2,+12.5]**) and an uncertain mean-regret difference (−0.45, CI **[−1.34,+0.41]**). Phase means are retained in the result artifact; no phase was selected after seeing outcomes for a separate gate. Immediate-score regret omits leave value, opponent replies, and game equity. No source/default/seed changed.

One initial invocation stopped at a first-turn state with no legal play. Before an aggregate was produced, the runner was corrected to record zero regret for no-play states and treat exchanges/passes separately; the complete rerun covered all 160 games. No outcome aggregate was inspected before that correction.

Artifacts: `M1177_full_trace_score_opportunity_preregistration.md`, `M1177_full_trace_score_opportunity_diagnostic.py`, `M1177_progress.jsonl`, and `M1177_full_trace_score_opportunity_results.json`.
