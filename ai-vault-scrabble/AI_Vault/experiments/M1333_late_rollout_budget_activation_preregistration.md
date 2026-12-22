# M1333 — late-game rollout budget activation

## Question

Does increasing depth-one search from 6×4 to 6×16 change enough selected moves on fresh public late-game states (bag 0–19) to justify paying for an independent terminal-value screen? This is a development activation test, not a value or strength test.

## Frozen method

- Collect the first eligible bag 0–19, board-size ≥10 public state for the search seat from each fresh max-score self-play game with seeds 13330001–13330032. No prior M1331/M1332 state or hidden outcome is used.
- At each state run the frozen production 6-candidate depth-one configuration with 4 trials/candidate and a treatment with 16 trials/candidate. Both retain the same 2,000 ms per-decision cap, native implementation, candidate pool, score guard and exact-endgame dispatch. Each arm has a deterministic seed derived from the source game seed and its trial count.
- Require all 32 scheduled roots and at least 30 paired complete decisions. The activation gate is at least 8 different selected actions among complete pairs. This threshold and the stopping rule are fixed before invocation.
- Persist only hashed root IDs, completion, counts, elapsed native time and action-change bits. Do not persist racks, boards, move identities, outcomes or sampled hidden worlds.

## Decision

If activation fails, close without terminal worlds. If it passes, the next step requires a separate preregistered fresh-world value screen before any fair-clock match. No conclusion about move quality follows from activation alone. No champion/default change is authorized by this screen.
