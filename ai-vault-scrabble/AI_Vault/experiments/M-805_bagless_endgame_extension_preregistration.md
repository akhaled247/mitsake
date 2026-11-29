# M805 preregistration: bounded bagless endgame search beyond six tiles

**Status:** registered before implementation or fresh position collection. **Class:** local mechanism/feasibility diagnostic; no strength claim. **Primary family:** search structure and endgame solving. **Secondary:** runtime and correctness.

## M804 protocol repair

M804 froze eight legal bag-empty positions (four with 7-10 total rack tiles and four with 11-14), but stopped before any search. Its public reconstruction check compared ordered rack lists; the public-view constructor sorts the rack multiset while a simulated rack preserves draw order. M804's diagnostic failure is recorded in `M-804_disposition.md`. Its no-seed-substitution rule stands: local seeds 8040001-8040016 are retired. M805 changes only that faulty diagnostic comparison and uses a fresh seed block.

## Evidence and source transfer

Mitsake's `public_view_exact_eligible` requires an empty bag and at most six combined rack tiles (`mitsake/scrabble_engine/endgame.py`, `EXACT_ENDGAME_TILE_THRESHOLD`). Above that cutoff, the ordinary chooser returns to its depth-two rollout. With an empty bag, public tile conservation determines the opponent rack exactly, so searching that state does not reveal hidden information.

Pinned Macondo v0.13.9 `ai/bot/elite.go` computes `unseen = opponent rack size + bag tiles`; when `unseen <= 7`, it dispatches to its endgame solver and selects a horizon from the unseen and acting rack counts. This supports testing a wider bagless search regime, but does not establish that the measured `SIMMING_BOT` benchmark activates the Elite endgame path. The transfer is phase-specific endgame dispatch, not copied source. Macondo is GPL-3.0; no source or assets are copied. Source: <https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go#L41-L67.

M797-M803 studied PEG search with a nonempty one-tile bag and its chance-world scheduling. M805 tests deterministic zero-bag states, where the entire unseen multiset is the opponent rack. It does not reuse those studies' seeds or M804's frozen states.

## Hypothesis

For a reachable bag-empty position with 7-14 total rack tiles, invoking Mitsake's existing native bounded exact endgame solver with the public-view-reconstructed opponent rack will finish an exact root search often enough to provide a useful late-game decision under a fixed 6,000 ms decision budget. If it cannot finish, it must return a legal fallback and preserve tile conservation. The causal mechanism is deterministic known-rack alpha-beta search replacing sampled depth-two root evaluation when no tiles remain to draw.

This is a feasibility hypothesis, not a claim that exact-search completions improve match strength. It is falsified for the proposed 6-second regime if fewer than 4/8 frozen eligible positions complete, a returned move is illegal, tile conservation fails, public rack multiset reconstruction fails, or any bounded call exceeds 7,200 ms wall time.

## Frozen protocol

1. Capture the first reachable nonterminal bag-empty states in two preregistered strata: 7-10 and 11-14 combined rack tiles. Use four positions per stratum from local games seeded 8040101-8040116. Start capture once the bag reaches 20 tiles and prefer the highest-scoring legal single-tile play when available to sustain the transition; otherwise use the existing Greedy policy. Record every attempt. Stop after 16 games or 600 seconds. Freeze all positions before any search. Require four eligible states per band; fewer is a capture-feasibility failure with no seed substitution.
2. Compare (a) current Mitsake default `SearchAgent` selection and (b) `native_solve_exact_bounded` on the public-view-reconstructed empty-bag game, with `max_rack_tiles=14`, `time_budget_ms=6000`, and `preserve_completed_root_action=False`. Alternate arm order by state. Each arm receives the same initial state and a separate clone. Do not use Macondo or official match seeds.
3. Record tile-multiset conservation, legal apply, solver completion, value, nodes, wall and process CPU, fallback, action, and current-default decision diagnostics. The bounded exact result is exact only if the solver reports completion; an incomplete fallback is solely diagnostic.
4. On a deterministic tractable zero-bag fixture with at most six combined rack tiles, compare the existing-threshold and extended-threshold calls against the unbounded exact solver for value and selected legal action. Force a zero-budget bounded call on a frozen 7-14-tile position and require `complete=false`, a deterministic legal fallback, and unchanged tile invariants.

## Metrics and gates

- **Correctness:** exact value/action parity on the tractable fixture; zero-budget legal fallback; all frozen states pass public rack multiset reconstruction, tile conservation, legal apply, and invariants.
- **Feasibility:** exact completion on at least 4/8 eligible states; every bounded treatment call returns within 7,200 ms wall; no source/runtime mismatch.
- Report per-state rack totals/sizes, legal-root count, exact completion, nodes, process CPU and wall. Action disagreement with the current default is descriptive because larger incomplete searches have no independent value oracle.
- Passing authorizes a separate opt-in agent integration and fresh competitive development design only. It does not authorize promotion, default changes, a Macondo strength claim, or confirmation. Failure closes this exact 6-second package without tuning on the cohort.

## Resource, provenance, and reproduction

Local capture cap: 16 games / 600 seconds. Search cap: 16 bounded calls / 6 seconds each plus 8 default calls. No background processes, official seeds, external engine calls, outcome-based replacement, or M804 positions. Keep the champion, defaults, and formal promotion court unchanged. Freeze hashes for runner, preregistration, solver/bridge sources, game/move code, lexicon, and Python/native runtime before position generation. Preserve artifacts under the `M-805_*` prefix.

Reproduction commands will be recorded in the disposition. Macondo source is GPL-3.0 and is used only as an attributed algorithmic reference. No source, data, or strategy assets are imported.
