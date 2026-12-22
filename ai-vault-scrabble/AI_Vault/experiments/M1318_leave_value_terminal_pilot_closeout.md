# M1318 leave-value terminal pilot closeout

**Verdict: stop the KLV2 substitution hypothesis at this screen.** The preregistered cross-continuation consistency gate failed; do not promote or run an official panel from this result.

Sixteen fresh NWL23 public roots were collected from seeds 13182001–13182128. KLV2 and the checked-in portable leave fallback selected different legal placements on 8/16 roots. For each changed root, four shared physical hidden rack/bag assignments were replayed under native max-score and depth-one 6x12 continuations, yielding 128 terminal games. All reached a legal terminal state and passed independent trace replay.

KLV2-minus-portable actor match-point delta was **-0.125/root** under max-score continuation (root-cluster bootstrap 95% CI [-0.21875, 0.00000]) and **+0.15625/root** under depth-one continuation ([-0.09375, +0.40625]). Equal-policy-weight combined delta was **+0.015625/root** ([-0.140625, +0.171875]); mean spread delta was -10.65625 points. The max-score point estimate is negative, so the prospective requirement for positive aggregate effect with no negative continuation direction is not met. Small sample uncertainty is large; this is a local development diagnostic, not a strength estimate.

No KLV2 contents or lookup values were written or transferred. The source freeze records code, lexicon and table metadata without the table path or hash. No engine source/default or official benchmark seed changed.

Reproduction: `mitsake/scripts/m1318_leave_value_terminal_pilot.py` collected and replayed the frozen matrix; `mitsake/scripts/m1318_analyze_leave_value_terminal_pilot.py` reproduces the paired summaries from the root and progress records. Evidence: `M1318_leave_value_terminal_pilot_source_freeze.json`, `_roots.json`, `_progress.jsonl`, `_results.json`, and `_analysis.json`.
