# M619 preregistration: reachable low-branching endgame witnesses

**Status:** Preregistered before generating M619 states. **Date:** 2026-11-14.
**Primary family:** Other — adversarial position discovery / counterexample generation.
**Question:** Does the exact-search eligibility boundary at six combined rack tiles leave reachable, low-branching bag-empty positions where the frozen champion-config decision has substantial exact minimax regret?

## Hypothesis and causal mechanism

When the bag is empty, the unseen tile multiset reveals the opponent rack. The registered champion configuration invokes exact solving only at combined rack size <=6. At 7–10 tiles it falls back to its ordinary move policy. A finite, low-branching state above that boundary may be exactly solvable and may expose a move-quality error hidden by average match results.

This tests a diagnostic weakness in one frozen checkout. It does not claim that increasing the production threshold is safe or stronger in normal play.

## Competing research routes

1. **Selected — descriptor-stratified reachable states:** one MAP-Elites-like archive cell for each combined rack size bin (7–8, 9–10) × root legal-play bin (1–4, 5–12); retain up to four states/cell, then compare development and held-out cells.
2. **Alternative — direct disagreement search:** enumerate states and rank by champion-versus-oracle disagreement. Rejected for this run because oracle cost and outcome-driven state selection would confound descriptor coverage.
3. **Alternative — threshold expansion:** run champion-config exact search with threshold 8–10 on reachable states. Rejected for this run because it tests search capacity, not whether the existing move policy makes errors, and it risks conflating speed with value.

## Frozen baseline and independent reference

- Rules/lexicon: NWL23, production game transitions and legal move generator.
- Baseline: `SearchAgent` with registered champion parameters (depth 1, legacy utility, max-score reply, score-sacrifice guard, exact endgame enabled, threshold 6, candidates 6/trials 4), using the checked-out backend selected by the environment. This is labelled **champion-config checkout** because local source has unpromoted changes; it is not a claim that the historical registry binary was restored.
- Reference: a separate, unpruned recursive minimax implementation over full legal moves plus pass, using `Game.apply` to settle every transition and terminal score. It does not call production `solve_exact` or Rust exact search. It records per-root-action values and a node count; a state exceeding 150,000 recursive calls is `ORACLE_CAPPED`, not a value.
- Per-source hashes, runtime/backend, lexicon path/hash, Python version, and seed range are written to the implementation freeze before collection.

## State generation and split

- Generate two-player `GreedyAgent` self-play states with NWL23 and fresh local diagnostic seeds `61910001–61910048`; these are not EX-182 match seeds and are not drawn from M614 cohorts.
- Seeds `61910001–61910024` are development; `61910025–61910048` are held-out. At most the first eligible state per game is retained. No M614 positions or previously opened cohorts are used.
- Eligible state: legal reachable game state; bag empty; combined rack size 7–10; root legal plays 1–12. Pass is excluded from the descriptor count and included in oracle action evaluation.
- Descriptor cells: rack size 7–8 or 9–10 × play count 1–4 or 5–12. Retain at most four states per cell in seed order. Record board occupancy, score lead, rack sizes, legal count, and exact tile count as auxiliary descriptors; do not select on baseline move or oracle result.
- Candidate cap: 16 development states and 16 held-out states. Generation wall cap 600 seconds. Freeze and hash all states before any oracle outcome is inspected. If development gate passes, open held-out only for the same fixed descriptor cells and analysis.

## Procedure and compute limits

1. Collect states and verify the tile invariant, bag-empty public-view reconstruction, root legal-move identity, exact board/score/turn equality, and unique state identities. Failures are retained and reported, never silently removed after outcomes.
2. Freeze the complete cohort. Evaluate the baseline action once on each development state. Verify the returned move is one of the legal root actions (including pass where applicable).
3. Evaluate independent unpruned minimax, per root action, with a 150,000-call cap per state and a 600-second aggregate wall cap. No threshold tuning or repeated search after seeing results.
4. Open held-out oracle values only if development has at least four completed states and at least one legal baseline action with regret >=20 points. Apply identical caps and descriptors. If the gate fails, held-out outcomes remain sealed.

## Metrics and decision rules

- Primary metric: exact regret in root-player terminal spread points = best legal root-action value − value of frozen baseline action.
- Discovery gate: at least four completed development states and at least one regret >=20 points. This authorizes only held-out diagnostic evaluation.
- Held-out replication: at least four completed held-out states in descriptor cells represented in development; report all values and whether any regret >=20 points recurs. No statistical strength claim from this small diagnostic cohort.
- Quality-diversity report: per-cell state counts, oracle completion, regret distribution, node counts, and runtime; preserve non-witness cells as stepping stones.
- No changes to official thresholds, benchmark definitions, defaults, champion registry, or promotion status. No match-strength inference.

## Falsification and failure classification

- No eligible states: generation/stratum feasibility failure; no claim about policy quality.
- Oracle caps on most states: reference-compute feasibility failure; no inference that moves are good.
- Legality, tile invariant, public reconstruction, or move identity failure: experiment invalid pending diagnosis; no regret claim.
- Development witness without same-cell held-out recurrence: witness may be narrow or selection-sensitive; no general weakness claim.
- Exact values validate but regrets remain below 20: this specific boundary hypothesis lacks a material witness in sampled strata; retain descriptive values and route a different family per the diversity policy.

## Reproduction and artifact requirements

The implementation freeze records exact scripts/source hashes and runtime before running. Collection, validation, baseline decisions, and oracle outputs are separate JSON artifacts. The raw held-out state file is hash-frozen before development oracle analysis. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m619_adversarial_position_discovery.py`; the runner enforces the seed and runtime caps above. No Git commit, push, or production-default change.

## Pre-collection repair amendment

The first launch stopped before writing a freeze or generating a state: the runner imported `rust_engine_enabled` from the wrong module. The import was corrected to `scrabble_engine.agents`; no seeds, states, or outcomes were consumed. All criteria and caps remain unchanged, and the corrected script hash will be frozen before collection.
