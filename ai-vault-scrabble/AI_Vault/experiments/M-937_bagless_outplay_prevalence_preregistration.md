# M937 preregistration: bagless outplay prevalence

## Question and scope

Measure how often reachable NWL23 Greedy-vs-Greedy states have an empty bag,
more than six combined rack tiles, and at least one legal play that uses the
acting player's entire rack. This estimates how often the M936 terminal branch
can affect the existing depth-two rollout on this local state generator. It
does not estimate move quality, strength, or match performance.

## Frozen method

- Lexicon: repository `mitsake/lexicons/nwl23.txt`, SHA-256
  `5254d44586c3af6a8530427b14ef0251af5aa47906ce32a45e4c229261b1456b`.
- Generator: two GreedyAgents, standard `Game` transitions, seed each game
  independently from the reserved block below; at most 160 plies per game.
- At each acting decision, count an eligible state iff `bag_count == 0` and
  `len(own_rack) + opponent_rack_size > 6`. Generate all legal plays and count
  those whose placement count equals the acting rack size.
- Persist only aggregate counts, completion status, elapsed time, runtime
  metadata, and source hashes. Do not persist board states, moves, scores,
  hidden racks, or game outcomes.
- One pass, no retries or replacements. Hard batch cap: 900 seconds. Any
  incomplete run is descriptive only.
- Analysis is the raw eligible-state rate and counts; no significance test or
  promotion gate applies. The independent unit for uncertainty is the game,
  so if an interval is reported later it will be a game-cluster bootstrap
  interval. No outcome inference is planned.

## Fixed seed reservation

Reserve local diagnostic seeds **9371001–9371100** (100 games). These are not
official Macondo match seeds. No additional or replacement seeds may be used.

## Source freeze

- `mitsake/scrabble_native/src/search.rs`:
  `ff0c6e84defa07add8f5ad53232c231a8d6a180f433988943e3119b590d9b1ba`
- `mitsake/scrabble_engine/native_bridge.py`:
  `3d977b07d8d1ec23093e5040aa37797ae43784b7f0be57e176b9c89a94c968b3`
- `mitsake/tests/test_depth2_rollout.py`:
  `5222b19bdb2668103e1554a275297a9e594b7fde3f23d6a5cd0edfad6e755bed`
- `mitsake/scripts/m937_bagless_outplay_prevalence.py`:
  `9f27ce44f1b0a8492963fbd5c504e790b3c56193ddf8ca532eb52c55d341403e`
- Release extension:
  `cf1b3a3eae43e0842eefa1987e35e9f933492aab827f38227944626a5ea3be15`

## Interpretation rule

A high or low prevalence changes prioritization only. This audit cannot support
strength or efficiency claims. Any later match comparison must use a new
preregistration, frozen binaries, matched rules/lexicon/hardware/budgets, fresh
official seeds, and uncertainty/promotion safeguards.
