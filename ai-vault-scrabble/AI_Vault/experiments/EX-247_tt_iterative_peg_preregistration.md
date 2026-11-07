# EX-247 preregistration: budgeted TT-backed iterative PEG

## Hypothesis and primary intervention

EX-246's stage-zero work exhausted nearly all of the 6,000 ms decision budget, so its PEG refinement reached four finalists but completed no worlds. This package reserves time for a coarse candidate screen, then uses chess-derived transposition-table-backed iterative deepening to complete known-rack continuation work efficiently. The single treatment flag is `search_depth2_peg1_iterative_tt=true`; it is default-off. The integrated components are stage budgeting, balanced two-world candidate screening, and TT-backed iterative deepening; no component will be retuned after viewing results.

## Frozen exploration court

- Rust depth 2, **6,000 ms per decision hard cap**, exact threshold 6.
- 12 root candidates from `equity_score_union`; 64 requested trials for the matched EX-182 stage-zero control; uniform hidden-rack model; preserve spread objective, legacy transition/utility, max-score reply, and score-sacrifice guard.
- On eligible one-bag states (`bag_count==1`, unseen physical copies = opponent rack size + 1), treatment reserves **1,500 ms** for stage zero and **4,500 ms** for stage one.
- Stage zero evaluates every root candidate on the same two deterministic physical-copy worlds, in balanced round-robin order, using existing depth-2 candidate-trial semantics. A two-world estimate is only for candidate nomination.
- Stage one refines the four highest stage-zero means across every physical final-draw world (all eight worlds for standard rack sizes). Search known-rack states at iterative depths 1, 2, then 3, retaining only completed iterations. A bounded table stores board/racks/turn/scores/consecutive-zero state, searched depth, exact/lower/upper bound, value, and best action. Try the previous iteration's best action first. The table is local to one fully known world.
- A finalist enters refined comparison only after depth three completes on every physical world. If any finalist is incomplete, discard all partial stage-one values and choose atomically from the completed stage-zero values. If stage zero fails to complete the balanced two-world screen, use the ordinary EX-182 chooser; never compare candidates with unequal stage-zero world sets.
- Matched control: same 6,000 ms per-decision cap, depth 2, 12 candidates, 64 trials, `equity_score_union`, no PEG or TT extension.
- Official promotion remains frozen EX-182: 1,200 ms, 12 candidates, 8 trials. EX-247 cannot clear rung 13.

## Registered fresh panels

Seeds were registered in `docs/plan/benchmark-seeds.md` before this preregistration and before implementation:

- Treatment screen: `20264666`–`20264670`, 5 games.
- Matched-control screen: `20264671`–`20264675`, 5 games.
- Treatment exploration confirm: `20264676`–`20264685`, 10 games if screen/fidelity gates pass.
- Matched-control exploration confirm: `20264686`–`20264695`, 10 games; combined 20-game confirm capped at 4 hours.
- Hasty guardrail: `20264696`–`20264700`, 5 games after substantive implementation and only if screen merit warrants it.

Use `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`. Each five-game screen is capped at 2 hours. A timeout/abort consumes its block, even without JSON. Same-seed timelines are required for completed panel games when the helper stays below the 4 GB hazard.

## Correctness and performance gates

1. Full pytest green before and after code changes; release Rust build and focused Rust/Python tests pass.
2. Test TT key completeness for board, both racks, side to move, scores, consecutive-zero count, and game mode. Test exact/lower/upper bound probes and reject insufficient-depth entries as exact results.
3. For small known-rack positions, TT-backed iterative depths 1–3 must match a no-TT alpha-beta oracle at each completed depth and match exact solving when depth reaches terminal.
4. Prove stage-zero uses identical physical worlds for every candidate and never nominates from unequal completed world sets.
5. Prove all-or-nothing stage-one finalization, fallback after incomplete depth/world, and the 6,000 ms total deadline. Emit stage-zero worlds, stage-zero ranks, TT probes/hits/cutoffs, completed iterative depths, finalist/world completions, nodes, PEG elapsed time, cap fallback, and eligible one-bag decision counts.
6. A panel with no eligible state, no activated treatment, missing telemetry, or zero completed stage-one worlds fails fidelity and cannot trigger confirmation.

## Stop and decision rules

- Stop after a crushed treatment screen (mean spread ≤ −40 or score rate ≤ .15) or any correctness/fidelity failure.
- Otherwise run the registered matched-control screen, and continue to the two 10-game exploration confirms only if the treatment activates, completes PEG worlds, is not crushed, and diagnostics support a plausible gain. Total confirm wall time must remain ≤4 hours.
- Report treatment/control means and 95% CIs, score rates, cap-hit fractions, per-decision times, eligible one-bag decisions, stage-zero/finalist coverage, TT diagnostics, and replay divergence.
- Exploration comparison signal is treatment-minus-control mean spread ≥ +8 and 95% CI lower bound > 0. This does not clear rung 13; a separate fresh EX-182 promotion confirm is mandatory.

## Provenance and worktree baseline

Mechanism sources: Marsland, “Relative Efficiency of Alpha-Beta Implementations,” IJCAI-83; official Stockfish search documentation/source. Stockfish is GPL-3.0; use mechanism and attribution only, with no copied source or data. The implementation will use an original Mitsake TT built on Mitsake's own state representation. Worktree at preregistration is dirty at HEAD `24f491e`; panel JSON will record that HEAD and results will state the implementation is uncommitted.
