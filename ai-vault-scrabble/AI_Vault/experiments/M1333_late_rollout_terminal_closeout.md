# M1333 closeout — extra late-game trials

## Result

The fresh activation screen changed 8/32 late-game actions when increasing depth-one search from 6×4 to 6×16. Mean native-call time rose from 74.42 ms to 270.78 ms. The preregistered minimum activation threshold passed.

On 8 changed roots, 12 fresh paired hidden worlds per root produced 96 pairs / 192 terminal games. All 192 game traces passed independent legality, score, tile-conservation, forced-root and terminal replay checks. Across all 32 root clusters, with the 24 unchanged roots contributing zero, candidate-minus-control match points were **+0.0078125**, cluster-bootstrap 95% CI **[-0.0104167,+0.0286458]**. W/D transition counts were candidate-only win 8, tie 83, control-only win 5; mean root spread delta was +2.997.

**CLOSED / NO LOCAL VALUE SIGNAL.** The preregistered positive lower-bound gate failed. More depth-one trials changed late decisions but did not demonstrate better terminal outcomes. No fair-clock match, default change, or strength claim is justified. This weakens sampling-variance reduction as the next late-game route; pursue a materially different search mechanism.

## Integrity

The independent audit reproduced all 96 paired records, 192 successful game replays, transition counts, mean and exact bootstrap interval. Hidden assignments and word-bearing traces were not persisted. Fresh root seeds were 13330001–13330032; terminal-world IDs were used once. The local Macondo Zig v1.0.8+NWL23 adapter ran with 2,000 ms per decision and four workers. Root states came from max-score self-play, so the result is a development signal rather than an estimate on competitive game states.

Artifacts: `M1333_late_rollout_budget_activation_preregistration.md`, activation script/JSON, terminal preregistration, terminal runner, progress JSONL, summary JSON, and `M1333_terminal_audit.json`.
