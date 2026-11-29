# M806 preregistration: anytime bagless horizon endgame search

**Status:** hypothesis registered before implementation and fresh position collection. **Class:** correctness/feasibility diagnostic; no strength claim. **Primary family:** search structure and endgame solving. **Secondary:** candidate generation and runtime.

## Evidence and source transfer

M805 passed public-rack and legality checks but the existing full bounded exact solver completed only 1/8 bag-empty positions with 7-14 total rack tiles under six seconds. It returned no complete root result for seven positions despite consuming nearly the full cap. This closes all-or-nothing proof search at the registered budget.

Pinned Macondo v0.13.9 `ai/bot/elite.go` chooses a phase-specific endgame horizon from unseen tiles and the acting rack; its source comment explicitly says greedy leaf playout makes deeper iterations cheaper. Mitsake already has native alpha-beta with greedy terminal completion and iterative common-root screening in `endgame.rs`, but its tested M797-M803 uses those routines inside a nonempty one-tile-bag chance-world evaluator. M806 tests a deterministic bag-empty root search with no chance worlds: screen all frozen root candidates at a common depth, then deepen only the best four, keeping the last fully completed root choice. Macondo is GPL-3.0; only the algorithmic pattern is transferred, with attribution; no source or assets are copied.

The source reference is <https://github.com/domino14/macondo/blob/v0.13.9/ai/bot/elite.go#L41-L67>. This is an Elite mechanism reference, not evidence that the pinned `SIMMING_BOT` match target uses that endgame branch.

## Hypothesis and falsification

On reachable bag-empty states with 7-14 total rack tiles, common-depth screening of a frozen root candidate set followed by deeper alpha-beta with greedy terminal completion will return a completed depth-one-or-better root decision on at least 6/8 states within the same 6,000 ms search cap. The mechanism avoids requiring a full terminal proof and avoids comparing candidates at mixed search depths.

Falsify the practical hypothesis if fewer than 6/8 positions complete a common depth-one vector, if any selected action is illegal, if interruption returns an action from an incomplete mixed-depth round instead of the last complete round (or the frozen static fallback before any complete round), if the same-horizon reference parity fixture fails, or if any full call exceeds 7,200 ms wall time.

## Frozen protocol

1. Before implementation, freeze the code and protocol. Capture the first reachable nonterminal bag-empty positions from local games seeded `8050101`-`8050116`, four in each band 7-10 and 11-14 total rack tiles. Begin sustained single-tile play at bag counts 2-20; otherwise use Greedy. Stop at 16 games or 600 seconds. Require four eligible states per band and freeze every position before search. No substitution and no M804/M805 state reuse.
2. Treatment: reconstruct the known opponent rack from public tile conservation; rank legal root plays with Mitsake's existing NWL23 equity-score-union candidate ranking at width 12; pass the resulting frozen set to the existing native broad-screen endgame evaluator with a 6,000 ms budget, deep width 4, and maximum depth 6. The evaluator must complete every candidate at a common horizon before publishing that depth's selected root move; deeper partial rounds are discarded.
3. Control: current default `SearchAgent` on the identical public state, with a 6,000 ms cap. Alternate arm order by position. Controls are descriptive move comparisons only; no claim of equal CPU or strength.
4. Record candidate keys/support, completed common depth, selected move, nodes, wall, process CPU, fallback/timeout, legality and tile invariants. At 7-14 tiles, no oracle is claimed for a greedy-leaf value. On a small deterministic fixture, test depth-one root values and selection against an independent invocation of the same fixed-depth continuation evaluator; force an interruption after a completed horizon and require last-complete-horizon action preservation.

## Metrics and gates

- **Correctness:** all frozen candidates validate as legal; public-view opponent rack matches the game rack as a multiset; selected action applies legally; board/rack/tile invariants hold; interruption returns only a complete common-horizon action or static fallback; deterministic same-horizon reference agrees.
- **Feasibility:** at least 6/8 positions complete a depth-one vector under the 6,000 ms budget; all calls return within 7,200 ms; at least 4/8 reach depth two or higher. The depth-two threshold is descriptive and is not required to pass.
- Passing authorizes a separate opt-in agent integration and fresh competitive development screen only. It does not demonstrate strength, equal compute, or superiority to Macondo, and does not change defaults or champion. A failed feasibility gate closes this frozen candidate package without tuning on its states.

## Resource, provenance, and licensing

Maximum capture: 16 local games / 600 seconds. Maximum search: 16 arm calls, each capped at 6 seconds, plus one bounded interruption fixture. No Macondo calls, official seeds, background processes, outcome replacement, or M804/M805 position reuse. Freeze source/runtime hashes before capture and preserve all artifacts under `M-806_*`. Macondo GPL-3.0 source is an attributed behavioral reference only; no code, data, constants, or strategy assets are copied.

Reproduction commands will be recorded in the disposition.
