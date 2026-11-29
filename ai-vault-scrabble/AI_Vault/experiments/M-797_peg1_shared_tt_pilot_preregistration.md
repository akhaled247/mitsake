# M797 preregistration: cross-world transposition reuse in one-bag search

**Status:** registered before collecting positions or running either search arm. Seedless/local diagnostic only; no official competitive seeds are reserved.

## Question and hypothesis

In a one-tile-in-bag position, Mitsake evaluates the four leading root plays across every possible physical final-draw world. Different draw worlds can later converge to identical fully known board/rack/score states. Reusing exact depth-qualified transposition entries across those worlds should reduce repeated endgame work while preserving the completed minimax values and selected root action.

**H-M797 (primary family: Search structure and endgame solving):** With the PEG iterative-TT search held fixed, enabling its world-shared transposition table will produce cross-world exact-state hits and materially reduce search nodes and decision time on reachable NWL23 one-bag positions, without changing selected actions when both arms complete the same finalist/world set.

This tests a mechanism already implemented behind opt-in flags; it does not claim competitive strength. It follows the EX-246 failure, where staged one-bag refinement completed zero worlds in its sole activation and fell back. The mechanism is distinct from EX-246's fixed-depth PEG continuation: it tests reuse of exact repeated states across draw worlds. Existing tiny-trie tests establish only wiring/parity on toy states, not the size or practical value of reuse on reachable NWL23 positions.

## Arms and controls

- **Control:** Rust depth-2, 12 candidates, 64 trials, `equity_score_union`, 6,000 ms cap, PEG iterative-TT on, cross-world TT sharing off.
- **Treatment:** identical; PEG cross-world TT sharing on.
- Hold the captured public position, SearchAgent seed, environment, native binary, lexicon, worker configuration, and all other parameters fixed. Run both arms once per position; alternate arm order by position index.
- Capture the first reachable state with exactly one tile in the bag in each of eight NWL23 GreedyAgent-vs-GreedyAgent games using local diagnostic seeds 7970001-7970008. Store the state before any search arm runs. No selection by score, board geometry, move quality, or search outcome; no replacement seeds.

## Outcomes and gates

Primary mechanism fields per arm/position: decision wall, cap/fallback, PEG finalist count, completed PEG worlds, PEG nodes, cross-world TT probes/hits, iterative-TT completed depth, and canonical selected action. The frozen runner records source hashes and all eight captured states before searching.

Mechanism feasibility passes only if:

1. At least six of eight fixed-seed games yield a reachable one-bag state; otherwise report stratum infeasibility, not a null algorithm result.
2. Treatment completes all finalist/world work on at least six eligible positions and has cross-world TT hits on at least four.
3. For positions where both arms complete the same finalist/world set, selected actions match and treatment/control node ratio is at most 0.75 at the median; decision-wall ratio is reported, with median at most 0.85 as the practical efficiency gate.
4. No invalid configuration, illegal move, malformed state, or cap/fallback accounting defect occurs.

If a control arm is incomplete, its partial work may establish a feasibility difference but is not an equal-value parity pair. Do not compare its selected move as if the full candidate set had completed. No inferential strength statistics are computed.

## Falsification and interpretation

- No cross-world hits on the reachable cohort falsifies the proposed practical state-reuse mechanism for this search horizon.
- Hits without the registered node reduction show that reuse is too sparse or too shallow to justify the mechanism.
- A completed-action mismatch on paired fully completed positions is a correctness failure; stop, preserve data, and do not advance.
- Too few eligible positions, or both arms repeatedly exhausting the cap before reaching cross-world reuse, is a feasibility failure and leaves the general search hypothesis unresolved.
- Even a full mechanism pass authorizes only a fresh, separately preregistered competitive development screen after a suitable collection host is available. It is not a playing-strength result and cannot change defaults or champion.

## Resource and provenance limits

Maximum eight games for position capture; maximum 600 seconds for capture. At most sixteen search calls, each bounded by the existing 6,000 ms decision cap. Stop on the first state/configuration/integrity defect; no seed replacement or repeat. The competitive seed ledger and retired M795/M796 seeds are untouched. Seeds 7970001-7970008 are local position-generation seeds only and must not be reused as official match seeds.

This diagnostic uses existing Mitsake source and the bundled NWL23 lexicon. No external source code, strategy data, or lexicon is copied. Candidate lineage: M795/M796 late-depth route; EX-246 staged PEG failure; existing `Peg1TranspositionTable` in `mitsake/scrabble_native/src/endgame.rs`; toy-state tests in `mitsake/tests/test_m220_depth2_inner_equity.py`.

## Reproduction

After the runner writes its freeze and output once, inspect `M-797_peg1_shared_tt_pilot.json`. Run from `mitsake/` with:

```powershell
.\.venv\Scripts\python.exe .\scripts\m797_peg1_shared_tt_pilot.py
```

The runner must refuse to overwrite any existing M797 output and must not invoke Macondo or write to the official seed ledger.
