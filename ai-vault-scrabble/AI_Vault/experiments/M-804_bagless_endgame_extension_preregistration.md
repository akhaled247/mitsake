# M804 preregistration: bounded bagless endgame search beyond six tiles

**Status:** registered before implementation or position collection. **Class:** local mechanism/feasibility diagnostic; no strength claim. **Primary family:** search structure and endgame solving. **Secondary:** runtime and correctness.

## Evidence and source transfer

Mitsake's `public_view_exact_eligible` requires an empty bag and at most six combined rack tiles (`mitsake/scrabble_engine/endgame.py`, `EXACT_ENDGAME_TILE_THRESHOLD`). Above that cutoff, the ordinary chooser returns to its depth-two rollout. With an empty bag, public tile conservation determines the opponent's rack exactly, so searching that state does not reveal hidden information.

Pinned Macondo v0.13.9 `ai/bot/elite.go` computes `unseen = opponent rack size + bag tiles`; when `unseen <= 7`, it dispatches to its endgame solver and selects a horizon from the unseen and acting rack counts. This supports testing a wider bagless search regime, but does not establish that the measured `SIMMING_BOT` benchmark activates the Elite endgame path. The transfer is the phase-specific search dispatch and bounded endgame search, not copied source. Macondo is GPL-3.0; no source or assets are copied. Source: <https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go#L41-L67.

Recent M797-M803 PEG studies cover a one-tile bag and its world scheduling. M804 instead investigates the deterministic zero-bag state, where the entire unseen multiset is the opponent rack. It does not reuse their seeds or evaluate their PEG variants.

## Hypothesis

For a reachable bag-empty position with 7-14 total rack tiles, invoking Mitsake's existing native bounded exact endgame solver with the public-view-completed opponent rack will finish an exact root search often enough to provide a useful late-game decision under a fixed 6,000 ms decision budget. If the solver cannot finish, it must return a legal fallback and preserve the tile invariant. The causal mechanism is deterministic known-rack alpha-beta search replacing the usual sampled depth-two root evaluation in a phase where no tiles remain to draw.

This is a feasibility hypothesis, not a claim that exact-search completions improve match strength. It is falsified for the proposed 6-second regime if fewer than 4/8 frozen eligible positions complete, any complete result disagrees with the exact oracle on a tractable fixture, a returned move is illegal, tile conservation fails, or any bounded call exceeds 7,200 ms wall time.

## Frozen protocol

1. Before search, capture the first reachable nonterminal bag-empty states with 7-14 combined rack tiles from fixed local games seeded `8040001` through `8040016`. Start capture once the bag reaches 20 tiles and prefer the highest-scoring legal single-tile play when available to sustain the transition; otherwise use the existing Greedy policy. Record every attempt, including failures. Stop after 16 games or 600 seconds. Freeze the cohort before any search. Require eight eligible states; fewer is a capture-feasibility failure, with no seed substitution.
2. For each state, compare (a) current Mitsake default `SearchAgent` selection and (b) `native_solve_exact_bounded` on the public-view-reconstructed empty-bag game, with `max_rack_tiles=14`, `time_budget_ms=6000`, and `preserve_completed_root_action=False`. Alternate arm order by state. Each arm receives the same initial state and separate cloned game. Do not use Macondo or official match seeds.
3. Record bag/rack/board conservation, legal apply, solver completion, value, nodes, wall and process CPU, exact fallback, action, and current-default decision diagnostics. The bounded exact result is selected only if the solver reports complete; otherwise its returned fallback is reported as diagnostic and is not represented as an exact result.
4. On a deterministic tractable zero-bag fixture with no more than six combined rack tiles, compare the existing threshold and extended threshold calls against the unbounded exact solver for value and selected legal action. Also force a zero-budget bounded call on a 7-14-tile fixture and require `complete=false`, deterministic legal fallback, and unchanged tile invariants.

## Metrics and gates

- **Correctness gate:** exact value/action parity on the tractable fixture; zero-budget legal fallback; all frozen states pass public unseen conservation, legal apply, and tile invariants.
- **Feasibility gate:** exact completion on at least 4/8 eligible states; every bounded call returns within 7,200 ms wall; no loader/source mismatch.
- Report per-state total rack tiles, rack sizes, legal-root count if available, completed exact searches, nodes, process CPU and wall. Action disagreements with the current default are descriptive because there is no independent value oracle for larger unfinished searches.
- A pass authorizes a separate opt-in agent integration and fresh competitive development design only. It does not authorize promotion, a default change, a Macondo strength claim, or confirmation. A failed feasibility gate closes this exact 6-second package without tuning on the cohort.

## Resource, provenance, and reproduction

Local capture cap: 16 games / 600 seconds. Search cap: 16 bounded calls / 6 seconds each plus 8 default calls. No background processes, official seeds, external engine calls, or outcome-based replacement. Keep the champion, defaults, and formal promotion court unchanged. Freeze hashes for runner, preregistration, engine bridge/solver sources, game/move code, lexicon, and Python/native runtime before position generation. Preserve artifacts under the `M-804_*` prefix.

Reproduction commands will be recorded in the completed disposition. Exact source behavior is linked above; Macondo source is GPL-3.0 and is used only as an attributed algorithmic reference. No source, data, or strategy assets are imported.
