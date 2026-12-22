# M1333 — held-out terminal value of extra late-game trials

## Question and scope

On the 32 fresh late-game roots already screened outcome-blind in M1333, does a 6×16 depth-one decision outperform 6×4 under fresh paired hidden worlds and pinned Macondo continuation? The earlier activation screen selected the actions only; it generated no outcome worlds. This is a local development value screen, not a whole-game strength claim.

## Frozen cohort and decisions

- Reconstruct one public bag 0–19, board-size ≥10 state for each seed 13330001–13330032 using the M1333 max-score self-play collector. Verify that reconstructed states and actions reproduce the activation artifact.
- Freeze the control 6×4 and candidate 6×16 actions before assigning worlds. Keep the same six equity candidates, depth one, max-score reply, hard immediate-score guard, exact-endgame routing, and 2,000 ms per-decision cap. No action or threshold changes are allowed after the activation result.
- Include all 32 root clusters in the estimate. Identical selected actions contribute exact zero in every paired world.

## Fresh worlds and continuation

- On each changed root, draw 12 independent physical opponent-rack/bag assignments from the public unseen multiset with IDs `M1333-world:v1:<root-id>:<index>`. These IDs are fixed before any terminal outcomes.
- Force each policy's action in the same assignment. Continue both with the same frozen 6×4 Mitsake policy and pinned local Macondo Zig v1.0.8+NWL23 `go auto`, four SIU/ONNX threads, and 2,000 ms per decision. Randomize paired arm order deterministically.
- Replay each terminal trace independently for legality, scores, tile conservation, forced root, and terminal W/D/spread. Persist only opaque root IDs, phase, action-change flag, paired terminal outcomes/spreads, timings, and audit state. Do not persist hidden assignments, racks, words, or traces.
- Any incomplete assignment or replay failure closes the screen without value inference. Never reuse a generated world ID.

## Frozen analysis and decision

Primary statistic is 6×16 minus 6×4 actor match points (win=1, draw=.5, loss=0), averaged over the 12 worlds per root and then over all 32 independent root clusters, with unchanged roots contributing zero. Use a 20,000-resample cluster bootstrap, deterministic seed 13330101. Report W/D/L transitions, spread, runtime and decision-time distributions. The local value gate requires all 32 roots reconstructed, at least 8 changed actions (the prior activation threshold), all terminal games to replay, positive mean MP delta, and a 95% cluster-bootstrap lower bound above zero. Failure closes the late-trial hypothesis with no match panel or default change. Passing only justifies a separately registered fresh-seed fair-clock Macondo comparison.

## Limits

Roots come from fresh max-score self-play, so successful local value does not establish transfer to competitive root distributions. This panel cannot establish full-game strength. NWL23, Macondo assets and word-bearing data remain local.
