# EX-248 preregistration: late-move reductions for bounded PEG

## Hypothesis and intervention

EX-247's treatment had no transposition-table hits and did not complete any finalist across all eight one-bag worlds at depth three. EX-248 tests whether chess-derived late-move reductions can increase useful PEG completion under the exploration clock. After score-ordering legal actions, search the first three actions at full depth. At depth >= 3, search actions from index 4 onward one ply shallower; if the reduced result challenges alpha at maximizing nodes or beta at minimizing nodes, re-search that action at its original depth. The first implementation has fixed thresholds and no tuning after results. The EX-247 TT-backed iterative framework remains frozen scaffolding; its table diagnostics remain visible, and LMR is the only new search mechanism.

The existing 1,500 ms balanced stage-zero screen and remaining 4,500 ms one-bag PEG refinement provide the integrated exploration budget. The four top screen candidates are refined across the eight physical one-bag worlds. Only fully completed depth-three finalist coverage replaces stage-zero choice; partial stage-one values fall back atomically. Matched control uses EX-182 depth-2 search with the same 6,000 ms per-decision cap, 12 candidates, and 64 requested trials, without PEG.

## Court and panels

- `SCRABBLE_ENGINE=rust`, NWL23, `macondo-simming`; 6,000 ms Mitsake decision cap; `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`; `PYTHONUNBUFFERED=1`.
- Treatment screen seeds `20264701`-`20264705`; matched-control screen seeds `20264706`-`20264710`. Run each 5-game screen within two hours. Both screens are required for the same-budget treatment comparison unless a correctness failure or clear harmful treatment result triggers the stop gate.
- If screen and fidelity evidence merit continuation, treatment exploration confirm uses `20264711`-`20264720`, control uses `20264721`-`20264730`; these are independent arms, not same-seed pairs, and the combined 20 games are capped at four hours.
- Guardrail seeds `20264731`-`20264735` are diagnostic vs `macondo-hasty-cgp` after substantive changes when the treatment is not clearly harmful.
- All blocks were registered in `docs/plan/benchmark-seeds.md` before this preregistration and before implementation. Every run consumes its seeds even if it aborts before JSON.

## Correctness and instrumentation gates

1. Preserve all existing tests and floors; focused correctness tests, release Rust build, and full pytest pass before/after implementation. Do not run full pytest concurrently with any Macondo panel.
2. Verify move ordering, late-move index boundary, one-ply reduction, and conditional full-depth re-search on both maximizing and minimizing nodes.
3. Compare reduced and unreduced searches on a curated set of small known-rack states. Include a state where the best move appears late in immediate-score order; record selective divergence and prove the reduction/re-search counters match expected paths.
4. Enforce the six-second deadline and existing all-or-nothing finalization. Emit eligible PEG decisions, reduced searches, re-searches, nodes, PEG time, stage-zero ranks, completed physical worlds, depth-three finalists, cap fallback, and total per-decision timing.
5. Missing treatment activation, missing LMR counters, or no completed PEG world is a fidelity failure and bars any confirm. Record actual per-move time for both sides and distinguish comparison at 6,000 ms from EX-182's 1,200 ms promotion court.

## Decision rules

- Screen means, 95% CIs, score rates, and treatment-minus-control spread must be reported. A crushed treatment (mean <= -40 or score rate <= .15), correctness failure, or fidelity failure stops the package without confirm.
- Otherwise run the registered control screen; continue to the paired 10-game treatment/control exploration confirms only if the screen has technical and diagnostic merit and both runs fit the four-hour cap.
- Exploration comparison signal is treatment-minus-control mean spread >= +8 with 95% CI lower > 0. It is not a rung clear. Formal promotion requires a separate new-seed EX-182-court confirm with mean >= +8 and 95% CI lower > 0.
- Report all losses, timeouts, partial runs, and consumed seeds; do not infer strength from incomplete panels.

## Provenance and worktree

Mechanism provenance: official Stockfish `search.cpp` LMR implementation, GPL-3.0. Only the high-level reduced-search/re-search mechanism is adapted; no source, constants, or tables are copied. Implement independently in Mitsake. Worktree is dirty and contains uncommitted EX-247 work; record `git rev-parse --short HEAD` and dirty status in the results.

## Amendment 1 — screen-block analysis clarification

After completing both registered screens, it was noticed that the treatment and control screen blocks use independent seeds (`20264701`-`20264705` and `20264706`-`20264710`) despite the seed-ledger description saying “same seed positions.” No games shared seeds. The confirm analysis will therefore use an unpaired treatment-minus-control comparison; this correction does not change the mechanism, compute budget, seed assignments, gates, or confirm rules. The seed ledger description is annotated to make the independent blocks explicit.
