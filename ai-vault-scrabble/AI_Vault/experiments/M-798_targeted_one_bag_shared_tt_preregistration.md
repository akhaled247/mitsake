# M798 preregistration: targeted legal one-bag states for shared PEG TT

**Status:** registered before collecting any M798 positions. Local mechanism diagnostic only; no Macondo or official match seeds.

## Why M798 follows M797

M797 froze eight ordinary Greedy-vs-Greedy games but obtained 0/8 decision states with exactly one tile in the bag, so neither search arm ran. That is a state-generation failure, not evidence about transposition reuse. M798 changes the generator for a causal reason: when a legal game reaches bag count two, deliberately select a legal one-tile play if one exists. Drawing that one replacement leaves exactly one tile in the bag for the next reachable decision state. All other turns use GreedyAgent. This increases coverage of the rare state without editing or extending M797's frozen seed frame.

## Hypothesis and arms

**H-M798 (primary family: Search structure and endgame solving):** In reachable one-bag NWL23 states, sharing exact depth-qualified transposition entries across final-draw worlds reduces repeated PEG search work while preserving completed minimax values and root choice.

- Capture the first eligible one-bag decision state from each of eight fixed local seeds 7980001-7980008. At bag count two, select the highest-scoring legal play that uses exactly one tile; if none is legal, continue the Greedy policy. Stop each game after capturing the state. Never select states based on score, board geometry, move quality, or search output.
- **Control:** Rust depth-2, 12 candidates, 64 trials, `equity_score_union`, 6,000 ms cap, PEG iterative-TT on, cross-world sharing off.
- **Treatment:** identical; cross-world sharing on.
- Use the same position, arm seed, native extension, lexicon, and all non-treatment settings. Alternate arm order by local-seed index.

## Preregistered measurements and decision

Freeze source inputs before collection and write all captured states before any search call. Per arm and position, record legal action identity, decision wall/process CPU, cap/fallback, finalist count, completed physical draw worlds, PEG nodes, TT probes/hits, cross-world probes/hits, and maximum completed depth.

Feasibility/mechanism pass requires:

1. At least six of eight seeds yield a legal one-bag position; otherwise report generator feasibility failure and run no search arms.
2. Treatment completes all four finalists across every physical final-draw world on at least six positions and records cross-world hits on at least four.
3. For paired positions where both arms finish the identical finalist/world set, actions match and median treatment/control PEG node ratio is at most 0.75. Median decision-wall ratio must be at most 0.85 for practical cost advancement.
4. No state invariant, legality, seed, or accounting defect occurs.

Partial control work may describe feasibility only; it cannot supply an equal-value comparison. No strength estimate or inferential p-value is produced. A pass authorizes a separately preregistered competitive development screen only after a suitable host is available.

## Falsification and limits

- Fewer than six positions is a generation feasibility failure, not an algorithm falsification.
- No cross-world hits, or hits without the node gate, rejects the practical reuse mechanism on this reachable cohort.
- An action mismatch on paired fully completed positions is a correctness failure; stop and do not advance.
- A pass is diagnostic, not proof of a stronger Scrabble engine. Any later strength comparison must use fresh official seeds, seat swaps, registered integrity checks, and the project's existing promotion rules.

## Resource, provenance, and reproduction

Maximum eight local games and 600 seconds for generation; at most sixteen search decisions, each at the existing 6,000 ms cap. No replacement seeds, retries, Macondo invocations, or writes to the official seed ledger. Seeds 7980001-7980008 are local state-generation seeds only and must never become official match seeds.

This uses current Mitsake implementation and bundled NWL23 data; no external code or data are copied. M797's empty position cohort is the motivating failure. The M797 arm implementation is reused unchanged; M798's source freeze hashes that helper and the complete engine/native inputs.

Run from `mitsake/` only after source freeze and exact preflight:

```powershell
.\.venv\Scripts\python.exe .\scripts\m798_targeted_one_bag_shared_tt.py --preflight
.\.venv\Scripts\python.exe .\scripts\m798_targeted_one_bag_shared_tt.py
```

The runner refuses to overwrite any M798 artifact and writes search results only after the captured position file is frozen.
