# M-366: full-legal shared-root endgame search — preregistration

## Objective and hypothesis

M-364/365 found that top-eight shared-root alpha-beta matched last-completed PEG1 on all 12 M-360 states, and deeper iterations through total root depth six did not change any choice. Exact-best natural top-eight coverage was 11/12 on M-360 and 9/10 on the independent M-363 position cohort. The outstanding errors may come from excluding a strong legal move before continuation search.

**H1:** Searching every legal root play in immediate-score order, under the same total compute ceiling as the top-eight root shortlist, reduces exact minimax regret on fresh empty-bag 7/8-tile positions.

## Fresh privacy-bounded collection

- Reserve 40 observation games on fresh seeds `20266359-20266398`, unchanged M-357 baseline and opponent, balanced seats, serial execution, four-hour cap, no substitutions/retries.
- Record public actions and only Mitsake's acting rack. Do not record opponent racks, hidden particles, or bag order.
- Run the M-310 privacy/integrity validator before extracting positions.
- Eligible set: every valid search turn with empty bag and 7 or 8 combined rack tiles. Require at least eight positions; if fewer occur, report incomplete and do not widen the rule.
- The seed block is diagnostic observation only; it is not a strength panel. Next fresh strength seed after this block is `20266399`.
- Process note (amended before collection and implementation): the initial M-366 draft preceded the ledger reservation. The exact block is now recorded and the preregistration amended before any M-366 data or treatment results existed.

## Arms and compute budget

- **Control:** top eight legal plays by immediate score plus the observed play if absent, searched by the M-364 shared-root alpha-beta procedure.
- **Treatment:** every legal root play, ordered by immediate score and the same frozen tie key, searched by the identical shared-root procedure.
- Both arms use one root alpha-beta window, one shared TT, iterative root depths through four (the candidate action plus the same three continuation plies), and preserve only the last fully completed iteration. If no iteration completes, return the highest immediate-score legal move.
- Equal total budget for both arms: `(top-eight control candidate count) × 250 ms`, including the observed move when outside top eight. Treatment receives this same budget even though its candidate list is wider. Budget is capped at 2,250 ms for this diagnostic. Record actual elapsed time and nodes.
- Candidate lists must not inject exact-best actions. Candidate legality and observed move identity/score are verified independently.

## Exact outcomes and gates

Solve each eligible root and the selected-action forced child exactly with a 60-second per-solve cap. For forced actions, apply the candidate, solve from the opponent-to-move perspective, then negate back to the original mover. Root value must be at least every selected forced-action value. Timeouts remain unevaluable without substitution.

Primary outcome: paired treatment-minus-control exact regret. Also report exact-best top-eight and full-list coverage, selected action rank by immediate score, root depth completion, nodes, wall time, and regret by seven versus eight combined rack tiles. Game-cluster bootstrap: 10,000 resamples, deterministic seed `3660001`.

Mechanism continuation gate: at least eight paired exact-evaluable positions; treatment completes a root iteration on at least 90% of positions; average regret reduction is at least two points and the game-cluster bootstrap 95% interval upper endpoint is below zero; and p95 wall time stays within 110% of the matched budget. Otherwise classify the failure as no candidate-coverage signal, compute incompletion, or exact/privacy-integrity failure. Do not alter the candidate rule, budget, depth, or thresholds after examining outcomes.

## Correctness and limits

Before the collection: the shared-root Rust fixture must pass fixed-depth parity against independent full-window candidate searches and verify the zero-time fallback. Release native build and Python binding smoke checks are required. M-366 analysis wall cap: two hours. No production routing/default changes, exact-threshold changes, strength claim, or promotion decision are allowed. A positive diagnostic requires a separate opt-in full-game strength preregistration on fresh seeds.

## Provenance

This tests a fresh full-legal candidate-coverage mechanism, not B* over hidden-rack worlds (EX-251), PUCT/sequential-halving allocation (EX-228/229), or simply deeper PEG (M-365). It uses Mitsake's independent root-alpha-beta code and no external source implementation. M-364's external search notes remain the source record for the minimax and search-allocation background.
