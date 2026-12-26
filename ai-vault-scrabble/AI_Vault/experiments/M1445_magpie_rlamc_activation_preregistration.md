# M1445: MAGPIE RLAMC late-game activation screen

**Scope:** seedless, public-state profile feasibility only. No games, official match seeds, hidden racks, or strength claim.

## Question

M1089 tested the pinned MAGPIE v0.2.0 7-ply, 1.2-second simulation profile and a 3-second empty-bag exact cap. The official v0.2.0 release adds `rsimulate`/RLAMC, documented as a more expensive late-game search. Does the default RLAMC profile activate on representative bag-4-to-7 public states within a practical per-choice wall budget and change legal root decisions?

## Design

- Source cohort: M1089 public `decision_start` records where the actor was MAGPIE and bag count was 4–7. Never inspect or use game outcomes. Select at most one root per source seed; choose 12 seeds by ascending SHA-256 of the decimal seed string, then the earliest eligible turn in each. If fewer than 12 distinct seeds exist, stop with a feasibility closeout; do not substitute roots.
- Within each root, compare ordinary `simulate` with `rsimulate` at identical seven plies, 1.2-second engine `tlim`, four workers, inference disabled, and identical explicit RNG seed. `rsimulate` uses the release's default RLAMC parameters. Keep the same public CGP and current rack for both calls. The runner parses the selected action for legal replay but persists no rack, board, move string, hidden tile, or outcome.
- Primary feasibility fields: legal parse, command completion, selected-action change, reported iteration count/status, actual host wall per call, and pinned engine/data hashes. Record any observed wall above 2,000 ms as a budget failure.

## Decision

Activation passes only if all 12 pairs complete with legal choices, no call exceeds 2,000 ms wall, and RLAMC changes at least one root choice. This only justifies a fresh terminal-value decision screen; it does not show RLAMC is stronger, promote a profile, or permit a default change. Otherwise close this exact profile without retuning its settings on these roots.

## Integrity and provenance

Uses only completed M1089 public-state records and the local NWL23 lexicon. M1089 outcome fields are not read by the runner. Pin MAGPIE v0.2.0, data version 20260925, M1083 adapter, runner, and lexicon by SHA-256 in the output. The official data and NWL23 assets stay local. M1443 remains a separate live worker and its outcomes are not accessed.
