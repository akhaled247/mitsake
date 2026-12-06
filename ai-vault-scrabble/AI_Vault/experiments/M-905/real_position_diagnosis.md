# M905 post-screen real-position diagnosis

Date: 2026-11-30 UTC. This is descriptive analysis of a state observed identically in the registered M905 arms. It is not an independent sample, causal move-value estimate, or promotion result.

## Matched state

Cluster seed `20297530`, game 0, turn index 10, search player's rack `AEEHIRT`, scores `[220, 240]`, bag count 38. The exact board, rack, scores, bag count, and unseen-tile multiset match across arms. The pre-move board is:

```text
.......G.......
.......OS......
......COT......
......O.A......
......n.V......
.....OF.I......
.....XI.N......
......NAG.....U
......ED......N
.....Z.I.BRENTS
....FIrEWEED..E
.....P.U..GHI.W
.....P.........
.....Y.........
...............
```

## Arm choices and search evidence

- Uniform selected `12D HEP` for 21 points at candidate index 0. Its recorded root utilities were null because the deadline interrupted the round; the leading root had three observed trials.
- Progressive widening selected `13B TERAPH` for 30 points at candidate index 3. Its estimated utility was 30.14 after 16 observed trials. The equity-ranked index 1 root had utility 28.59 after 8 trials; root 0 had utility 8.91 after one trial.
- Both decisions hit the 400 ms cap. This example shows that progressive widening can finish useful root estimates and select a different, higher-scoring play at an identical real state. It does not establish that the selection is better: the full game finished at -34 search spread for uniform and -67 for progressive. Opponent SIMMING is stochastic and multithreaded, and the treatment move changes all following states, so that one-game difference cannot be attributed to this decision.

## Interpretation

This state agrees with the aggregate mechanism traces: progressive widening makes root utilities observable where uniform often falls back to equity order. M905's game-level result shows that those estimates were not reliable enough to improve spread over the tested budget, and the aggregate progressive thinking-time ratio was 1.033. Do not promote this allocator or infer a move bug from this position. A follow-up should evaluate candidate rankings on new matched states with independent continuation worlds and report spread and W/D/L separately; any speed claim must include full-game Mitsake thinking time.

Raw source: `data/20297530/{uniform_400ms,progressive_400ms}/turns.jsonl`; aggregate and integrity evidence remain in `analysis.json` and `results.md`.
