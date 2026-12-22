# M1318 leave-value terminal pilot preregistration

**Scope:** local development diagnostic only. No official match seeds, Macondo panel, champion change, or strength claim.

## Question

On fresh NWL23 public positions, do current KLV2 root choices produce better terminal W/D than the original portable per-tile/synergy leave fallback already in `evaluate.py`, when both rank the same full legal move set by `move score + leave value`?

## Position collection

- Try fresh self-play game seeds `13182001-13182128`; these are not benchmark seeds.
- Use the frozen current SearchAgent on both seats to generate games. Retain the first player-0 public view per game with at least 10 board tiles and bag count 20-45; stop after 16 distinct roots.
- Before any terminal simulation, compute the two root choices over the same complete legal play set. KLV2 is the current local lookup; fallback forces only `klv2_leave` to return unavailable, exposing the existing portable `TILE_LEAVE` plus synergy heuristic. Tie order is score then existing deterministic move tie key.
- If fewer than 4 of 16 roots change action, stop with low activation and no terminal worlds.

## Paired terminal continuations

For every changed root, sample four physical hidden-rack/bag assignments from that view’s public unseen multiset. Apply both root actions in every same assignment and run both fixed continuation policies: native max-score and current depth-one 6x12 SearchAgent under the existing 200ms continuation cap. Randomized execution order is fixed from each assignment ID. Replay every public trace independently and require all games to reach a legal terminal state.

Primary development measure is root-cluster mean actor W/D points (win 1, draw 0.5, loss 0); supporting measure is spread. Report each continuation policy separately and combined paired deltas with a root-cluster bootstrap interval. Require an aggregate candidate-minus-current point estimate above zero with no negative sign in either continuation policy to continue investigation; this small screen is not promotion evidence. Inconclusive or negative values stop this candidate before any official panel.

## Integrity and licensing

Use only public views plus independently sampled hidden worlds. Record hashes for code, lexicon and local table metadata; do not write KLV2 values, copy the table, bundle it, or transfer it outside this local workspace. Keep per-world actions, terminal values and replay checks for reproducibility. No criteria may be revised after results.
