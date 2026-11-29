

## M-420 ? Root-generation cap anomaly resolved to exact-endgame path (2026-11-11)

- Registered three M417 train/validation overrun positions; one-shot frozen runner replayed each three times, test split untouched. Final run took 105.2 cumulative call-seconds. All outputs were legal.
- Collected decision times 9,503.6 / 10,850.5 / 14,698.9ms; final replay full medians 9,363.4 / 10,627.9 / 14,120.6ms. Exact-solve medians 9.282 / 10.527 / 14.117s (one solve each); native depth-2 calls 0ms; post-exact Python rootgen 87.3 / 105.1 / 3.6ms. Bag+rack counts 2 / 2 / 5, threshold 6.
- Source `agents.py`: exact eligibility and solve precede depth-2 native branch. Strongly implicates exact solve outside decision deadline. Exact solver counters were not persisted, so capture them directly next.
- Two preliminary runner attempts were invalid and excluded before valid result: non-Rust mode; missing explicit native timer. Final frozen run explicitly selected Rust and used legacy PyO3 timer.
- Artifacts: `experiments/M-420_root_generation_cap_diagnostic_preregistration.md`, implementation freeze, runner, result JSON/report, analysis manifest.
- Next: preregister M421 direct exact-solver timing/deadline containment and a cooperative fallback. No production defaults/champion changes.


## M-421 ? Deadline-aware exact search falsified (2026-11-11)

- Focused Rust bounded-solver tests (3/3) and Python endgame parity tests (7/7) passed before the frozen replay.
- First registered training-state attempt (20267171:10) took 6,569.5ms, exceeding the preregistered 6,250ms end-to-end ceiling. Runner halted; remaining states/repeats not run; test split untouched. No utility or strength result.
- Diagnosis: cooperative alpha-beta checks work at recursive boundaries, but `legal_actions` performs synchronous cross-mask packing and full GADDAG move generation with no cancellation. The observed overrun is clear; its exact stage duration was not captured.
- Artifacts: `experiments/M-421_deadline_aware_exact_endgame_results.md/.json`, analysis manifest, frozen source/protocol files.
- Next: M-422 phase-timed move-generation cancellation prototype; measure root/recursive generation and retain legal fallback correctness before any broader replay.


## M-422 ? Exact-stage containment did not meet full decision budget (2026-11-11)

- Installed the existing native cooperative movegen deadline guard in bounded exact alpha-beta. Rust focused tests (3/3), Python endgame/parity tests (7/7), and release extension build passed.
- First frozen full-decision call: 6,557ms vs 6,250ms; cohort halted, M417 test untouched. Follow-up phase diagnostic (not cohort evidence): exact stage 5.749s; full `choose` 7.797s; 1,388 root plays generated in Python after exact search before return.
- Source shows that post-search move generation only feeds stats and is redundant because the exact solver already returns a legal action/fallback.
- Artifacts: M422 preregistration, implementation freeze, runner, result report/JSON, analysis manifest.
- Next: preregister and test the narrow early-return path before another strength cohort.


## M-423 ? Timing gate passes; exact-oracle anomaly found (2026-11-11)

- Removed redundant Python root generation from the exact-endgame return path. Focused Python exact/parity tests passed (7/7).
- Frozen train/validation replay: 9/9 legal calls; 5.781?5.799s vs 6.25s ceiling; exact stage 5.749s; fallback each time; root generation count zero. Test split untouched.
- All three fallback continuation utilities exceeded the uncapped root solver's reported value, violating expected parent/child minimax consistency. Oracle/regret interpretation is unresolved; do not rely on it. No strength claim.
- Artifacts: `experiments/M-423_exact_endgame_early_return_results.md/.json`, freeze, runner, analysis manifest.
- Next: M-424 adversarially audit state/player identity, legal action enumeration, terminal utility, and root/child value consistency before any oracle-based comparisons.


## M-424 ? Exact minimax consistency counterexample reproduced (2026-11-11)

- Canonical M417 train state 20267171:10: uncapped Rust root value ?38, chosen legal move terminates at ?38; another Python-legal root action has exact child value ?24. Both values verified from one reconstructed state; turn/player, racks, scores, and empty bag recorded.
- An initial run occurred before a valid freeze due wrong cwd; excluded. Frozen rerun after hash verification reproduced the same counterexample.
- Exact solver is disqualified as an oracle for strength/regret pending diagnosis.
- Artifacts: M424 preregistration, freeze, diagnostic, results and analysis manifest.
- Next: M425 compare independent Python exact minimax and isolate root action/child values on the same state.


## M-425 ? Exact inconsistency reproduced in Python and Rust (2026-11-11)

- Frozen one-state diagnostic reproduced root value ?38 and fallback child value ?24 in both exact solvers; both choose the same immediate-out play. Python root: 3,088 nodes / 7.77s; Rust: 172,087 nodes / 10.79s.
- An earlier unfrozen launch is excluded; frozen source and prereg hashes were verified before the recorded run. Test split untouched.
- Both implementations are disqualified as strength/regret oracles pending localization.
- Next: M426 instrument root action enumeration, apply status, and per-action values; do not change solver semantics yet.


## M-426 ? Legal action set and one-ply transition match (2026-11-11)

- Python and Rust enumerate identical 1,388 legal root moves for 20267171:10; the M423 fallback is present in both. Applying it in each engine gives identical racks, scores, turn, and nonterminal state.
- Native root shared-table value for that specific action was not instrumented; fault is narrowed to search/value path or result handling, not action membership/one-ply transition.
- Two initial diagnostic invocations failed due harness input-shape/helper mistakes and were excluded. Corrected script was frozen and hash verified before successful run.
- Exact solvers remain untrusted as strength/regret oracles. Next: M427 capture root per-action value under actual shared search context versus isolated full-window search.


## M-427 ? Root child returns invalid narrow-window value (2026-11-11)

- Fallback found at root action 887; native application succeeds. Incoming alpha ?38, beta +1e9, no TT entry for immediate child. Root-loop child search returns ?57; fresh full-window child returns ?24/928 nodes. Root remains ?38.
- Probe built and existing bounded Rust tests passed 3/3. Initial unfrozen launch excluded; verified frozen rerun reproduced. Test split untouched.
- This localizes the error below immediate child TT lookup, likely alpha-beta/cutoff or descendant TT bounds; not yet distinguished.
- Next: M428 compare fresh-table narrow-window child against shared-table result and full-window child.


## M-428/M-429 ? Apparent minimax defect resolved as perspective error (2026-11-11)

- Corrected child evaluation: solve from `child.turn`, then convert utility to original perspective. Child values for the three fallback states are ?58, ?47, and 40; root values are ?38, ?38, and 40; regrets 20, 9, 0.
- M428 alpha-beta: full window ?58; inherited alpha ?38 returns ?52 fresh table; M427 shared context returns ?57. These are valid fail-low bounds for a minimizing child. Root choice ?38 is consistent.
- Prior M423?M427 claims of solver corruption are withdrawn; raw results retained with correction addenda. Exact solver remains unverified broadly, but this counterexample does not falsify it.
- New edge: root_player override with a different side to move makes solve_exact maximize the wrong player at its root. M430 will fix and test that API semantics.


## M-430 ? Correct root-player override semantics (2026-11-11)

- Root action selection now maximizes when the side to move is root_player and minimizes otherwise, in Python exact, Rust exact, bounded Rust, and the diagnostic probe.
- TDD exposed prior mismatches; exhaustive Python/Rust oracle and opposite-perspective Rust tests now pass. Bounded exact tests 3/3; Python oracle/parity tests 8/8 after release rebuild.
- Normal exact decision path (acting player is root_player) remains a maximizing root. No default/champion change, no strength inference, M417 test unopened.
- M423?M427 anomaly claims were corrected by M428/M429; child utilities had been evaluated with the wrong maximizing player.


## M-431 ? Anytime exact-endgame incumbent diagnostic (2026-11-11)

- Preregistered preserving a fully completed root action on timeout; if none completed, retain the existing max-immediate-score legal fallback.
- Focused Rust selection/fallback/perspective tests passed; Python exact/parity tests passed 8/8 for the replay build. The frozen 3-state, 9-decision train/validation replay lowered exact regret 20, 4, and 0 points; mean 9.67?1.67. Decision time 5,782?5,792ms, all legal.
- Diagnostic only, three game groups; no strength inference. Completed-root-action counts were not exposed. M417 test split not accessed; no seeds consumed. Candidate now has an explicit opt-in flag defaulting false; focused Rust/Python verification after wiring passed.
- Artifacts: `experiments/M-431_anytime_exact_endgame_incumbent_preregistration.md`, `M-431_implementation_freeze.json`, `M-431_anytime_exact_endgame_results.md/.json`, and `M-431_analysis_manifest.json`.
- Next: M432 fresh-game-group replication, seeds 20267255?20267264 registered; freeze the M417-derived collector/runtime before collection.


## M-432 ? Fresh-game-group endgame replication feasibility (2026-11-11)

- Frozen M432-derived collector/runtime before collection; seeds 20267255?20267264, five training + five validation, no test split. Two batches completed in 2,854.96s with 124 public decision rows.
- Train/validation integrity audit passed. Six ?6-tile bag-empty training rows occurred in three games; validation had five bag-empty rows but zero within the six-tile threshold. No validation move or candidate values were inspected.
- Frozen training diagnostic: all six baseline/treatment exact solves completed (largest decision 413ms), selected identical actions, and had zero regret delta. Validation feasibility criterion failed; no replication or strength inference. Candidate remains opt-in/default-off.
- Artifacts: M432 collection and analysis freezes, manifests, `M-432_public_trace_audit.json`, `M-432_training_diagnostic_results.json`, and `M-432_anytime_endgame_results.md/.json`.
- M433 preregisters 20 fresh groups with candidate slate ?16; next step is freeze its four-batch collector/runtime before collection.

## M-433 - High-branching endgame feasibility (2026-11-11)

- Frozen M433 collector/runtime; completed 20 fresh Macondo v0.13.8/NWL23 games (248 decisions) in 2,851.555 seconds. All four batches passed their registered caps and the public trace audit.
- Public eligibility only: 3 training groups and 2 validation groups met empty bag, combined rack at most six, and candidate slate at least 16. Validation required at least five groups; no validation move choices or continuation outcomes were opened and no comparison ran.
- Disposition: feasibility failure only, neither support nor falsification of the M431 incumbent mechanism. M431 remains opt-in/default-off; no champion/EX-182 change and no new test split access.
- Artifacts: `M-433_collection_manifest.json`, batch manifests/traces, `M-433_public_audit.json`, `M-433_feasibility_decision.json`, `M-433_high-branching_endgame_results.md`.
- M434 preregisters 90 fresh validation games with unchanged eligibility/gates to improve the chance of meeting the five-group minimum. Exact continuation: clone/freeze M433 collector and public audit for the 19 registered batches before collection; seeds 20267285-20267379.

## M-434 - Cohort sizing and frozen implementation (2026-11-11)

- Public-only M433 eligibility was 2 of 15 validation game groups. With a Jeffreys Beta(0.5,0.5) prior, the predictive chance of at least five qualifying groups in 90 new validation games is about 0.888; this is uncertain sizing guidance, not an outcome result.
- Reserved 5 training + 90 validation seeds (20267285-20267379), unchanged M433 stratum and outcome gate, 19 fixed five-game batches, 3,600s per batch and 14,400s total caps.
- Cloned M433 collector and public audit to M434-specific scripts. `py_compile`, CLI help, batch count/seed coverage assertions passed. M434 implementation freeze has 20 inputs; all file hashes and byte counts verified before collection.
- No M434 games collected yet. Exact next command from repo root: `.\\mitsake\\.venv\\Scripts\\python.exe mitsake\\scripts\\m434_high_branching_endgame_corpus.py --all`. Then run `.\\mitsake\\.venv\\Scripts\\python.exe mitsake\\scripts\\m434_high_branching_public_audit.py`; do not open move-level validation outcomes if fewer than five validation groups qualify.

## M-434 - Cap failure and M435 control change (2026-11-11)

- M434 did run after the prior "ready" checkpoint: its first batch returned `wall_cap` after 34,573.723s against 3,600s; one of five training games completed, a second began but did not complete, and no validation batch started. The seed block 20267285-20267379 is retired without retry; no outcome analysis or test access.
- Diagnosis is limited: collector deadlines are cooperative at agent-turn boundaries; manifests cannot distinguish host sleep/suspension from a long call. Treat this as runtime-control failure, no strength inference.
- M435 adds a separate supervisor. Short preflight with a 20-second synthetic sleep and 2-second cap killed the process tree, returned 124, and set/cleared the Windows execution-state request successfully.
- M435 uses fresh seeds 20267380-20267474, unchanged cohort/gates, and a verified 24-input freeze. Collection is running under the supervisor.

**M-435 live checkpoint (2026-11-11 20:47 local):** The supervised collector process tree is confirmed live (supervisor session 88867). Training batch and validation batch 01 have complete manifests; validation batch 02 trace is still growing, with no manifest yet. The run remains within its 14,400-second outer limit and no audit or move-level validation analysis has run. Continue polling session 88867, then run the public-only audit only after all collection completes. If the outer supervisor exits nonzero or writes an incomplete aggregate manifest, retire the full M435 block and do not retry.

## M-435 - Incomplete supervised cohort and M436 pivot (2026-11-11)

- M435 had five complete batches (25 games, 299 public decision rows) and a partial validation-05 trace, but no aggregate manifest. The supervisor and collector processes are absent; the session handle was lost. Full seed block 20267380-20267474 retired; no audit, validation move inspection, or test access.
- Completed batch costs ranged from 775.642s to 3,151.058s per five games. Five batches consumed about 2.5 hours, so the 95-game cohort is not feasible under its four-hour total cap. No algorithmic inference.
- M436 preregisters a 15-game training-only feasibility pilot using Macondo-hasty and the unchanged public eligibility filter. It has hard 900s per-batch and 3,600s total process-tree caps. Seeds 20267475-20267489. Next: freeze cloned collector, supervisor, and public audit; then collect only if freeze verification passes.

## M-436 - Fast-source feasibility disposition (2026-11-11)

- Frozen 22-input implementation; compilation, CLI, seed coverage, hasty Lua path, hash verification, synthetic supervisor checkpointing, and Windows process-tree kill check passed before collection.
- Supervised collection completed all 15 training games in three batches (61, 60, 58 rows; 179 total) in 425.066s. Each batch completed under 900s; total was under 3,600s.
- Public integrity/privacy audit passed. Eleven rows met empty-bag plus combined-rack<=6; zero rows/groups also had candidate slate>=16. No values/actions or validation/test data were analyzed.
- Preregistered stopping rule applies: stop the Macondo-hasty source line; do not collect validation on this source. This is feasibility-only, not evidence for/against M431. Keep M431 opt-in/default-off and preserve champion/EX-182 gates.
- Artifacts: `M-436_implementation_freeze.json`, aggregate and batch manifests, three trace files, `M-436_public_audit.json`, `M-436_feasibility_decision.json`, and results report.
- Next research should replace position generation with a materially different training-only mechanism and first test its public stratum yield; no repeat/scale-up of Macondo-hasty and no move-level inspection.

## M-437 - Invalid pre-freeze launch (2026-11-12)

- During a supervisor CLI preflight, `--help` was passed to a script with no argument parser. The script began launching policy workers before an implementation freeze existed.
- Confirmed the supervisor and descendants, terminated the process tree with Windows `taskkill /T /F`, and verified no M437 process remained. No public audit ran. Generated M437 files remain unopened; do not use or analyze them.
- Retire the whole common seed block 20267490-20267494 without retries. This is an implementation/protocol failure and gives no evidence about frontier-shaped generation.
- Added a real argparse help/preflight path to the supervisor. Fresh work must use M438 seeds starting at 20267495, preregister first, freeze and verify hashes, then run only after a harmless preflight check.

## M-438 - Fresh frontier source pilot (2026-11-12)

- Re-preregistered the three-policy self-play source experiment on fresh paired seeds 20267495-20267499; M437 artifacts remain unopened.
- `py_compile`, supervisor `--help`, non-running `--preflight`, seed/policy assertions, synthetic frontier-delta parity on 40 legal moves, policy-distinction fixture, and temporary supervisor checkpoint test passed.
- Froze 16 exact runtime/code/protocol inputs and verified every hash/byte count. Confirmed all M438 output paths were absent before launch.
- Collection is running under 900s per policy and 2,700s total external process-tree caps. Analyze only the public summary audit after all three policies complete; if incomplete, retire all M438 seeds and do not inspect policy values.

## M-438 - Exploratory source-feasibility result (2026-11-12)

- All 15 games completed in 70.211s. Public audit passed: frontier self-play produced 4/5 qualifying groups (6 high-branch rows); greedy and static-equity each produced 2/5 groups (2 high-branch rows each). Maximum eligible slate sizes: 18, 18, and 20.
- This is a small exploratory signal only. No action values, score outcomes, M431 statistics, validation, or test data were analyzed.
- M439 preregisters 30 fresh paired seeds with exact one-sided McNemar tests, Holm correction over two controls, and a minimum 12/30 frontier-group yield. Fresh implementation and freeze required before collection.
- Artifacts: M438 freeze, aggregate and policy manifests/traces, public audit, feasibility decision, and results report.

## M-439 - Independent frontier source replication (2026-11-12)

- Preregistered 30 fresh paired seeds (20267500-20267529), retaining the three M438 source policies and public-only measurement. M437 invalid artifacts and M438 discovery seeds are excluded.
- Implemented paired exact one-sided McNemar comparisons against greedy and equity, with Holm correction. Confirmation requires at least 12/30 frontier groups and corrected significance versus both controls.
- `py_compile`, safe `--help` and `--preflight`, seed assertions, exact McNemar/Holm arithmetic checks, 16-input freeze/hash verification, and output-path checks passed.
- Collection running under a 900-second per-policy cap and 2,700-second total external watchdog. Only run the public-summary audit after all policies finish.

## M-439 - Source confirmation disposition (2026-11-12)

- Completed 30 games per policy (90 total) in 323.122s; public-summary audit passed.
- Frontier: 11/30 qualifying groups (<12 gate), 104 exact-eligible rows, 12 high-branch rows, max slate 18. Greedy/equity each qualified 9/30; high-branch rows 10/11; max slates 20/24.
- Paired exact McNemar tests: frontier-only/control-only 6/4 vs greedy (raw p=.377), 8/6 vs equity (raw p=.395); Holm-adjusted p=.754 for both. No confirmation.
- Do not use frontier policy to produce an M431 cohort. No action values, score outcomes, validation/test data, or M431 statistics were analyzed.
- Next: test rack-mobility as a direct branching proxy using held public fixtures; freeze the mechanism and computational cost before any new source collection. M431 remains opt-in/default-off.

## M-440â€“M-444 - Rack mobility mechanism and native cost (2026-11-12)

- M440 was invalid: all fixtures had seven-tile racks and seven-tile refill prefixes, leaving empty candidate racks and no mobility variance. Classified as fixture failure, no algorithm inference.
- M441 corrected to six legal synthetic positions with six-tile racks and fixed four-tile draws. Exhaustive legal-move mobility had Spearman rho=.935 against next-slate width, beat score greedy 6/6 and static equity 4/6, at 177.546s Python runtime. Synthetic signal only.
- M442's top-four equity plus top-four score shortlist took 59.698s but retained only 91.3% of the exhaustive choice's slate width, below the registered 95% gate; reject the pruning shortcut unchanged.
- M443's full Rust list preserved exact move-set parity 36/36 and matched all six M441 mobility choices, but took 86.336s. The bottleneck was full move object materialization/conversion.
- M444 used the existing count-only native `max_play_score` path. It preserved exact parity 36/36 and all six reference widths in 55.428s, passing the synthetic gate by 4.572s. Result file: `experiments/M-444_count_only_rack_mobility_diagnostic.json`; script: `mitsake/scripts/m444_count_only_rack_mobility.py`.
- Interpretation: this is a synthetic mechanism and feasibility pass, not an engine strength improvement. It licenses only a fresh source-feasibility pilot. No champion/default/EX-182 change. Next inspect the source-policy harness and preregister the smallest pilot with frozen policies, seeds, runtime limits, and public-only output.

## M-445 - Rack-mobility source feasibility registration (2026-11-12)

- Registered five fresh common seeds (`20267530-20267534`) for greedy, static-equity, and count-only mobility self-play. The mobility controller chooses within the frozen equity/score union slate by resulting leave-rack legal-move count, with static equity, score, and stable move key as tie breaks.
- Primary public source metric remains the unchanged M439 high-branch endgame group definition. All policies play both seats; no actions, values, game outcomes, validation/test data, or M431 estimates may be opened.
- Added the M439-style worker, external process-tree supervisor, and public-only integrity audit with 1,800s per-policy / 4,500s total caps. Implementation freeze and preflight remain before collection.
- External source review: Gordon's GADDAG work describes exhaustive anchor-based legal move generation and deduplication; Quackle's public algorithm description separates move generation, static candidate ranking, and simulation. Neither supports legal-move count as strategic value; M445 treats it only as a testable future branching descriptor. See R-62.
- M445 completed all 15 games in 147.705s. Mobility took 97.320s and qualified 4/5 groups (13 exact-eligible rows, 5 high-branch rows, max slate 20), versus greedy 2/5 and equity 1/5. Paired mobility-only/control-only counts were 3/1 vs greedy and 3/0 vs equity. Pilot gate passed; no significance or strength claim. M446 is registered on fresh seeds 20267535-20267564 with unchanged M439 >=12/30 and paired exact McNemar/Holm confirmation criteria.

## M-446 - Rack-mobility source confirmation preregistered (2026-11-12)

- Reserved 30 fresh paired seeds `20267535-20267564`, with greedy/equity controls and the frozen M445 count-only mobility policy.
- Confirmation retains M439's exact source gate without adjustment: at least 12/30 qualifying groups and Holm-adjusted paired exact McNemar p<=.05 against both controls.
- Public-only telemetry; no action/value/outcome fields or M431 evaluation. Collection caps are 900s per policy / 2,700s total, with no retries. Implementation, preflight, and input freeze still required before collection.

## M-446 - Independent rack-mobility source confirmation (2026-11-12)

- Completed 90 paired-policy games on seeds `20267535-20267564` in 810.537s. Greedy/equity/mobility batches took 104.701/118.119/583.146s; all finished within registered caps.
- Mobility qualified 20/30 groups and generated 104 exact-eligible rows / 47 high-branch rows, versus 4/30 (47/4 rows) greedy and 11/30 (53/13) equity.
- Paired exact McNemar/Holm: mobility-only/control-only 17/1 vs greedy (adjusted p=.000145), 14/5 vs equity (adjusted p=.03178). Both comparisons and the unchanged >=12/30 yield floor pass.
- This confirms only the source-generation mechanism. The public audit opened no actions, values, outcomes, or M431 statistics. M447 now preregisters a fresh 5-training/15-validation public-state cohort; validation regret is gated on >=5 eligible game groups.

## M-447 - Fresh M431 public-state cohort collected and audited (2026-11-12)

- Completed five training and fifteen validation mobility-selfplay games (20 total) in 400.578s. Wrote 940 public decision-state rows; traces store public states and legal slate widths only.
- Public audit verified all four batches, hashes, seed coverage, public state schemas, tile counts, and absence of private/action/value/outcome fields.
- Training: 219 rows, 21 exact-eligible, 9 high-branch rows across 5/5 groups. Validation: 721 rows, 57 exact-eligible, 22 high-branch rows across 11/15 groups.
- The M448 opening gate passes (minimum five validation groups). Only validation states are used for primary regret analysis; training values remain closed. M431 remains opt-in/default-off.


## M-448 - M431 fresh-cohort analysis disposition (2026-11-12)

- Ran the frozen paired analysis on all 22 high-branch validation rows from 11 groups; all actions were legal and all decision latencies were below 6,250ms.
- Both baseline and M431 exact searches completed on every row (22/22 each); no actions differed, regret delta was zero on every row, and game-macro mean was zero. Maximum decision time was 1,449.078ms; maximum search exact nodes 19,764.
- Preregistered classification: no signal because timeout mechanism was not activated. Candidate slate >=16 was insufficient as an exact-search complexity proxy. Keep M431 opt-in/default-off. Next: public complexity descriptors or legal adversarial exact-endgame discovery, with independent data splits.

## M-449 - Exact endgame complexity discovery (2026-11-12)

- Preregistered and analyzed only nine eligible M447 training positions across five games; validation was not reopened and no test rows were read.
- Corrected a prototype that deep-copied full game/lexicon state and exceeded the five-minute cap. The final version copied only boards, used native root move lists and count-only reply enumeration, and completed in 25.278s. A terminal play that emptied the rack was assigned zero replies before the recorded run.
- Reply-count sum across all legal root plays correlated with exact nodes at Spearman rho=.650, compared with .500 for root legal move count and .353 for candidate slate width. Rack tile count had rho=.685. One case exceeded 6s at 229,303 nodes despite a moderate reply sum; descriptor is not a reliable timeout predictor yet.
- Classify as exploratory descriptor signal only. No strength or confirmation claim and no default changes. Next: fresh held-out public cohort and predeclared descriptor evaluation, or a legal adversarial state generator if source yield is inadequate.

## M-450 - Held-out exact-complexity descriptor diagnostic (2026-11-12)

- Collected 15 fresh games on seeds `20267585-20267599` in 283.885s. Public audit found 19 high-branch eligible states across 13/15 groups; 702 public decision rows recorded with no actions/values/outcomes/private fields.
- The audit wrote a `PASS` JSON with hashes/privacy checks and a 13-group gate, then exited on a post-write `KeyError` in its console summary (validation-only split, but summary indexed a missing training group). No artifact fields were altered by the error.
- Frozen analysis completed 19 exact roots in 43.049s. Reply-sum rho=.460 vs slate-width rho=.467; preregistered +.10 advantage failed. Rack-tile and board occupancy rho magnitudes=.572; score spread rho=-.597, descriptive only. No M447 data or test split reopened.
- Decision: descriptor not replicated; do not use as timeout predictor. M431 remains opt-in/default-off. Route investigation toward exact alpha-beta move-ordering effects.

## M-451 - Exact endgame root-ordering sensitivity (2026-11-12)

- Added explicit opt-in `root_order` modes to native exact solve; default remains mode 0, existing generator/history behavior. Modes: actor-favorable score first, rack-out/tiles/score, and actor-favorable score last. No production caller changed its default.
- `cargo check` and release maturin build succeeded. On nine M447 training positions (five groups), baseline matched archived node/utility results; all modes returned legal actions and exact utilities matched.
- Actor-score-first reduced nodes on 9/9 positions, median ratio .746 and geometric mean .427. Rack-out/tiles-first geomean .566; inverted score-last geomean 1.596 (2/9 lower). Development evidence only; preserve default mode 0 and validate independently.

## M-452 - Held-out actor-aware root ordering (2026-11-12)

- Preregistered and froze the M450 19-row / 13-group cohort before running one paired mode-0/mode-1 comparison per position. Baseline node counts matched M450 archived values; all actions were legal and paired exact utilities matched.
- Geometric-mean node ratio=.968, only 6/13 game groups improved; both preregistered gates failed. No retuning on this cohort.
- Decision: reject static actor-score-first as a general speedup; preserve mode 0 in production. Next M453: fresh development test of shallow/PV-informed internal ordering, with later held-out confirmation required.


## M456?M459 (2026-11-12)

M456 audit closed exact analysis at 7 eligible rows/4 groups. M457 failed before collection when its supervisor called the M456 worker; zero games were collected and fresh replacement seeds were reserved under M458. M458 completed 20 fresh games and audited 36 eligible exact positions across 18 groups. All modes preserved exact utility/legal output, but K=8/16/32 violated the frozen worst-group runtime ceiling despite wall geometric means .894/.843/.812. M459 reused those development positions to test bounded rank displacement. D2/D4 controlled worst-group slowdowns to 1.19/1.30 but increased mean nodes and runtime. No defaults/champion changed. Next: preregister M460 as a selective two-ply trigger diagnostic; avoid retuning K/displacement on this cohort.

## M460 (2026-11-12)

M460 used the 36 M458 development positions to test a baseline-first shallow-value trigger for K=8. Exact/legal parity passed. Gated wall/node geometric ratios were .925/.761, only 12/18 groups improved, and worst group slowdown was 3.163x. Node ratio matched ungated K=8, so the screen did not prevent harmful ordering; reject without threshold tuning. Next test preserving the baseline-first action before reordering remaining root moves. Defaults unchanged.

## M461â€“M462 (2026-11-12)

M461's baseline-first-preserving K=32 two-ply order reduced nodes but failed runtime and tail gates; K=8 was neutral. M462 tested root PVS on the 36 reused M458 development positions. Exact/legal parity passed; wall GM .766, node GM .735, 15/18 groups faster, maximum group ratio 1.30. Frozen development gate passed. Next collect fresh validation states and evaluate PVS vs baseline without reuse. Defaults/champion unchanged.


## M463 (2026-11-12)

Fresh 20-game validation cohort completed and audited (19 eligible exact positions across 14 groups). Root PVS preserved exact utilities/legal moves and passed timing gate (wall GM .851, node GM .823, 12/14 groups faster, max group 1.089). This is not playing-strength evidence. Next: preregister PVS for the budgeted exact solver and test completion/choice quality at equal deadlines.

## M465 (2026-11-12) â€” Fresh bounded PVS validation

Collected 60 fresh games (seeds 20267705â€“20267764), audited 94 eligible positions in 45 game groups, and completed the fixed three-budget analysis in 153.647s. All legal/exact checks passed. PVS completed 50/48, 67/63, and 83/80 positions at 100/300/1000ms; Holm p=.250/.1875/.250, so the preregistered gate failed with only 2â€“4 discordant groups per budget. The first analyzer launch stopped before reading outcomes due an auditor/analyzer gate-key typo; a pre-outcome erratum and copied runner changed only that lookup, leaving the frozen analyzer and freeze untouched. No Macondo screen, default change, or strength claim. M464 remains unconfirmed. See `experiments/M-465_bounded_pvs_validation_results.md` and `M-465_analysis_gate_erratum.md`.

## M466 registered (2026-11-12) â€” One larger bounded-PVS replication

Following M465's positive-but-sparse completion counts, preregistered a single fresh 360-game replication on seeds 20267765â€“20268124 (72 fixed five-game batches). The treatment, three budgets, grouped endpoint, exact sign tests, Holm correction, and hard correctness gate remain unchanged; minimum audit coverage is 200 eligible game groups. Collector, auditor, watchdog, analyzer, relevant code/runtime, NWL23, and prior M465 report are frozen (19 inputs; freeze SHA-256 `9268167481874907b9794b3496b2aed73ca9c55fb412f02ff7eecf35c8dbc238`). Script compilation, exact batch/seed mapping, and supervisor preflight passed. Collection is the next action; no outputs or outcome analysis exist yet.

## M466 disposition (2026-11-12)

The larger replication completed and passed: 533 positions / 267 groups, exact/legal correctness, and significant adjusted improvement at 100/300/1000ms (Holm p=1.94e-6, 2.79e-9, 1.22e-4). PVS completions were 312/284, 410/380, 484/471. Advance to one five-game equal-budget `macondo-simming` screen after adding opt-in SearchAgent plumbing and preregistering fresh seeds. The result is not whole-game strength evidence and does not change the champion or EX-182. See the M466 report.

## M467 disposition (2026-11-12)

Preregistered the five-game matched-budget mode 0 vs 13 screen after M466 passed its independent completion replication. Wired root-order as opt-in, ran focused Python/Rust parity tests and a release native build, and froze M467 inputs. Control panel telemetry then violated the frozen 1,200 ms total decision cap: 9/16 initial Mitsake turns exceeded it (max 1,459.917 ms). Stopped before treatment, preserved the partial trace, retired all reserved seeds, and made no strength inference. Next: diagnose cap enforcement/overhead with a fixed-state timing experiment before any further Macondo screen. See M467 results and freeze.

## M468-M471 checkpoint (2026-11-12)

M468 reserve 250ms reduced fixed-state overruns but failed strict gate (8/16 control, 1/16 treatment); M469 warmed reserve 300ms was inconclusive due only 2/16 control overruns, despite 0 treatment. M470 then passed on 32 states/four fresh trajectories: control 10/64 >1,200ms, treatment 0/64, max 1,084.0ms; native warmup 1,359ms reported separately. Added opt-in --search-warmup-native to EX043 panel and test; existing reserve flag used unchanged. Focused Rust/Python endgame parity and panel tests passed (29), runner py_compile and CLI preflight passed. M471 five-game screen is preregistered/frozen on fresh seeds 20268136-140, mode 0 vs 13, warmup and equal 300ms reserve; run with frozen combined-cap supervisor. No strength inference until full panel artifacts and gates are analyzed.


## M474 disposition (2026-11-12)

M474 ran the frozen five-game paired comparison on 20268143-147 with the seeded Macondo v0.13.8 helper at 16 threads. Both panels completed in 1,497.4s total. Control/treatment had 62/56 Mitsake decisions, maxima 1,003.9/1,070.1ms, and no >1,200ms decisions. Total decision compute was 45,950.1/45,736.8ms (per-game delta -0.46%). Exact eligibility was 6/1 and exact solves 6/1; the seven-total exposure gate passed, but the additional-treatment-completion gate failed. Paired spread delta -9.4 points; non-crushing gate passed. No strength claim; no confirmation. Next: replay identical eligible endgame states under both frozen exact solver modes with legal/exact parity and completion/time outcomes, then choose a materially new search hypothesis from that diagnostic. Full results: `experiments/M-474_seeded_pvs_screen_results.md`; raw JSON/JSONL/logs and supervisor in `experiments/M-474-panel/`.

M475 replayed seven distinct M474 exact-eligible states under modes 0/13 at 100/300/900ms (42 calls). Completions: 5/5, 5/6, and 7/7 respectively. All actions legal; completed score values agree. Retrospective diagnostic only. The 300ms single-state edge does not support broader claims; conditional completion ties at 900ms. Close this solver line and search a different mechanism. See M475 results and JSON.


## M476 disposition (2026-11-12)

Screen completed in 3,743.4s under the 7,200s combined cap. Control 5/5, W-D-L 3-0-2, mean -1.6; treatment 5/5, 1-0-4, mean -23.4. Paired spreads [-116,-19,+182,-70,-86], mean -21.8. Mean decision compute/game 52,570ms control and 58,188ms treatment (+10.69%); this fails the unchanged ?5% gate. Max Mitsake decisions 5,972.5/5,964.2ms, zero over 6s. No truncation. Posterior: 53 updates, 3,524 particles, 10 fallbacks, 13.524s total. M310 integrity audit: 20/20 positions selected and candidate coverage; 17/20 control and 19/20 treatment complete, all remaining marked position_time_cap (6s), no errors. No confirm/guardrail, conditional seeds retired. See M476 report and artifacts.


## M477 disposition (2026-11-12)

M477 replayed five frozen M403 states with one warmup and five paired fixed-RNG proposal streams per state. Checksums matched the preregistration/freeze, raw output status was complete, and focused tests passed (20). Ordinary states completed 64/64 rack likelihoods each time. The preregistered high-cost state 3 completed 3,3,4,4,4; weighted-prefix TVD exactly equaled unweighted-prefix TVD on all five runs (0/5 weighted closer), falsifying the salvage hypothesis. Keep timeout output invalid. Results: `experiments/M-477_deadline_partial_posterior_diagnostic_results.md`; raw JSON SHA-256 `77d47994eb7b1e47f929b3bcc0a09d6a5f123988347a6f91ab2f0508bee1591e`. Next M478 should measure root-action decision value/regret under common compute, with held-out public states and no partial-posterior use.


## M478 disposition (2026-11-12)

M478 finished the frozen five-state development replay in 516.5s after two incomplete resource-bound attempts. Attempt 3 used an exactly parity-tested batched Rust scorer and persisted complete artifacts. All 25 posterior updates completed; all paired actions were in the frozen candidate pools. Posterior changed 5/25 moves. Primary one-reply posterior regret medians tied in all five states (equal-weighted median delta 0.000); state mean deltas were 0, 0, -0.020, 0, +1.749. This falsifies the preregistered one-reply hypothesis, not the full depth-2 model or general strength. Release build succeeded; focused tests 22/22 passed; freeze and result checks passed. See M478 results, raw JSON, and attempt logs. Next M479 preregisters common posterior worlds across root candidates as a variance-reduction experiment.

## Session 246 - M479-M481 paired posterior-world research (2026-11-12)

M479 compared independent versus common posterior rack worlds on five reused M476 states. Its paired loop kept dispatching fallback trials after cap: 18/25 deadline overruns (max 5,386ms), 7,725 fallbacks; regret result invalid under unequal compute and preregistered broad hypothesis failed. Diagnosed the missing shared-world boundary stop. M480 added the opt-in Rust cap check; focused tests passed (6 passed, 1 skipped), release build succeeded. Same 25 pairs showed 7,725 to 226 fallback trials, 18 to 2 overruns, max 5,386 to 193ms, balanced root coverage. M481 preregistered and reran the regret comparison after repair. All 25 pairs complete; median compute difference +24ms; only one state median improved and primary mean state-median delta was -0.209, falsifying general CRN benefit. Archived all raw progress, freezes, reports, and decisions. No champion/default/promotion changes. Next: investigate the single state-conditional response mechanism with fresh, independently selected public states; avoid repeating common-world CRN broadly.


## Session 247 - M482 corrected posterior decision-leverage screen (2026-11-12)

M482 collected five fresh Macondo public-state games and passed the 20/20 M310 state audit. Attempt 1 stopped after candidate slate mismatch; attempt 2 corrected the pool and completed all calculations. Its original grouped CV included five ineligible openings; the raw file was preserved and a frozen checksum-guarded reanalysis used only the 15 preregistered posterior-updated states. Corrected held-out metrics fail both gates (RMSE skill -0.122; Spearman .351); runtime median/p90 595/1,997ms. No strength or production inference. Archived report, raw data, freezes, and corrected result. Next register a fresh-state sparse action-sensitivity descriptor diagnostic; next seed pointer 20268183.


## Session 247 continuation - M483 full-depth-2 reference feasibility (2026-11-12)

Source inspection found M482's one-reply evaluator was mismatched to production depth-2 search. M483 preregistered a one-state feasibility probe on the M482 development state. Two preflight-only import failures were documented; final corrected freeze passed hash verification. All 768 full-depth-2 fixed-world candidate values were finite and complete in 18.45s (300s cap); candidate IDs matched M310. No decision-value claim. Next use fresh seeds from 20268183 to compare posterior and uniform selected root actions under an independent full-depth-2 reference.


## Session 247 continuation - M484 full-depth-2 posterior decision regret (2026-11-12)

Five fresh games on 20268183-187 completed in 1,574.3s. M310 selected 20 positions; all 20 passed candidate order/public transition checks, 19 value analyses completed, one hit the 6s audit cap, and actual live action was in the slate on 19/20. Fifteen post-opponent states passed eligibility; 13 posterior updates completed and two fell back at 500ms. M484 evaluated all 15 states, 32 pilot and 128 independent reference worlds per arm, 12 roots, full native depth-2 legacy evaluator; runtime 1,320.8s. Primary mean posterior-reference advantage -0.153/state, cluster bootstrap [-2.069,+1.971], 2/5 game means positive: no screen signal. Reference best actions differed on 5/13 states, while the M482 one-reply reference differed on 1/15, but average advantage did not replicate. Prereg asked for paired world-level uncertainty; implementation stored means only, so this secondary is omitted and recorded as a deviation. No conditional confirm, no strength claim. Next: audit/select a distinct research mechanism; do not repeat posterior-vs-uniform on this cohort.

### M500 completion (2026-11-12)

Completed the preregistered 200-game characterization on seeds 20268578-20268777. All games completed; zero truncations; 4,866 telemetry rows. Mean Mitsake spread -7.73 (t95 [-20.71,+5.25]), W/D/L 88/2/110, inconclusive. Descriptive seat means: +9.78 as starter and -25.24 as second. Archived report and updated registry/decision/hypothesis. Next action: inspect seed assignment and initial-deal reproducibility under seat reversal; then preregister a fresh diagnostic if valid. No default/champion/promotion change.

### M501 correction and M502 setup (2026-11-12)

The first M501 launch used GOMAXPROCS=1 but omitted the custom helper's MACONDO_BOT_SIM_THREADS=1. Stopped and retired the block 20268778-20268877 after five complete games and a partial sixth; 140 turn rows retained, no outcome analysis. The paired duplicate-seed path itself passed freeze-hash, syntax/CLI, and synthetic manifest-order checks. Fresh M502 seeds 20268878-20268977 are preregistered with explicit helper thread control; 34 frozen files verified. Next: launch only after the correct thread variable is set, then monitor per-game runtime and all paired seed records. No strength claim or promotion change.

### M504 completion (2026-11-12)

The process ended after 118 terminal games (59 pairs), with no partial game. Continued only on the 41 untouched registered seed pairs; the 82-game continuation completed. Both freezes verified. Full sample: 200 games/100 pairs, W/D/L 94/0/106, start-minus-second spread +31.27, paired t95 df99 [-0.70,+63.24], inconclusive. Pair-average spread -3.63, t95 [-15.89,+8.64]. The seat-assignment lead remains unresolved and is not a general strength result. M505 registered 200 fresh pairs to independently clarify it; no pooling/default/champion change.

### M505 setup (2026-11-12)

Preregistered a fresh 200-pair same-deal seat-assignment confirmation after M504's +31.27 estimate narrowly missed its lower-bound gate. Seeds 20269178-20269377 split into four sequential 50-pair segments to keep each process bounded; total 400 games, same primary threshold and no pooling. Exact helper, data path, ONNX runtime, timeout, and thread count are frozen. Next: verify freeze, run the four segments sequentially, then perform the frozen aggregate only after full coverage.

### M505 completion (2026-11-13)

All four preregistered segments completed: 200 pairs / 400 games, zero truncations, 8,736s total. Start-minus-second seat-assignment delta +26.66, paired t95 df199 [+4.79,+48.53], passing the preregistered gate. Pair-average spread -3.45, CI [-11.93,+5.04], W/D/L 179/1/220; no overall-strength or promotion claim. Independent SciPy t-interval check matched. Logged two deviations: segment-1 interim summary exposure (no adaptation) and inaccurate raw opponent-version fallback label; frozen executable/model/runtime hashes confirm v0.13.9. Next M506 isolates move order from the rack assignment.

### M506 setup (2026-11-13)

M505 confirmed a joint seat-assignment effect but did not isolate move order from which initial rack went to each engine. M506 preregisters 200 fresh pairs (four 50-pair segments) to hold each named agent's rack fixed while reversing first move; log hashes for both racks and the remaining ordered bag. Primary paired delta, t95 df199 lower-bound >0; secondary Welch difference from M505. Next implement opt-in paired mode, validate the rack/bag fingerprints on a consumed technical fixture, freeze all code/runtime assets, then collect.


**M506 disposition (2026-11-13):** The frozen rack-held seat swap completed 199 pairs / 398 terminal games. One game in seed 20269518 was interrupted when the runner process disappeared; the pair was retired and never retried or replaced. The other 49 segment-3 pairs were collected from untouched seeds in a separate continuation file; all completed pairs passed rack/opponent-rack/ordered-bag fingerprint checks. Completed runs had zero truncations and reported 6,927.1 seconds, under the 14,400-second aggregate cap. The attrition-aware 199-pair diagnostic found start-minus-second +21.21, t95 df198 [+3.05,+39.36]; M505-minus-M506 component +5.45, Welch 95% [-22.88,+33.79]; pair-average spread -11.32, 95% [-22.15,-0.49]. Since the registered 200-pair gate was not completed, this is not a formal confirmation or general strength/promotion claim. Preserve original M506 frozen analyzer unchanged; see `M-506_attrition_199_results.md`, `M-506_s3_interruption_deviation.md`, and `m506_analyze_move_order_attrition.py`. Champion/default/EX-182 unchanged.

**Next research:** inspect exact information-set assumptions in root/depth-2 reply search; construct a deterministic counterexample test for whether any future reply choice conditions on hidden rack information unavailable to that player. In parallel, preregister a fresh rack-quality ? seat-order interaction only if a rack descriptor can be computed without outcome leakage. Do not reuse M506 seeds for strength claims.


### M507 mechanism and feasibility checkpoint (2026-11-13)

Inspected EX-224's native call path and found that legacy counter-search samples the root's future refill before simulated opponent reply selection. Registered M507 before implementation: expected response over one shared hidden-refill information set, with eight residual-bag orders and opponent refill before root counter refill. Oracle passed 101/101 against exhaustive response selection; fixed two-world leak penalty was 50, generated-fixture mean penalty 19.05. Native `counter_search_expected` is opt-in. Source audit, focused legal/court tests, and fixed opening-derived feasibility smoke passed; 2/2 depth-2 trials completed in 1.417s without fallback or cap hit. `cargo check --release` and `maturin develop --release` passed. No seeds, strength panel, or default changes. Freeze and report are under `experiments/M-507_*`. Next preregister multi-state eight-world accuracy/runtime against larger fixed-world estimates before any compute-matched Macondo screen.


### M507 preregistration deviation

Native runtime feasibility and legal root output passed, but the planned fixed-Scrabble-position native reply/value parity check was not completed. The synthetic oracle validates the decision rule independently and the source audit validates draw order; neither proves the native selector returns the exact expected reply on a controlled tile fixture. Keep all strength testing gated. Next add a reproducible native fixed-world seam and exhaustively compare reply choice/value against the independent reference.


### M507 native parity completion / M508 launch-ready (2026-11-13)

Added a deterministic native diagnostic that accepts fixed residual-bag orders and invokes the same per-reply evaluator/selection helper as production. Fixed CAT/CS/ART Scrabble fixture: two legal reply candidates, three common refill worlds; both native expected values match independent Python enumeration within 1e-9, and selected reply index matches. `cargo check --release`, `maturin develop --release`, targeted correctness tests, source audit, and fixed-state smoke passed. The earlier deferred parity note is superseded; M507 still has no strength evidence. Preregistered/froze M508: eight local Greedy-vs-Greedy seeds, 16 public states, eight-world prefix against 512 shared orders, 300s cap. Next run frozen M508 collector and preserve any partial result.


### 2026-11-13 - M515 replication and K4 closure

Completed M515 on seeds 20269613-20269632 (40/40 games, no truncation, within wall cap). Verified all 40 frozen code/binary/data hashes. Audit found four 1,200ms search-deadline overruns, invalidating paired strength inference. Mechanical paired calculation: -51.4, nominal t95 df19 [-109.2,+6.4], 7 positive/13 negative; do not interpret as compute-matched strength. No pooling or promotion. Closed unchanged K4 and selected selective response-computation allocation as the next hypothesis family. See M-515 result and integrity audit; next external seed 20269633.


### 2026-11-13 - M516 gates pass; M517 invalid screen

M516 paired-world response racing passed its registered public-state gates on 16 states: 0.000 mean regret, 100% agreement, 42.97% fewer candidate-world evaluations than K8. Full-search integration `counter_search_racing` passed focused release/parity/legal tests. M517 on fresh seeds 20269633-20269637 completed 10 games; one treatment move exceeded 1,200ms (1,244.497ms), invalidating paired inference. Nominal paired mean -56.0, t95 df4 [-283.5,+171.5], 2/3 positive/negative; no confirmation. Trial count fell to 1,338 vs 6,241 control. Key diagnosis: M516's racing cost exceeded fixed K4 (13.69 vs 12 candidate-world evaluations), despite beating K8. Close unchanged candidate; next explore root-action-level compute allocation with a fresh public-state diagnostic. Artifacts and integrity notes archived in M516/M517 experiment folders.


## 2026-11-13 autonomous research checkpoint: M519-M524

M519 closed valid/nonpositive; M520's one reduced fixture was insensitive; M521/M522 exact parity passed but sensitivity gates failed. M523 verified 1.2s vs 3s Macondo helper contexts on a fixed opening. M524 then failed in full games: control 20/20 with one Mitsake overrun; treatment stopped after seven terminal and one partial game when Macondo v0.13.9 hit context deadline and panicked in `endGameBest`. All 38 M524 frozen hashes matched. Retire seeds 20269648-20269667. See M519-M524 experiment records and latest `AGENT_CURRENT.md`. No promotion/default/champion changes.


### 2026-11-13 - M528-M530 rack posterior calibration closure

M528 retry1 corrected a seat-bookkeeping error and found tau3 worse than uniform on the M527 development traces. M529 grouped CV selected tau6 over tau3 in all folds but remained worse than uniform; the authorized M530 prospective check used 20 fresh seeds and failed all registered tau6-vs-uniform gates. Exact replay: 20/20 games, 230 eligible states, zero deadline overruns/truncations, Macondo median decision 3,096.5ms. Brier uniform/tau3/tau6=0.003313/0.003384/0.003325; tau6 favored 5/20; 95% cluster interval for difference [-0.000039,+0.000058]. The analyzer's first pass aborted on a terminal attribute typo before aggregates; retry1 fixed only `game_over` to `over`, with inherited freeze match and separate amendment/freeze. Close temperature-only recalibration. Next audit pinned Macondo v0.13.9 inference/ML-simming bots and local ladder coverage.


### Session 249 - M531-M533 Macondo inference feasibility (2026-11-13)

M531 source audit established that SIMMING_INFER_BOT has a default 20s inference timeout independent of its move context, while SIMMING_WITH_ML_EVAL_BOT is not classified as simming and FAST_ML_BOT failed an ONNX API mismatch. M532 added optional deterministic budget controls in an isolated Macondo v0.13.9 helper; CGO-disabled probe failed its frozen timing gate. Installed MSYS2 UCRT64 GCC; M533 CGO-enabled replication failed the same gate on the same diagnostic CGP. All source freezes/audits and diagnostic reports are retained under experiments/M-531 through M-533. No competitive seeds, strength inference, or promotion. Continue with in-helper timing instrumentation and phase-tail feasibility before designing a fresh competitive comparison.


### Session 250 - M534/M535 Macondo inference observability (2026-11-13)

M534 fixed-state internal timing showed BestPlay uses nearly all 3s; context expired 9/9; LastInferenceCount=0. M535 later-state fixture (five prior search plays, preceding non-bingo five-tile move) still had 0/9 nonzero posterior racks and failed its preregistered >=8 gate. Both integrity audits pass. This leaves a source-path uncertainty, not a strength result. Exact continuation: instrument pinned v0.13.9 RangeFinder preparation/inference errors, InferElapsed, SimCount, and posterior length in an isolated helper; verify whether rangefinder runs and returns support. No competitive seeds used; next benchmark seed remains 20269698. No promotion/default/champion change.


### Session 251 - M536-M539 history-aware inference mechanism (2026-11-13)

Corrected the research interpretation: the M532-M535 CGP snapshots had no event history, so RangeFinder never attempted inference; their timing was simming fallback only. Direct telemetry in M536 showed `no events`. M537 established exact history reconstruction from GCG. M538 identified three invalid GCG geometries; M539 corrected the serializer and all five fixture parity checks passed. Ran the frozen 15-call M539 probe: no process timeouts, inference attempted and complete in all calls; budget10 LiftBits positive on 3/5, exactly passing its preregistered directional mechanism threshold. All calls nevertheless report context deadline exceeded at 3s, so no action/strength benefit established. All freeze hashes match. No competitive seeds used; next competitive seed remains 20269698. Exact continuation: inspect the pinned Macondo context and RangeFinder call path, design bounded-deadline inference test, then gather new unopened history states; retain M539/M538 as discovery only.


### M540 - Inference deadline propagation (2026-11-13)

Inspected pinned Macondo source and found leaf-budgeted inference is detached via `context.WithCancel(context.Background())`. Preregistered and built a separate source/helper copy with only parent changed to the existing BestPlay ctx. All three parity preflights passed; caps 3/6/12 completed in 3.24/6.26/12.10s, inference sim counts 5/10, 10/10, 10/10. Confirmed cancellation propagation, not strength. Nineteen frozen hashes match. Proceed M541: same five already-opened states, context-bound treatment, budget10 and fixed decision cap3, one call each; discovery only. No seed consumption.


### M541 - Five-state deadline-bound screen (2026-11-13)

All five exact history parity checks and inference attempts passed; no process timeouts. The 3.5s process-wall feasibility gate failed: 1/5 calls met it. Context-bound inference used 4-7 of 10 mini-sims and true-leave LiftBits were positive in 2/5. Integrity audit passes; no strength inference. Next register fresh unopened history collection beginning at unused competitive seed 20269698; test tighter adaptive inference allocation only after fresh cohort exists. No defaults/champion changes.


### M542 - Collection failure (2026-11-13)

Attempted fresh history cohort 20269698-20269702. Freeze generation failed on a nonexistent helper-source path, but because the shell continued after the Python failure, collection started. Macondo helper exited 3221225794 after 7 partial rows on the first game; no panel aggregate or terminal games. Stopped collector; retired full block under no-retry rule. Partial trace/log preserved; helper hash matches M530. This was an orchestration failure and not valid experimental evidence. Next diagnose helper/orchestration on non-seed fixtures; make freeze a hard prerequisite before a fresh seed block.


### M543 - Non-seed helper diagnostic (2026-11-13)

Five direct helper calls on the fixed M539 CGP all succeeded, identical move, median 3.09s. Frozen hashes pass. Runner printed a summary TypeError after writing all results; no reruns. M542 failure remains unresolved and may be input-specific/transient. No seeds used. Proceed to M544 fresh block only with strict fail-fast freeze gate and capture failed request CGP.


### M544 - Fresh history collection complete (2026-11-13)

Collected seeds 20269703-20269707 against Macondo v0.13.9 SIMMING_BOT under the frozen M530 EX-182/clock settings. All 5 games completed; 120 turn rows and final states replayed exactly. Zero truncations, overrun, helper failures. Integrity hashes match. Five-game score is incidental, no strength claim. Next M545 should freeze the first-eligible-per-game selector and test inference on this fresh discovery cohort. Next unused seed 20269708.


### M545 - Fresh history posterior diagnostic (2026-11-13)

M544 fresh cohort produced five eligible states. M545 exact parity and inference passed 5/5; no process timeouts; all five LiftBits positive (range +0.214 to +2.035; median +0.460). Each inference used 4-7/10 mini-sims. All decision contexts expired, and only 2/5 calls were <=3.5s process wall. Positive posterior mechanism signal only, no move-quality/strength inference. All 39 frozen hashes match. Next independently replicate on a larger fresh cohort, then compare action value under fair compute.


### M546 - Independent fresh cohort aborted (2026-11-13)

Pre-run freeze succeeded for seeds 20269708-20269717. Four games reached terminal state, fifth failed when Macondo v0.13.9 endGameBest context expired and panicked on an empty move slice. Collection gate 10/10 failed. Full block retired; no replay/state selection/inference on partial trace. Next seed 20269718. Next M547: same Macondo bot/runtime but 6s decision allowance on a new reserved block; strict frozen fail-fast collection.


### M547 - Fresh cohort collected successfully (2026-11-13)

Ten seeds 20269718-20269727 completed against Macondo v0.13.9 SIMMING_BOT with 6s Macondo allowance; all else M530 collection settings. Runtime 764.2s. Exact replay 227 turns/10 games, no truncation, helper failure, or Mitsake overrun. Integrity passed. Data collection only. Next M548 first-eligible states, same bounded inference protocol as M545.


### M548 - Independent posterior replication failed (2026-11-13)

M547 ten-game cohort supplied nine qualifying first states; tenth game ineligible and skipped, no substitute. Exact histories and inference passed 9/9, no timeouts. Positive true-leave LiftBits 5/9 (55.6%), below preregistered 70%; contexts expired 9/9, 2-6/10 mini-sims. M545 5/5 signal did not replicate. Freeze hashes pass. No move-quality/strength inference or production change. Next classify by frozen descriptors and preregister a distinct mechanism on new states.


### M549 - Descriptive state dependence

M545/M548 combined descriptively (n=14): sim_count vs LiftBits rho +0.525; inference time -0.029; bag count +0.067; log posterior support -0.152. 10/14 positive pooled, not a confirmatory result. No p-values or cutpoint search. Next M550 paired 3s/6s within-state diagnostic on M548 nine states; opened data only.


### M550 - Paired inference compute diagnostic

The first frozen runner path failed before calls; retry1 repaired only the fixture directory. On nine same M548 states, 6s vs3s increased inference mini-sims in 9/9 (median +4), but true-leave LiftBits increased only 5/9 (gate required7/9). Positive count moved 5/9 to8/9; per-state changes mixed. All 6s contexts expired. No process timeouts, exact parity9/9, frozen hashes pass. Conclusion: more work is not uniformly beneficial; no strength/default change.


### M551 - Posterior ensemble stability diagnostic

Five independent seeds x nine M548 states, 45 calls; exact parity45/45, no timeouts. Ensemble LiftBits positive7/9 but exceeded M548 one-run lifts only5/9, failing registered threshold. Several states had sign changes across seeds and high within-state variation. This is posterior noise evidence only; no strength/action-quality claim. No defaults changed. Next uncertainty-aware compute allocation must be evaluated on held-out action-value outcomes, not true-leave score alone.


## M-552 - True-rack immediate reply proxy (2026-11-13)

Retry1 completed nine M548 states; parity/control calls 9/9 and frozen hash mismatches %d. Treatment beat uniform control on the one-reply proxy in 2/9 (gate 6/9), mean paired delta -17.67. No strength claim. Initial runner failed before calls because it expected an absent `play` field; retry1 read frozen M548 stdout, with separate amendment/freeze. Next fresh-state decomposition of own score vs exact-rack reply exposure; avoid retuning opened data.


## M-553 - Fresh-history action-value replication (2026-11-13)

Collected seeds 20269728-20269737: 10/10 terminal, 237 exact replay rows, no truncations/overruns. Frozen selector yielded 9 states. Exact parity 9/9, no process timeouts; treatment proxy better2/9, mean delta -25.78 (required >=70%). Treatment own-score delta -19.44; reply-score delta +6.33. Gate failed and hash audit clean (36/36 frozen files). No strength/default change. Next inspect Mitsake belief-to-action design; cohorts retired from tuning.


## M-554 - Signaling-game mixed-strategy reproduction (2026-11-13)

Passed source-position/solver diagnostic: 27/27 GCG score checks, DITZ and JELL movegen checks, equilibrium probabilities 2/3, value -1/3, gap 1.1e-16; source 2x2 matrix transcribed, not a full independent extensive-form solution. This is one constructed position under a prize-equity objective that ignores spread. Generic CFR EX-241 remains rejected; no defaults/champion changes. Next audit/prototype specialized information-set solver for naturally occurring low-bag states under spread.

- **M559 (2026-11-13):** Conservative common-completion sensitivity on M558 partial game; 96 branches mapped, all 12 rack tiles/empty bag verified, 4096x4 LPs feasible with max gap 1.46e-11. All twelve rack worlds retained [0,1] H11 equilibrium intervals in each scenario; cross-scenario separation 0, so registered sensitivity signal failed and policy remains unidentified. No seeds/strength/default changes. See M-559 results and integrity audit. Next M560: source-backed audit of the current frozen Macondo baseline and recent performance evidence.

- **M560 (2026-11-13):** Reconciled active rung-13 promotion reference, runtime defaults, Macondo comparisons, and historical champion registry. EX-182 remains official promotion court; rung 13 is blocked. EX-182 10-game and M500 200-game direct comparisons are inconclusive; EX-277 is compute-confounded. M-215 reply-move mismatch is a candidate limitation but based on a tiny holdout and exact-move metric. Next M561: verify hidden-rack capture feasibility, then preregister a fresh public-state reply score/value-regret diagnostic. No seed/default changes.


## M561 - 2026-11-13
Collected 17 complete fresh games from the 20-seed cohort; Macondo panicked at the frozen 6-second limit on the next late-endgame seed. Minimum registered cohort met. Board-delta plus true-rack replay uniquely validated 200 plays; 15 exchanges and all tile transitions passed. Ten event score deltas included terminal playout settlement and were replaced by replayed word scores per a frozen amendment. Result: median immediate-score regret 9; 36.3% >=15, cluster 95% CI [26.7%,45.7%]. Material mismatch rule supported; no strength claim. Secondary static-equity ranks lead to fresh prospective M562 on seeds 20269758-20269777.


## M563/M564 - 2026-11-13
M562 failed feasibility after six games at 6s; no metrics. M563 raised Macondo context to 12s on seeds 20269778-20269797; all 20 games completed. 239 plays replayed uniquely; 16 exchanges validated; metadata label correction recorded and all 27 pre-run hashes matched. Rank shift +0.0463, cluster CI [+0.0321,+0.0620], below registered practical threshold. M564 exploratory 5-fold grouped CV on M563 found softmax(static_equity/4) candidates outperform softmax(score/8) by +0.490 nats/play, 95% game cluster [+0.290,+0.693], with positive heldout gain in 17/20 games. This is not independent evidence. Next M565 tests fixed models on seeds 20269798-20269817 at 12s; no refitting.


## M565 complete - 2026-11-13
All 20 fresh games at Macondo v0.13.9 SIMMING_BOT 12s completed, 237 plays and 17 exchanges. Rack/transition replay passed; 28/28 pre-run hashes matched; corrected panel opponent-version label matches v0.13.9. Fixed static-equity softmax T4 beat score softmax T8 by +0.483 nats/play (cluster 95% CI [+0.301,+0.655]), positive in 17/20 games. No strategic value or strength claim. Next M566 applies T4 to posterior inference and compares hidden-rack composition Brier against T3/uniform on new seeds 20269818-37.

## M566 complete - 2026-11-13
Collection: 20/20 terminal games, 517 turn records; Macondo v0.13.9 SIMMING_BOT at 12s, seeds 20269818-20269837. Exact replay and hidden-rack integrity passed. First-eligible selection: 19/20 states. T4 vs T3 primary Brier improvement -0.00009654, game bootstrap CI [-0.00020887,-0.00001381], gate passed. Uniform mean Brier remained lower than T4 by 0.00004481. Belief-quality result only. Report: `M-566_calibrated_choice_likelihood_rack_brier_results.md`; raw rows: `M-566_choice_likelihood_rack_brier_results.json`; freezes: implementation and analysis JSONs. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m566_choice_likelihood_rack_brier.py`. Next M567 preregisters 50:50 T4/uniform mixture vs raw T4 on fresh seeds beginning 20269838; no production changes.

## M567 complete - 2026-11-13
20/20 fresh Macondo v0.13.9 12s games, seeds 20269838-20269857; 495 turns replayed, 20 eligible states. All 30 preregistration hashes were checked before run; corrected analysis amendment hashes passed 7/7. Fixed half T4/half uniform minus raw T4 mean Brier -0.00007190, game bootstrap 95% CI [-0.00020742,+0.00004705]. Inconclusive under registered threshold. Blend beat uniform descriptively by 0.00007220. Original analyzer stopped before metrics; corrected source and amendment freeze are recorded. Report: `M-567_posterior_uniform_shrinkage_results.md`. Next M568 independent 40-game test of same treatment.

## M568 complete - 2026-11-13
40/40 games, seeds 20269858-20269897; 1,023 turns exact replayed; 39 eligible states. All 30 pre-run hashes matched before collection; 7 corrected analysis hashes passed. Fixed blend minus raw T4 Brier -0.00025412, 95% cluster bootstrap [-0.00033817,-0.00017342], support gate passed. Uniform still beat blend by 0.00011476. No strength claim. See `M-568_posterior_uniform_shrinkage_confirmation_results.md`. Next M569 direct blend-vs-uniform test on 40 fresh games.

## M569 complete - 2026-11-13
40/40 games, seeds 20269898-20269937; 1,013 turns replayed; all 40 states eligible. 30 pre-run hashes and 5 analysis hashes matched. Blend-uniform mean Brier -0.00005800; 95% bootstrap [-0.00019670,+0.00005468], inconclusive. No strength claim. Report: M-569_posterior_blend_vs_uniform_results.md. Next route: examine state-information heterogeneity before selecting a fresh confirmatory split.

## M570 exploratory diagnostic complete - 2026-11-13
M569 development traces yielded 476 legal Macondo plays after excluding 36 exchanges and separating 30 terminal settlements. Frozen hashes 33/33 passed. Under all-legal equity-softmax T4, top K=4/8/16/32 had mass 0.610/0.709/0.796/0.869 but action coverage 44.9/55.2/65.7/77.1%. Small top-K support is not faithful to Macondo choices; no strength claim. Report: `M-570_topk_equity_reply_mass_results.md`. Next: fresh replication, then inspect tail action values before proposing a head-tail model.

## M571 infeasible - 2026-11-13
Macondo v0.13.9 panicked in late endgame after 6/40 complete games; seed 20269944 has 19 partial turns. 169 rows total. Minimum 30 complete games/400 plays unmet; no outcome metrics or replacements. Last recorded state: bag emptied after Mitsake's play; captured stack reaches `eliteBestPlay` endgame dispatch. All 30 pre-run hashes match. Partial stream and failure audit preserved. Next: M572 pinned source/helper audit.

## M572 source audit - 2026-11-13
Read-only inspection confirmed the recurring v0.13.9 panic mechanism: `Solver.Solve` suppresses deadline/cancel errors and can return an empty principal variation if no iteration completed; `endGameBest` then indexes `seq[0]`. Preserved M524/M546 logs show the timeout followed by the exact index panic. M571 itself lacks the leading panic text, so its trigger is consistent with but not directly proven as the same timeout. The M571 union-support minimum failed; no metric. No code/binary changed. Any new cohort needs a separately preregistered clock policy; do not silently patch the benchmark opponent. Source audit: `M-572_macondo_endgame_panic_source_audit.md`. Next: inspect historical decision-time/deadline distributions and assess one bounded higher-clock feasibility cohort, or use a separately scoped stable opponent if infeasible.

## M573 preregistered - 2026-11-13
Reserved seeds 20269978-20269987 for a ten-game Macondo helper feasibility probe at a 24s hard decision cap, with the M571 panel/helper configuration otherwise held fixed. Gate: 10/10 legal terminal games, zero helper/panic/truncation/Mitsake deadline failures, <=3600s; no game-spread, support, or strength analysis. The probe checks collection feasibility only; passing does not bound rare failures. Freeze and integrity checks must pass before launch. See M-573_macondo_24s_feasibility_preregistration.md.

M573 precollection command correction: the panel rejected two mutually exclusive telemetry flags before any game, seed draw, or decision. The seed block remains unused. Dropped the search-rack flag, retained only post-choice Macondo-rack telemetry, recorded amendment M-573_precollection_amendment.md, and updated the implementation freeze. No hypothesis gate or experiment setting changed.

## M573 complete; integrity gate failed - 2026-11-13
The corrected 24s Macondo feasibility cohort completed all 10/10 games on seeds 20269978-20269987 in 510.41s, with 247 contiguous turn rows, zero Macondo helper failures/panics/truncations, and 33/33 frozen hashes matching. However, 59/121 Mitsake decisions exceeded its frozen 1200ms ceiling, violating the preregistered zero-overrun gate. No spread, action-support, or strength metrics were computed. Seeds spent; no replacements. The Macondo-completion component passed for this small cohort, but overall feasibility failed. Results: M-573_macondo_24s_feasibility_results.md. Next inspect prior M467-M471 deadline-reserve and full-panel evidence before selecting a new timed panel.

## M574 complete - 2026-11-13
The 300ms Mitsake reserve with Macondo v0.13.9 at a 24s cap passed its ten-game feasibility gate on seeds 20269988-20269997: all games terminal, 244 contiguous rows, zero truncations/helper failures/1200ms overruns, maximum decision 1112.063ms, 38/38 hashes. Duration 509.82s. No strength/action metrics inspected. Seeds spent. Next: preregister a fresh action-support replication using this configuration, separate from M569/M571.

## M575 preregistered - 2026-11-13
Reserved 40 fresh seeds 20269998-20270037 to retest the structurally different top4-equity plus top4-score reply support after M571 failed to collect its minimum. Use Macondo v0.13.9 at 24s and the M574-validated 300ms Mitsake reserve; all other EX-182 court settings frozen. Primary is game-equal action coverage gain, threshold lower 95% cluster-bootstrap bound >+0.05; falsify material gain if upper bound <=0. Require 40/40, zero failures/overruns/truncations, >=400 valid plays and exact replay. No strength inference. Analyzer must be frozen before collection; data seed stream hash before analysis. See M575 preregistration.

## M575 complete; integrity gate failed - 2026-11-13
40/40 games completed in 1978.65s; 964 contiguous turn rows, 43/43 implementation hashes, zero truncations/helper failures. Timing gate failed: 2/478 Mitsake decisions exceeded 1200ms (max 1286.336ms). Both were in game index3/seed20270001; one opening +1.736ms, one early/midgame +86.336ms. The latter was inside the native search call (1262.598ms), with 2.258ms root movegen and zero cooperative movegen interruptions. Exact inner stage is unresolved. Analyzer was not run; no action-support, spread, or strength metrics. Seeds spent. See M-575_equity_score_union_reply_support_results.md. Next: instrument native stage timings on frozen legal states; don't retune the support candidate or threshold.


## 2026-11-13 - M576-M579 capped-search diagnostics
M576 profiled eight reused M341 high-response states at the 1200ms cap/300ms reserve. All 24 calls passed timer sanity with no decision overrun. Response generation accounted for >=60% of trial time in 4/8; the remaining four also spent 44-55% in opponent reply generation. M577 paired cooperative movegen off/on for five pairs per state. All actions were legal and all calls stayed <=1200ms; the feature interrupted in all eight states but completed trials declined >10% in 7/8, none improved >=10%, median state-relative change -21.8%. Registered throughput hypothesis falsified.

M578's preregistered A/S/T/E fixture produced only tied available reply scores; preserve this negative result. M579 preregistered a distinct A/T/E/J/R fixture and confirmed a partial best reply of 6 vs exhaustive max 20 at visit budget39/40. Targeted cargo test passed; no full test suite was run. This demonstrates possible value bias from an incomplete movegen result, not playing-strength impact. Next M580 should add an explicit completeness signal at depth-2 reply generation and skip incomplete trial values; first inspect call sites and design a local parity/counterexample check before any strength screen. Champion/default/EX-182 unchanged; no seeds consumed.


## 2026-11-13 - M580-M582 root interruption and fallback
M580's registered quality gate failed: the runner assumed native root_legal_moves telemetry that the Python bridge does not expose and incorrectly rejected legal exchanges. No completeness inference from M580. M581 corrected the observable and exchange-rule checks on eight held-out high-branching states. At a deliberately tight 1ms native cap, all controls returned plays; cooperative movegen interrupted in all eight treatment states and returned legal exchange fallbacks despite available plays in 3/8. This establishes a stress-path behavior, not live-clock prevalence.

M582 added an opt-in recovery in SearchAgent: if cooperative interruption coincides with native returning None, regenerate legal Python plays and choose the normal static-equity top. Its frozen cohort passed under the registered trigger interpretation: two observed recoveries both selected exact static top; all actions legal, zero treatment exchange/pass with legal plays, controls matched, max 576.078ms. A third prior fallback did not recur in this timed rerun. The original runner summary conflated prior events with actual recovery triggers; analysis amendment preserves the correction. Cooperative option remains off by default. Next M583 must address interrupted partial-but-nonempty root lists by exposing a root-specific interruption signal and using a complete legal fallback only when root enumeration was interrupted; test at 1ms, then evaluate at the 1200ms/300ms-reserve diagnostic budget. No strength claim, competitive seeds, or champion/default change.


## 2026-11-13 - M583 root-specific interruption screen
M583 added a root-specific deadline bit captured immediately after native root generation and propagated it through the PyO3 result, bridge, and SearchStats. On the exact eight M581 states, paired cooperative-off/on calls passed at both 1ms stress and 1200ms/300ms reserve. Stress treatment root-interrupted 8/8 and every replacement selected the independently ranked complete-list static top; controls matched M581. At live clocks root interruption was 0/8 while aggregate later-stage interruption was 8/8, and no fallback fired. All 32 actions were legal; zero overrun, max live decision 1046.640ms. Focused Rust test passed and release extension rebuilt. No strength claim. Feature stays opt-in. Next verify reserve feasibility at 400ms on fresh seeds 20270038-20270047 to reopen the M575 action-support diagnostic under strict timing integrity.

## M584 complete - 2026-11-13
The preregistered 400ms decision-reserve feasibility cohort passed on ten fresh NWL23 seeds 20270038-20270047. Ten terminal games, 246 contiguous turn rows, zero truncations/helper failures/1200ms overruns, 122 Mitsake decisions (maximum 959.686ms), 35/35 frozen hashes, and 488.38s elapsed. Timing/integrity only; no action-support, spread, or strength metrics were computed. Seeds spent. This is a ten-game feasibility signal, not proof against rare overruns. Next: independently preregister a fresh action-support cohort using the validated 400ms reserve.

## M585 complete; strict timing gate failed - 2026-11-13
All 40 fresh games on seeds 20270048-20270087 completed in 1876.30s; 977 contiguous rows, 40 seeds, zero truncations/helper failures, and 37/37 hashes. One of 483 Mitsake decisions exceeded 1200ms (max 1251.756ms), on seed 20270062/game14/turn14. The native search call was 1223.587ms while root generation was 1.268ms. The exact nested stage is unresolved. Per preregistration the action-support analyzer was not run; the hypothesis remains untested and seeds are spent. M586 preregisters ten fresh games testing cooperative movegen with the same 400ms reserve; no strength/action-support analysis.

## M586 complete - cooperative deadline feasibility pass
On fresh seeds 20270088-20270097, opt-in cooperative movegen plus the M583 root fallback completed 10/10 games in 504.07s. There were 126 Mitsake decisions, zero >1200ms overruns, maximum 832.532ms, and 88 movegen deadline interruptions. All 41 frozen hashes matched; no truncations/helper failures; Macondo telemetry present. No outcome/action/strength metric. This is a ten-game feasibility signal only; M577's completed-trial reduction remains. M587 is preregistered to retest the action-support hypothesis on a fresh 40-game cohort under this exact configuration.

## M587 action-support diagnostic complete - 2026-11-13
Integrity and replay gates passed on 40 fresh games: 998 contiguous turns, zero >1200ms decisions across 495 Mitsake choices (max 867.744ms), 329 cooperative interruptions, 46/46 hashes, 480 valid Macondo plays, rack conservation and exact move/score replay. The registered mean game-equal coverage gain for E4+S4 over E4 was +0.04979, bootstrap CI95 [+0.02896,+0.07276]. It is positive with an interval excluding zero, but does not clear the preregistered +0.05 lower-bound gate; classify the material-gain result as inconclusive. This is opponent-action support only, not strength. M588 will test whether expanding immediate-score support from four to eight moves adds at least 2pp over E4+S4, on a fresh held-out cohort and the same timing configuration.

## M588 support-breadth diagnostic complete - 2026-11-13
All integrity/replay gates passed: 40 games, 467 valid Macondo plays, zero 1200ms Mitsake overruns (488 decisions, max 861.360ms), 344 cooperative interruptions, 50/50 hashes, exact legal/score replay and rack conservation. E4+S8 exceeded E4+S4 action coverage by +0.04052; 20,000 game-cluster bootstrap CI95 [+0.02618,+0.05484], passing the preregistered +0.02 lower-bound threshold. The expanded set averaged 9.29 moves (max12), with lower conditional static equity and score. This is support evidence, not strength evidence. Next investigate an opt-in E4+S8 candidate pool and fair-clock exploratory comparison; do not promote based on support alone.

## M589 candidate-pool implementation screen passed - 2026-11-13
Added opt-in `equity4_score8` (deduplicated equity top4 plus score top8, returned in equity order, <=12 roots). Focused test independently matched membership/order, exercised ties/overlap, a score-only addition, blank rack, short legal slate, and confirmed the existing E12+S12 union's behavior. Native and Python paths returned legal choices with identical root IDs. Both panel and replay CLIs accept the new pool; release extension rebuild passed (six existing dead-code warnings). No seeds or strength metrics. Feature remains opt-in. Next M590 uses five paired fresh seeds for an exploratory equal-wall-clock comparison against current E12+S12; no significance/confirmation claim.

## M589 native correction / M590 invalid screen - 2026-11-13
The initial M589 test inherited Python mode and did not prove native support. M590 treatment failed before a game because the Rust ranker rejected `equity4_score8`; the five paired seeds 20270178?20270182 are retired. Control outcomes were not examined. Added the native Rust pool branch, rebuilt the release extension, and corrected the test to explicitly check native ranking against independent expected IDs plus legal Rust and Python fallback choices. Focused tests passed (2/2); this is correctness only. See M589 correction freeze/note and M590 invalid-screen results. Next: preregister a fresh exploratory equal-clock screen on seeds 20270183?20270187 only after verifying current commands/configuration and freezing inputs. Feature stays opt-in.

## M591 equal-clock exploratory screen complete - 2026-11-13
The corrected M591 panels passed integrity on fresh paired seeds 20270183?20270187: both 5/5 terminal, 15 frozen hashes matched, no truncation/helper-error/illegal-action/1200ms-overrun events. Descriptive spread delta treatment minus control was +38.4 mean (three positive, two negative pairs); both arms were 4?0?1 with score rate .80. Treatment completed fewer full depth-2 trials (3809 vs 5058); actual root counts were not recorded. Five pairs provide no strength or promotion evidence. Keep E4+S8 opt-in. Next: preregister a fresh 20-pair confirmation using the authoritative EX-182 court and its frozen primary metric/advancement gate. See M591 results and integrity artifacts.

## M592 20-pair exploration confirmation complete - 2026-11-13
Integrity passed on 20 fresh paired seeds; 16/16 hashes, 40/40 terminal games, zero truncations/helper errors/illegal actions/1200ms overruns, 492/494 turn rows, 1906.4s total. Paired mean spread delta +20.15, bootstrap 95% CI [-25.4,+63.0], 14/20 positive. Both arms 11-9, score rate .55; criterion CI lower >0 not met. Treatment completed 15,403 full depth-2 trials vs control 20,418; weighted search time 577.6ms vs699.1ms/decision. No strength or rung-clear claim. Next diagnose candidate counts/work allocation on paired fixed states; no unchanged 20-game rerun. E4+S8 remains opt-in.

## M593 candidate-budget screen complete - 2026-11-13
19/19 frozen hashes matched; all three arms passed 5/5 terminal games and zero timing/helper/illegal failures on 20270208-20270212. Release extension and 4 focused tests passed. Adaptive E4+S8 preserved fixed-pool candidate order, raised requested calls from mean 75 to 97.54 per decision, and raised completed full depth-2 trials from 61.86 to 74.95 per decision (+21.16%, gate +15%). Five-game means (control/fixed/adaptive) +45.4/+11.6/+54.4 are descriptive, no strength claim. Next M594 fresh 20-pair three-arm exploration confirmation; adaptive vs E12+S12 primary, adaptive vs fixed E4+S8 secondary.

## M594 adaptive E4+S8 confirmation complete - 2026-11-14
Integrity passed across 60 games, seeds 20270213?20270232: 19/19 hashes, zero truncation/helper/illegal/1200ms-overrun events, 2723.6s total. Primary adaptive-control paired delta +16.45, 95% bootstrap CI [-17.75,+49.50], 13/20 positive; primary gate failed. Secondary adaptive-fixed +29.80, CI [-45.35,+91.25]; also inconclusive. Adaptive absolute result was 13-7, +50.90 mean, panel CI [+4.29,+97.51] under altered timing. This is not the official EX-182 court. No rung/default change. Next preregister fresh exact-court confirmation, seed 20270233 onward.

## M595 official EX-182 result - 2026-11-14
20/20 terminal games per arm on seeds 20270233?20270252; 16/16 frozen hashes and all integrity checks passed. Adaptive E4+S8: +58.4 (95% CI [+11.33,+105.47]), 12?8; control: +85.25 [+24.36,+146.14], 13?7. The treatment passes the registered absolute rung-13 significant-win criterion. The paired treatment-control mean was -26.85 (6 positive, 12 negative, 2 ties), descriptive only because no comparative interval/adoption criterion was preregistered. Rung 13 is cleared for the tested package; champion/default unchanged. Full report, integrity audit, freeze, and interpretation amendment are in experiments/M-595_* artifacts. Next: preregister a fresh paired relative-strength confirmation; do not pool M595.

## M596 relative EX-182 comparison - 2026-11-14
Integrity passed on 20 paired fresh seeds 20270253?20270272 (40/40 terminal, 17/17 frozen hashes, zero truncation/helper/illegal/config errors; panel wall 1907.1s). Primary paired spread delta adaptive minus union was -40.30, paired t95 df=19 [-92.39,+11.79], with 5 positive, 14 negative, 1 tie. Preregistered relative-adoption rule failed; upper endpoint crosses zero, so classify inconclusive, not a supported loss. Absolute panel means treatment +12.15 (CI [-41.84,+66.14], 10?10), control +52.45 ([+2.23,+102.67], 14?6). No adoption/default change; do not repeat unchanged. M595 remains the separate absolute rung clear. Next isolate shortlist displacement from candidate-aware trial allocation before another competitive panel. Full artifacts: experiments/M-596_* and scripts/run_m596_ex182.py, m596_adaptive_vs_union_ex182.py.


## M597 completed; M598 frozen for confirmation - 2026-11-14
M597 cap-fill mechanism screen completed on five fresh pairs with all arms terminal and source/runtime/input hashes passing. The first frozen audit script had two overstrict telemetry assumptions; before any spread/WDL comparison, a separate integrity correction applied the preregistered actual-root and single-in-flight-fallback rules. Corrected integrity passed. Capfill increased full trials/decision by 225.2% and mean search time by 53.7% relative to fixed96; median root visit range was one. The five-pair capfill-minus-union +84.0 (5/5 positive) remains descriptive only. The run also exposed one cap-hit fallback per eligible decision and frequent final-call overrun; timing is fully reported. Reserved fresh seeds 20270278-20270297, preregistered M598 paired relative and absolute gates, and verified the 39-file freeze. Next execute M598; no champion/default change.


## M598 complete; M599 cross-opponent screen frozen - 2026-11-14
M598 integrity passed: 40/40 terminal games, exact paired seeds, 39/39 frozen hashes, zero truncations/helper/illegal/court/log failures; panel wall 2236.5s. Capfill-minus-union +32.40, paired t95 [-39.57,+104.37], 11/8/1, inconclusive. Capfill absolute +95.45 [38.84,152.06] passed the existing significant-win criterion; union also passed (+63.05 [4.73,121.37]). No adoption/default change. Resource audit: capfill 80,139 trials/261 decisions (307.05/decision) vs union 28,313/246 (115.09); treatment realized 42.27s exact-endgame time vs 0.89s control, including a 29.4s full decision. M598 is not pooled with prior blocks. Seeds 20270298-20270302 are reserved for the M599 five-pair cross-opponent harmfulness screen vs `macondo-level5-prob`; preregistration and freeze pass. Next execute M599 under its two-hour cap.


### Session 2026-11-14: M600 union-root cap-fill; M601 continuation
Implemented opt-in `equity_score_union_capfill` in Python and Rust, preserving union candidate ordering and using balanced deadline-fill rounds with actual visit-count denominators. Added native/Python parity, visit-accounting tests, and CLI support. Release extension rebuilt; focused tests passed 76; full pytest passed 665 with 1 skip.

M600 seeds 20270303-20270307 passed all integrity gates and frozen hashes. Compute mechanism passed: 390.26 vs 113.28 full trials/decision (3.445x), +24.6% rollout elapsed, median root range 1. Five-pair delta -18.4 (3/2) is descriptive; no harm trigger or strength inference. Archived the results and exact timing/endgame work.

M601 preregistered and froze 67 files for 20 fresh paired EX-182 seeds 20270308-20270327 against Macondo SIMMING_BOT. Relative criterion: paired t95 df19, mean>=+8 and lower endpoint>0. No pooling/default change. Next run `mitsake/.venv/Scripts/python.exe mitsake/scripts/run_m601_union_capfill.py`, then `mitsake/.venv/Scripts/python.exe mitsake/scripts/m601_union_capfill_analysis.py` only after both arms finish.

### Session 2026-11-14: M602 full-support reply policy screen
Implemented and tested opt-in Python/Rust `equity_softmax_all` replies; release extension rebuilt, focused checks passed, and full suite passed (668 passed, 1 skipped). Frozen 75 implementation/data/helper hashes before running five fresh EX-182 pairs. Both arms completed in 561.51s and passed integrity. Treatment-minus-control deltas were -86,-14,-30,-58,-44 (mean -46.4), meeting the preregistered harm stop. Treatment doubled rollout time and reached 20.67s maximum decision with substantially more endgame solver work. Archived raw panels, integrity audit, results, and report; retired this exact policy without strength/default claims. Next M603 is a controlled mechanism diagnostic separating hypothetical-state response calibration from full-support compute cost; don't rerun M602 unchanged.

### Session 2026-11-14: M603 streaming softmax sampler
Implemented native online weighted-reservoir sampling and separately named opt-in `equity_softmax_stream`; release extension rebuilt. Correctness: targeted Rust tests and 100,000-draw distribution test passed; native depth-2 integration passed. The 12-position frozen benchmark returned exact full action counts and 12/12 faster positions, N-to-one retained reply storage; registered per-position median ratio 0.7765 missed the <=0.75 gate. No strength panel. Full Python suite reached 100% with one task route-format failure; corrected `M603` to `M-603` and reran the failed test successfully. The initial full Rust run lacked `PYTHONHOME` and failed to import `encodings`; setting it to `sys.base_prefix` made the full 84-test Rust suite pass. Next: M604 offline held-out hidden-rack reply prediction test, before any new game panel.

### Session 2026-11-14: M604 hidden-rack predictive likelihood pilot
Inspected M565/M566/M568/M569 evidence and preregistered a reused-cohort development pilot with game replay, no-label prediction, and pre-scoring hash freeze. The 40 M569 games replayed; 40 predictions froze before target labels, 38 target plays scored with native all-legal T4 probabilities. Posterior-minus-uniform mean -1.136 nats/play, game-cluster CI [-108.096,+90.517]; both mixtures covered 42.1%, so result is inconclusive under the registered support gate. No panel/default change. Preserve M604 provenance amendments and freezes. Next M605 tests rack-particle support/diversity without tuning M604 labels.

### Session 2026-11-16: M665-M667 research continuation
Formally disposed M665 as exact-oracle compute infeasible: 173 development / 251 held-out public root groups were audited, but no exact root value completed; held-out values remain unopened. M666's frozen threshold-8 direct strength panel completed its 40-game control, then hit the 7,200s cap with treatment incomplete. Did not inspect comparative outcomes; retired seeds 20296028-20296047, no strength inference. A post-disposition three-family slate selected M667's online Bayesian mixture over fixed leave-value action models. Implemented the isolated prequential log-weight scorer; eight focused tests passed. M640/M641 indicate 40/40 game support and runtime are feasible by projection only. No M667 seed reservation/data or engine/default/champion change. Next audit M640 replay/rack timing and freeze the M667 collector/analyzer before reserving 20296048-20296127. Full handoff: `session_checkpoints/2026-11-16-m666-m667-research-checkpoint.md`.

### Session 2026-11-16: M667 disposition and M668 compact-key prototype
M667's frozen 80-game action-prediction panel completed in 1,462.91s. Development and held-out data were physically separated. Both stages passed legality/rack/tile integrity and support (292 and 297 eligible actions across 40 groups). Held-out gain was +0.01846 nats/action, but game-cluster 95% CI [-0.00932,+0.04131] crossed zero; advancement failed. Retired all M667 seeds; no strength/default/champion/EX-182 claim and no held-out tuning. The post-disposition slate selected runtime representation work. M668 implemented an isolated exact `[u8;27]` tile-count key prototype; its original timing report used an unregistered ratio-of-marginal-medians and is invalid. After documenting the estimator correction, the registered median paired key-build/hash/probe ratio was 2.0841 over the current string key, with exact identity checks passing. The Rust endgame suite passed 18/18 with `PYTHONHOME` set. No production solver change. Next: preregister/freeze a full exact-solver comparison using identical states, exact value/root-action parity, and a solver-level runtime gate. Full checkpoint: `session_checkpoints/2026-11-16-m667-m668-checkpoint.md`.
# M673 complete / M674 routed - 2026-11-16

M673 collection completed 30/30 eligible public roots from 30 Macondo source games across HASTY/SIMMING/ELITE (10/profile), with 15 development and 15 heldout roots. Collection took 911.2s under its 2,700s limit. Both evaluation halves passed integrity and exact call accounting at 17,280 baseline, 17,280 treatment, and 138,240 reference calls per stage; four fixed workers. Development mean worst-case-regret delta -0.176 (95% stratified game-cluster CI [-0.761,+0.240]); heldout +0.554 (95% CI [-0.825,+2.497]), with 5/15 action disagreements. Heldout result is INCONCLUSIVE; no strength panel, promotion, default, champion, or EX-182 change. Total evaluation 3,859.5s of 10,800s. M673 source/cohort seeds 20296178-20296207 retired; next fresh seed 20296208. Family: Opponent action/reply, streak 1. Post-result three-family slate selected M674 Compute-allocation regret-bound racing. Next formalize its estimator and allocation rule and preregister before implementation or data. See M673 disposition, slate, and checkpoint.


# M674 complete / M675 routed - 2026-11-16

M674 passed cohort integrity and exact equal-call accounting (17,280 control, 17,280 treatment, 138,240 reference calls per stage). On the 15 heldout positions, adaptive regret racing worsened worst-case regret by +0.529603, stratified source-game bootstrap 95% CI [+0.056530,+1.137214], with 5/15 selector disagreements; all profile means were positive. This meets the preregistered EVIDENCE_AGAINST gate for the tested fixed racing rule. No general claim against adaptive allocation, competitive-strength result, or production/default/champion/EX-182 change. Seeds 20296208-20296237 retired; next fresh seed 20296238. Family route: Compute streak 1 -> Search structure streak 1. M675 selected from a three-family slate: exact tiny legal nonempty-bag information-set counterexample. First formalize a bounded legal fixture and independent exact oracle, then preregister. Do not reuse M673/M674 heldout outcomes. Full checkpoint: session_checkpoints/2026-11-16-m674-complete-checkpoint.md.



# M675 complete / M676 routed - 2026-11-16

M675 collected 60 sanitized public roots from 40 fresh local RandomAgent games (20 dev/20 heldout source games). Public tile/history support audit passed; five roots per split were selected before value evaluation using hidden-world count Ã— legal-play count. Exact two-root-decision evaluation against frozen GreedyAgent completed for all 10 selected roots under 250k expansions/60s/2GiB per tree. Development gaps: +0.25, +11.625, +14.25, +3.25, +6.333 (mean +7.142); heldout gaps: +7.25, 0, +4.125, +2, +16.125 (mean +5.90). A separate physical-tile-subset exhaustive oracle exactly matched both development policy values on all five roots. Registered local seeds retired; no Macondo competitive seed, strength, production/default/champion/EX-182 change. The result supports strategy fusion in this narrowly bounded finite-horizon setup; generality/prevalence and playing-strength impact remain unknown. Next fresh Macondo seed remains 20296238. Post-M675 three-family slate selects M676 Belief state: exact rack/bag support contraction from public opponent actions, with predictive calibration as the first gate. See M675 disposition, slate, and checkpoint.

# M676 preregistered / Tier 1 started - 2026-11-16

The post-M675 three-family slate selected Belief state. M676 freezes one mechanism: exact finite old-rack/refill enumeration under the same T6/gamma=1 action likelihood as the 64-particle control, on bag-1–3 states. Primary diagnostic is heldout current-rack composition Brier; action-policy misspecification remains a known limitation. Preregistered before tests or data; no seeds reserved. External transfer recorded from Richards & Amir (IJCAI 2007) and Silver & Veness (NeurIPS 2010), with no code copied. Next run focused physical-subset correctness tests, then build the label-blind local runtime harness. See M676 preregistration.

# M676 disposition / M677 selected - 2026-11-16

M676 exact posterior passed 10 focused tests. The frozen one-shot label-blind local probe ran 20 fresh NWL23 RandomAgent games (6760001–6760020), yielding 28 exact updates over 19 games. Median latency 114.95ms, p95 1,293.54ms, 25/28 <=1.2s, but one legal bag-2 state with 63 rack hypotheses took 5.156s; the preregistered >2s hard cap fails. The matching particle control took 516.87ms and returned `inference_budget_exhausted`. No hidden labels persisted and no Macondo seed was reserved. Retire local seeds 6760001–6760020; next Macondo seed remains 20296238. Exact predictive claim unadjudicated.

Source audit found the M676 native action likelihood materializes the full legal-play list and equity array independently for each candidate rack. Rust already exports a mathematically exact streaming softmax reducer over the callback move generator. A three-family slate selected M677 infrastructure-only parity and latency testing on fresh local states. Candidate hypotheses and external mechanism notes are in `experiments/M-676_post_disposition_three_family_slate.md`. Next preregister M677, then implement/freeze; do not rerun M676 or loosen its caps.

# M677 disposition / M678 selected - 2026-11-16

M677 tested the existing Rust streaming softmax likelihood on 26 fresh label-blind low-bag states. Full-support legal counts matched; max probability difference 1.67e-16 and max posterior TV 4.13e-16. Exact streaming update latency was <=1.2s on 25/26 and <=2s on all 26. Paired raw likelihood median stream/materializing ratio was 0.999, with one state at 1408ms streaming vs 24.95ms materializing; speedup unsupported. Retire local seeds 6770001-6770020; no Macondo seed/label use. M678 selected from a three-family slate: a new shared rack-support GADDAG traversal, with deterministic parity as first gate. See M677 disposition/slate and M678 preregistration when created.

# M678 component complete / M679 selected - 2026-11-16

M678's deterministic rack-support bitset passed five tests against an independent per-rack Counter oracle across duplicate tiles, natural/blank tokens, exact multiset requirements, incremental transitions, and sibling paths. The frozen 100,000-query benchmark had 27 support racks and 301,688 transitions: 0.196s bitset vs 19.726s naive (100.4x). This is only a synthetic compatibility-kernel result; no GADDAG/movegen or end-to-end latency was measured. No game seeds/data used. A three-family slate selects M679 native shared rack-support GADDAG integration; exact legal-move identity/count and probability parity precede local latency. See M678 disposition/slate and freeze/results.

# M679 complete / M680-M681 route - 2026-11-16

M679 shared super-rack likelihood passed exact legal-move/count/action-probability parity; on 27 fresh local low-bag states it was faster 27/27, paired median ratio 0.3473, max 183.25ms. This is only likelihood compute feasibility. Retire local seeds 6790001-6790020.

M680 first-principles review caught a hidden-rack prior error inherited from M676. The correct prior weights each complete old rack `h = residual + played` by `product_t C(U[t], h[t])`; sampling residuals uniformly from the post-play pool is not equivalent. Amendment 01 corrected the math before any external reservation. Independent complete-rack plus explicit refill oracle parity passed within 1e-12. Seven focused tests passed (including the M679 parity tests). Corrected local one-shot feasibility: 35/40 eligible games, all valid, median 38.08ms, p95 138.00ms, max 1,554.22ms; 34/35 within 1.2s and all within 2s. Original v1 runtime results and seeds 6800001-6800040 are retained but invalid for corrected code; corrected seeds 6800101-6800140 are retired after the valid run.

The full fresh Macondo collection on 20296238-20296417 failed closed after 927.87s on the known CGP helper `index out of range [0] with length 0` panic. Per preregistration, retire the complete range without replacement. Partial turn stream is label-bearing and sealed (861,774 bytes; SHA-256 884bad0702c570584b37bfd20b84ac64845e3c52f575676250a8cc4fcdaa423e); no replay, prediction, or score opened. No prediction/strength result. Next Macondo seed 20296418.

M680 is the second consecutive substantive Belief-state experiment. The new diversity slate selects M681 Search structure. M681 preregistration tests explicit public-information root selection against top static equity on fresh local bag-1-3 roots with an independent exact oracle. Next: Tier 1 tests, collector/solver implementation freeze, then local development and heldout evaluation. Do not inspect or reuse M680 partial labels, and do not reuse M675 heldout roots/values. The global champion remains guarded legacy Rust depth-1 6x4; no defaults, EX-182, ladder, or champion changes.

# M681 feasibility disposition / M682 selected - 2026-11-16

M681 focused Tier 1 physical-index parity passed (9/9 tests). The frozen one-shot local cohort on 6810201-6810240 had 37 eligible public roots (18 development, 19 heldout); no opponent racks or bag order were stored. Top 10 public-complexity roots were frozen in each split. All ten development treatment evaluations reached the registered 60-second cap, so no exact treatment/baseline values or cohort oracle calls completed. Heldout policy values remain unopened. This is a search feasibility failure; the strategy hypothesis is unadjudicated. Retire the complete local block; no Macondo data or labels were used. See M681 disposition and frozen artifacts.

Three-family slate selects M682 Compute allocation: BAI-style confidence-bound best-arm allocation over frozen root actions, compared with equal per-action sampling using exact one-response value regret. This is materially different from M674's uncertainty-directed proxy. Do not reuse M674/M681/M675/M680 data or code. Next: preregister only after proving a safe terminal reward bound and specifying fixed evaluation budget, paired scenario generation, exact oracle, interval coverage, and fresh seed rules. No champion/default/EX-182 change.


# M682 preregistration, scenario audit, and source freeze - 2026-11-16

M682 compute-allocation family preregistered before scenario audit execution and before local seed use. Amendment 02 operationalizes common-scenario identity, exact rack/bag marginal tolerances, scenario seed uniqueness, and lag-1 checks. The 5,000-row audit passed: 5,000 unique seeds; identical physical rack and ordered bag replayed across all eight arms; rack-A mean 2.1182 versus 2.1 (within 0.04950); first-bag frequencies A=.2936, B=.1950, C=.5114 (all within preregistered five-SE bounds); maximum absolute lag-1 correlation .02113 versus .07072 limit. Existing 5,000-repetition adaptive interval coverage artifact passed at 100% joint coverage. M682 focused tests passed 5/5 and the implementation freeze was written with source/native/NWL23/leave-table digests. Reserved local seeds 6820201-6820240 in the ledger; collection has not started. Next: collect cohort once and freeze the first 12 eligible roots per split and top-eight actions before any exact or sampled values; development only, with heldout unopened unless the registered gate passes.


# M682 feasibility disposition and M683 route - 2026-11-16

M682 Tier 1 passed. Its 39 eligible local public roots yielded 19 development and 20 heldout candidates; the first 12 per split and top-eight actions were frozen. Development attempted five roots: 6820201 RESOURCE_CAP (60s exact oracle), 6820202 EXACT, 6820204 EXACT, 6820205 RESOURCE_CAP (60s exact oracle), and 6820206 RESOURCE_CAP (60s exact oracle). Each exact root completed all 20 LUCB/control repetitions; caps occurred before samples. Seven roots remained, so maximum completion was 9/12, below the preregistered 10/12 gate. Stopped at deterministic futility; no regret mean/bootstrap computed and no heldout values opened. The interrupted checkpoint is preserved; the continuation runner/freeze and combined partial results are separately hashed. Retire local seeds 6820201-6820240. Allocator hypothesis unadjudicated, no strength or production claim. The M682 family streak is 1. Three-family slate selects M683 Search structure: public-observation MCTS that shares action statistics across hidden worlds, starting with exact tiny-world parity and parent-enforced deadlines. See M682 disposition/slate.

# M683-M687: public-observation search exploration (2026-11-16)

M683 implemented public-observation MCTS that shares action statistics across hidden physical worlds, with per-determinization control. Ten focused Tier 1 tests passed; tiny exact physical-index and independent multiset oracles agreed. A timing-only fixture completed 512 simulations per arm in 5.44s and 5.39s. The one-shot 40-game local cohort yielded only two eligible public roots (one per split), so no action values were measured. M684 found rack-preservation generation 7/40 vs random 8/40. M685 fixed 100-game splits yielded 8 development / 17 heldout. M686 bounded ascending-seed quota sampling reached ten roots per split in 38 dev and 65 heldout games. M687 froze these roots/supports and found the exact physical-index reference completed on 7/10 development roots; three hit the parent 60s cap. All workers were reaped. The >=8/10 gate failed; heldout exact work was not opened and no exact values persisted. The MCTS hypothesis remains untested.

M687's three-family slate selects live compute-matched Macondo evaluation for public-information search, avoiding the infeasible exact-reference bottleneck. Active checkpoint: `session_checkpoints/2026-11-16-m687-exact-feasibility-checkpoint.md`. The next substantive Search experiment advances Search-family streak to 2; the following substantive route must use another family. No Macondo seeds, defaults, champion, or EX-182 changes.

# M688-M689 public search and action-support feasibility (2026-11-16)

M688's public-observation MCTS passed focused correctness but failed its six-state local runtime gate: median 1,124.1ms, p95/max 2,661.5ms, with two calls over 1,200ms and 1-10 simulations. Search-family streak reached two. The three-family slate routed to M689 root support. M689 native top-K equity support passed 24 value-parity checks on 12 fresh phase states; progressive widening and public-node invariants passed focused Tier1 retry (16/16). The original Tier1 failed because its test compared redundant move metadata; correction amendment and retry are preserved separately.

M689 local paired preflight on source seed 6890001 passed legality and top-K parity but missed treatment p95 (1,097.05ms vs <=1,000ms) and paired latency ratio (0.9763 vs <=0.70). Treatment completed median 17 simulations vs 11.5 control, but nearly equal total latency; no moves/rewards/scores persisted and no strength claim follows. A control call crossed 1,200ms; the harness applied an unregistered control-side deadline condition, noted in disposition, but two registered treatment criteria independently failed. Retire 6890001-6890040; no Macondo seeds used. Keep M689 opt-in and unpromoted. M690 slate selects Compute allocation / BAI root identification, distinct from M682's exact-oracle regime. Next: preregister fixed-budget comparison on fresh states, confirm cost isolation and confidence-bound assumptions, then Tier1 before any seed use. Checkpoint: `session_checkpoints/2026-11-16-m689-disposition-m690-route.md`.

M689 audit subsequently found the implementation freeze omitted the loaded native extension `.pyd`; the filesystem timestamp disagrees with the service clock, so execution-time binary identity cannot be established. Preserve the runtime results with this qualification; do not rerun under M689. M690 was preregistered as PSSH (two samples/action, eliminate to two, allocate remaining 16) versus UCB1, 24 rollout evaluations each, with disjoint 128-scenario/action reference values and fresh development/held-out roots. No M690 code/data/seeds yet; next implement deterministic Tier1 and resource/isolation checks, then hash the actual native binary and build provenance before any reservation. See M690 preregistration and checkpoint.

**M690 core progress correction:** Pure PSSH/UCB1 allocation schedules and a public-state two-decision rollout wrapper have now been implemented. Final focused run passed 5/5 tests for allocation budgets, PSSH stage counts, deterministic selection, hidden-world invariance, state conservation, and disjoint exploration/reference hash namespaces. This is partial Tier1 only; evaluator-level legality/pass/terminal/no-leakage and resource/freeze checks remain. No M690 seeds/outcome matrix used. Validation note: `experiments/M-690_allocator_core_validation.md`; next complete remaining correctness checks.


M697 disposition (2026-11-17): four collection attempts retired after one quota-overfill bug and three first-development-posterior hard-cap failures (2,999.47ms, 2,931.77ms, 2,965.74ms vs 2,000ms). All eight 500-seed frames are retired. Partial public observations, empty partial prediction files, and private rack/action labels are preserved in attempt0_retired and retry1/2/3_retired directories; labels were not opened or scored. Exact support contraction and native multi-temperature kernel passed deterministic parity fixtures; the latter had max probability delta 0, zero legal-count mismatches, and median ratio 0.537 against two single-temperature traversals. Seven focused tests pass. M697's predictive calibration hypothesis remains untested and is closed for this implementation route. Three-family slate selects M698 Search: audit current-agent pre-endgame strategy-fusion exposure on fresh legal low-bag roots with exact observation-consistent values. No champion/default/EX-182 or Macondo change.

M697 wording correction: the paired-action generator intentionally read source-rack labels to produce synthetic T4/T8 actions; those private labels were never supplied to the predictor or opened by the scorer, and no Brier score was computed. Earlier shorthand saying labels were not opened refers to prediction/scoring access only.

M698 route started (2026-11-17): post-M697 three-family slate selected Search structure. Preregistered exact information-set value audit compares guarded depth-1 6x4 with opt-in depth-2 6x4 actions under a shared Greedy response model. M698 requires >=6 dev/8 heldout low-bag roots, >=2 hidden worlds/legal actions, exact caps 250k expansions/60s/2GiB. Fresh local seed frames 6980201-6980500 / 6981001-6981300 are registered but unused. Next implement fixed-action exact action-value oracle, independent parity fixtures, public-only collector and full code/native/environment freeze; do not invoke seeds until all Tier1/freeze gates pass.

M698 disposition (2026-11-17): Tier 1 exact oracle parity passed 12/12 and both native 6x4 SearchAgent smoke arms returned legal actions. Development seeds 6980201-6980206 produced six completed public roots, 12 public candidates, and both frozen agent actions on the six complexity-ranked roots. The exact solver exceeded its 60s wall cap on the first selected root (70 hidden worlds, 398 legal plays) while grouping observation states; no exact value/regret/partial value was persisted. Heldout frame 6981001-6981300 was not invoked. Retire both M698 frames; hypothesis remains untested. Implementation corrections 01-03 and their freezes/tests are preserved. No strength/default/champion/EX-182 change. The post-disposition three-family slate selects M699 exact normalized-belief DAG reuse; M699 seed frames 6990201-6990500 / 6991001-6991300 registered but unused. Next implement exact full-state keys, normalized belief memoization and synthetic parity/collision tests, then freeze before seed use.

M699 disposition (2026-11-17): M699's exact normalized-belief DAG passed focused Tier 1 (15/15) and synthetic worker parity, but the uncached control exceeded 60s on the third selected development root; the six-root dev cohort did not complete and no per-action values were persisted. Heldout was never invoked. Retire M699 dev/heldout frames; the speed/quality hypothesis remains untested. The Search-family streak reached 2. The required three-family slate selects M700 broad root support. M700 preregistration is written; source/configuration and compute parity audit precedes any seed reservation. No Macondo strength evidence, default/champion/EX-182 change.

M700 disposition (2026-11-17): No external seeds were reserved or used. Initial unfilled equity4_score8 support produced 8-12 candidates and 16-24 full trials vs control 24. Fill-to-12 support matched 24 trial calls but cost 3.54x warmed aggregate wall. The attempted 6x16 control exceeded the 6s cap on a separate root (41/96 full, 8,068ms). Fixed-eight 8x3 treatment also cost 3.54x over five warmed roots vs 6x4, despite equal 24 full trials and legal actions. Initial Tier 1 attempt failed closed on the cap fixture; corrected focused retry passed 3/3 and cargo check passed. Full cargo tests compiled but were interrupted at a long pre-existing softmax test. Retire proposed 20296458-20296497 unused; next fresh seed remains 20296458. M700 competitive hypothesis untested; no default/champion/EX-182 change. M701 three-family slate selected cost-aware compute family; preregistered per-action cost predictability diagnostic on fresh local roots 7010201-7010220, no seeds used yet.


M701 pre-data checkpoint (2026-11-17): Focused native Tier 1 passed 4/4; cargo check passed. The freeze utility initially found a stale M700 slate filename (hyphen instead of underscore); corrected the source path, then froze implementation before seed use. Freeze SHA-256 `8f37ff32a85789aee95e0cb953c8909d55b08257a6cf1d5de27eb32d26c1ae94`, embedding Tier 1 artifact SHA-256 `0361f7e467c0b10b6819a7e6948d04e6b7fb66cab97b103734b4c25c3276181d` and tested native binary SHA-256 `7f1a50d2d0f91251c63b2440a79d97d8d95a35aecc67606215df9bd66f73169c`. Reserved local NWL23 RandomAgent seeds 7010201-7010220 for one-shot collection; none invoked yet. Next run `cd mitsake; $env:SCRABBLE_ENGINE='rust'; .venv/Scripts/python.exe scripts/m701_collect_costs.py` once. No retries/replacements.


M701 collection attempt 0 disposition and retry route (2026-11-17): Collector invoked seed 7010201, completed the root decision, then crashed because the Python candidate-ID formatter called `.upper()` on the already-normalized integer letter index. No row/cost data was saved and no outcomes were analyzed. Retire original frame 7010201-0220; remaining 19 seeds were never invoked. Added amendment 01 and fixed the formatter; added two focused tests. Retry Tier 1 passed 6/6 and cargo check passed. Retry freeze SHA-256 `cfebd52328dce6422e1d44efcfbe3a2dc512b47dedda4952771ac74a4f5f648a`, binding fresh frame 7010301-0320 and same native extension SHA-256 `7f1a50d2d0f91251c63b2440a79d97d8d95a35aecc67606215df9bd66f73169c`. Fresh frame reserved; not yet invoked. Run frozen collector once, then evaluate only under original preregistered gates.


M702 registration and pre-data gate (2026-11-17): Corrected M701 slate after auditing the registry; opponent-policy selection was withdrawn because M615/M649/M673/M695 had already explored related mechanisms. M702 now tests public-context specialist symbolic rankers versus one global GP ranker on fresh exact bag-empty endgames. External transfer inspected: Faldor et al. DCG-MAP-Elites (2023), descriptor-conditioned archive selection/distillation; robotics results are not Scrabble evidence, no code copied. Preregistration `M-702_context_specialized_symbolic_rankers_preregistration.md`; Tier 1 8/8 plus py_compile PASS, result SHA `a6bcc242c902cd7310c8580eba304a9c3c02993f87da4c1bb81ceb1f5594f4d3`; seed-free feature probe checked 20/20 legal opening actions, result SHA `3d8a66ce499ec4c3f99eee51d71cb9eb65074295d06fe7868256cb66ab796dc3`. Frozen pre-data implementation SHA `c5cb91c8a7b5ce7950d159433575b835d059896897e68d5b4a17aaa2f616df0a`. Reserved local frames 7020201-7020260 development and 7021001-7021060 heldout; no seeds invoked yet. Next run frozen collector once; if cohort floor fails, retire frames and do not expand.


M702 disposition (2026-11-17): One-shot fresh collection and exact labels completed. 51 development / 57 heldout groups; all context and eligibility floors passed. Tier1 8/8, feature probe PASS, 10 independent exact oracles, and full data/program/budget integrity audit PASS. 2,048 programs/model; global and contextual action-evaluation budgets exactly 4,145,152. Heldout global regret 1.474 vs hard-context 2.684; global-minus-contextual -1.211, 95% CI [-3.158,+0.193]. Small/large deltas +0.333/-1.622; large harm guard failed. No advancement/strength inference; retire both seed frames. Next slate selects a fresh-data partial-pooling symbolic correction (Evaluation family streak 2), after which the next experiment must switch family. See M702 disposition and post-disposition slate.


M703 preregistration and pre-data freeze (2026-11-17): Corrected M702 slate selects fixed 0.25 average-rank pooling of global and context GP selectors, compared on completely fresh data; no M702 positions/programs/labels are inputs. Registered fresh 160-game development and 160-game heldout frames. External source Dwork et al., WWW 2001, rank aggregation methods, recorded in prereg amendment 01; transfer is rank fusion only, not Scrabble evidence or copied code. Initial Tier 1 failed only because a fixture expected index 2 while computed blend correctly chose index 1; preserved fail, amended test expectation before data use. Retry1 Tier 1 10/10 and py_compile pass; freeze SHA-256 `1874b57043e8aeea276295321ab0d7f152ebc257f68767f6bd4035567d637a32`. Reserved 7030201-7030360 dev and 7031001-7031160 heldout; none invoked yet. Next run frozen collector once. This makes Evaluation streak 2; next new substantive hypothesis after M703 must differ.


M703 disposition and next route (2026-11-17): Full fresh-data partial-pooling study completed. 143 development / 134 heldout groups, 33/110 and 32/102 small/large; Tier1 retry1 10/10, 10 independent exact roots, integrity audit pass, exact candidate-action budget 16,087,040 each. Global/hard/pool regret 1.537/1.604/1.388; global-minus-pooled +0.149, bootstrap CI [0,+0.448], below +0.25 and lower-bound>0 gates. Retire all 7030201-7030360 and 7031001-7031160. No heldout tuning, production, strength, default/champion/EX-182 inference. After M702/M703 Evaluation streak=2, policy requires a different next family. Corrected slate selects M704 Data/opponent characterization: separate profile models following M632 predictive signal and qualified M696 profile divergence. Next: audit harness/model methods, preregister fresh balanced profile development/heldout data, then freeze and validate fresh Macondo seeds beginning at 20296458. No seeds reserved yet.


M704 pre-data implementation and reservation (2026-11-17): Preregistered profile-conditioned phase temperatures as an action-prediction study in the Data/opponent-characterization family (streak 1), with the M632 scorer and fresh HASTY/SIMMING development and conditional confirmation blocks. Tier1 initial run executed eight focused tests successfully but validator incorrectly expected six; preserved the FAIL artifact and recorded correction amendment 01 before seed use. Retry1 passed 8/8, Python compilation, EX043 CLI help, native exports and the exact venv check. Freeze `e88f0a619740fe0c0887149ed7076045b191b0fbd4c0927a75c287fcbd51ec4c`; external Macondo/Macondo-CGP/ONNX/NWL23 and local lexicon/native/runtime hashes are pinned. Validated and reserved development HASTY 20296458-20296477 / SIMMING 20296478-20296497, and conditional confirmation HASTY 20296498-20296517 / SIMMING 20296518-20296537. No seeds invoked yet. Next run the frozen development collector exactly once; on success run the frozen scorer, and invoke confirmation only if coverage and profile-map separation gates pass. Prediction study only; no strength/default/champion/EX-182 claim.


M704 disposition and M705 route (2026-11-17): M704's 20,000-replicate stratified game bootstrap primary profile-specific-minus-shared action log-likelihood gain was +0.377082 nats/eligible play, 95% CI [+0.289843,+0.464696], passing +0.02/lower-bound gates. HASTY +0.717444 (profile CI [+0.643191,+0.783414]); SIMMING +0.036721 ([-0.117312,+0.193263]); both passed the -0.02 point-estimate guard. HASTY map T2/T2, SIMMING T6/T6, shared T4/T4. All four blocks had 20 complete games/profile, 10/10 seat balance, 0 rack leaks, and 228/227 development and 235/230 confirmation legal plays replayed; each stage was about 1,000s. Prediction only, no strength inference. Preserve Tier1 count failure and retry1; preserve prelaunch freeze-schema refusal and invalid freeze SHA `ca011800564afac9014af566b4e7d3e1934561cd7a1b1591fa94543c43dba419`; correction amendment 02 plus Tier1 retry2 9/9, superseding freeze `50fffff9b89164b9e562bf2ffa4302f93d8c60b6acd6cc24a96c79dfd7848b45`. Retire all seeds 20296458-20296537. Post-disposition slate compares Belief, Compute allocation, and Search structure; select M705 profile-conditioned rack posterior, primary Belief family streak 1. M705 preregistered fresh 40 games/profile, full terminal games, first eligible state per phase/game, three paired arms (frozen profile maps, shared T4/T4, existing T6/T3), 64 particles/500ms, proper rack-composition Brier. Fresh frames start at 20296538 but remain unreserved until implementation/Tier1/freeze. Next: audit M638 predictor/selector and current update_rack_posterior semantics; then implement/freeze M705 without opening M704 confirmation outcomes for scoring or tuning.


M705 preregistration, Tier1 and seed reservation (2026-11-17): Post-M704 three-family slate selected Belief-family profile-conditioned action-likelihood rack posterior, using frozen development-selected M704 maps (HASTY T2/T2, SIMMING T6/T6) versus shared T4/T4 and existing exact T6/T3 phase schedule. Fresh 40 complete games/profile; select first eligible public state per phase/game; matched 64-particle, batch-64, 500ms posterior calls; proper normalized rack-composition Brier. External mechanisms reviewed from Richards-Amir IJCAI 2007, Sch?fer et al. IJCAI 2009 and Southey et al. UAI 2005; no code copied. Tier1 first failed on an invalid mixed-rack-size fixture; retry1 passed. Retry4 detected a compile error in the freeze writer; retry5 passed 9/9, Python compile, EX043 CLI, native exports and no-data check. Amendments 01-06 and failures preserved. First M705 freeze was stale after final seat-validation additions; archived file SHA `e0affa830b2970b766dcb518d25095872ca1c9a60ff2746d45ad8b41becad32e`. Final freeze SHA `3df11868e28158e6acc34b6caaf34ee395efcfd5b1ad525c11e7fd4f515b7660`, 39 source hashes and 7 binary hashes, pins M704 selected map digest `044768d7ed00559e5ec48f5e2d2fb154641d5133fe843e6383f623f53db14177`. Reserved and validated HASTY 20296538-20296577 / SIMMING 20296578-20296617; no seeds invoked yet. Next run frozen full-game collector once, replay public records and make label-blind paired predictions, freeze them, and only then open rack labels for one-shot scoring. No strength inference.


M705 disposition (2026-11-17): All 40 terminal games/profile and 125 label-blind states passed replay, tile/rack, seat, profile, and phase-support checks. Frozen profile-map minus shared-map rack Brier was -0.0000127864 (stratified game-cluster 95% CI [-0.0000533556,+0.0000267773]): advancement upper-bound gate missed; because upper >0, overall result is inconclusive, not evidence against. HASTY +0.00003611; SIMMING -0.00006168 with profile CI excluding zero. Equal-profile treatment was +0.00012509 worse than uniform, failing the guard. Within-cap fractions .925/.841. Action-likelihood prediction improvement did not transfer uniformly to rack posterior quality. No tuning or strength inference. Retire 20296538-20296617; next fresh Macondo seed 20296618. Belief family streak=1. The three-family slate selects M706 Opponent action/reply: test frozen M704 profile maps as depth-2 sampled reply policies under matched clocks on fresh games; M705 labels remain closed to tuning. See M705 disposition and slate.


M706 disposition (2026-11-17): The profile-conditioned depth-2 reply policy did not reach Macondo collection. Its local diagnostic recorded 33/80 full SearchAgent calls over 1,200ms (41.25%), including 7/20 max-score controls; the absolute wall gate fails across arms. Tier2 was also run before the probability-oracle portion of Tier1 was complete, so classify runtime as exploratory, not a registered confirmation. Post-run focused tests passed 13/13 Python and 1/1 Rust, but this does not repair stage order. Strategic hypothesis untested; no strength inference. Retire local seeds 7060201-7060220. Proposed external seeds 20296618-20296677 were not reserved or invoked; next remains 20296618. Opponent-family streak=1. Three-family slate selects M707 Belief: fixed equal-game score-weighted mixture over M704 development temperature maps for fresh rack-composition prediction. M705 labels/outcomes cannot be used for fitting or tuning. No production/default/champion/EX-182 change. See M706 disposition and slate.


M707 disposition (2026-11-17): Corrected Tier1 passed, but the one permitted local runtime retry failed the 500ms/fallback gate: HASTY 4/10 within cap and 0.60 fallback; SIMMING 2/10 and 0.80 fallback. All 20 transitions were high-bag, so low-phase runtime is unmeasured. Retire local frames 7070201-7070220 and 7070301-7070320. No Macondo seeds, data, or labels were used; next fresh Macondo seed remains 20296618. Prediction is unadjudicated, not a strength result. The M707 slate selected M708 posterior-TV-bounded adaptive mixture; preregistration is recorded and Tier1 implementation is next. Belief streak=2 after M708; the following new hypothesis must be in another family. No default/champion/EX-182 change.


M708 disposition (2026-11-17): randomized posterior-TV property tests passed; final Tier2 exact oracle covered all 20 adaptive posteriors (max actual TV 0.000981, max bound 0.072935), with normalization/public support intact. Runtime gates failed: high-bag 0/10 within 500ms, adaptive times 1.6-19.7s; low-bag 10/10 within cap, but SIMMING low stopped within three components only 1/5. The per-temperature native calls repeated full rack traversal. Retire local frames 7080201-20, 0301-20, 0401-20 (nine partial rows excluded), and 0501-20 after completed failed Tier2. No Macondo data/labels; next fresh seed 20296618. No predictive/strength claim. Belief streak=2. Three-family slate selected M709 Search structure: one-reply public-information root ranking on fresh tiny-bag states, materially narrower than M681 full two-own-decision search. No production/default/champion/EX-182 change.


M709 preregistration (2026-11-17): Selected from M708 three-family slate in Search structure/endgame solving after Belief streak=2. Tests a one-reply public-information root action shared across all hidden rack worlds, scoring exact expected opponent best immediate reply, against the static-equity root choice. Tiny-bag local diagnostic only, not strength. Fresh seeds 7090201-7090240 remain unreserved until Tier1 and source freeze pass. Exact multiset rack-world helper/ranker and four focused tests pass; native legal action/reply integration and physical-index fixture oracle are still required. No M675/M681 outcomes reused; no Macondo data.

M709 Tier1 update (2026-11-17): Added the native legal root/reply adapter and a tiny synthetic public-view check. `pytest tests/test_m709_one_reply.py -q` passes 5/5; it checks multiset rack probabilities against physical-index combinations, expected reply values, and Python/native legal move-set parity for roots and replies. This is not the full independent cohort oracle or transition/source freeze. Keep 7090201-7090240 unreserved.

## M713 — pilot covariance-gated world sampling (2026-11-17)

- Frozen retry2 before seed use: `fa6dc74470376343955bb8991bb4f41eac6e6d2775eb5c2724a99d71ec50219d`; Tier1 focused tests 4/4; both adaptive covariance branches and all exact call budgets passed synthetic method-schedule checks; real native parity/repeatability/inventory smoke passed.
- Development quota: 20 roots / 144 source games; heldout quota: 20 / 208. Development output was integrity-analyzed and frozen before heldout collection. Corrected checker verifies deterministic RNG IDs; all 40 roots passed exact counts and checks.
- Heldout primary adaptive-minus-paired regret 0.0 [0.0,0.0], 20/20 shared branch. No advancement/evidence-against conclusion; no strength inference. See `experiments/M-713_disposition.md` and source/result amendments.
- Local seed frames retired; Macondo next fresh seed remains 20296628 after M712's consumed 20296618-27. Next: three-family slate.

## M714 — counterfactual value distillation (2026-11-17)

- M714 preregistered in Evaluation/value family after M713 Compute; external/source audit and three-family M713 slate were completed. Frozen local NWL23 Random-vs-Greedy frames: dev 7140201-7140500, holdout 7141001-7141300. Pre-data freeze SHA-256 `223d053e2f2171c5e9a810527fc7fc04a30d0c2245abe8fa5237fd83668e7e13`; Tier1 7/7; focused pytest 2/2; py_compile pass.
- Development cohort 40 roots/192 games, 288 native calls/root; value run completed in 186.01s. Development model frozen before holdout with 480 action rows, descriptive RMSE 7.6222 and MAE 5.9521; heldout-access flag false.
- Heldout cohort 20 roots/72 games, 1,536 native calls/root; value run completed in 514.01s. Integrity passed, including unique/disjoint RNG streams and model/result linkage after a pre-analysis digest correction. Primary model-minus-equity regret +0.5728 (root bootstrap 95% [0,+1.2911]); oracle matches 65% vs 75%; inference p95 0.286ms. Both advancement and evidence-against gates missed: inconclusive, no strength claim.
- Integrity amendment `M-714_pre_analysis_integrity_amendment.json` preserves old/new analyzer hashes and confirms criteria unchanged and outcomes not inspected before repair. Analysis provenance and full disposition recorded. Retire used and unused M714 frames; Macondo next remains 20296628.
- Three-family slate selects M715 Data/opponent characterization: transfer the frozen M714 model to fresh current-SearchAgent roots without refitting. Preregister first; don't tune using M714 results. See `M-714_post_disposition_three_family_slate.md`.

## M715 — frozen value-model target transfer (2026-11-17)

- M715 was preregistered in Data/opponent-characterization after the M714 Evaluation diagnostic. External audit covered contextual distribution shift and regret-focused learning. Pre-seed Tier1 attempt 1 used a 173-legal opening/midgame fixture outside the original 12-40 eligibility range; attempt 2 found no eligible root across 20 seed-free fixtures. Amendment 01 widened only target legal-count eligibility to 12-300 before reserved seed use, explicitly adding move-count shift to the target domain. Corrected Tier1 passed on a legal-count-173 SearchAgent root (0.0855s decision), with 2/2 focused feature/model tests and compilation passing.
- Freeze `1143be51aa4d4533b6ee110f6d50a895c1382bbc523816c87d6e408c6c48ce41`; reserved 7150201-7150500. Frozen collector yielded 20 public roots from 23 games; cohort hash `2c4dfacd625c811683ca689ea030bc03d34c828d79e51107d0f95b1daa2a0a6c`.
- One-shot scorer completed all 1,536 native reference calls on root 1 (seed7150201, ply14), then raised `KeyError: search_seat` during result-row construction. No durable results/analysis exist; first-root model/equity comparison was computed in memory and lost, and not inspected for any decision. M715 preregistered hard-failure rule bars retry/continuation. Hypothesis remains unadjudicated, not a result against the model. Retire source seeds 7150201-7150223 used; 7150224-7150500 unused/retired. No Macondo seeds.
- M715 disposition and three-family slate recorded. M716 selected a different representation mechanism: eight fixed context-by-action feature products, fit only on M714 development rows, then fresh heldout Random-vs-Greedy roots. The additive model's root-only features cancel from within-root action rankings, so this tests whether modest interactions add state-dependent move ordering. M716 preregistered; implementation/Tier1/freeze still required before any seeds.
## M716/M717 continuation (2026-11-17)

- M716 completed under freeze `69a987ae5d4ffdc86ecae68905fc82f6011726da202b7bcf4f878c5a87a96d95`: 20 fresh roots, 30,720 native reference calls, result hash `a25b1ff7a0def9f632ebee2c35bfb3c427594af524b6875c89a986db349ccf83`. Integrity passed. Contextual-minus-equity regret -0.7476/root (95% root bootstrap [-2.3784,+0.6687]); contextual-minus-additive -0.0749 ([-0.2155,0]); inference p95 0.559ms. Both preregistered primary gates missed. Disposition is inconclusive; no competitive strength or promotion claim.
- M716 execution retained an empty first-attempt row stream after global Python loaded a stale native extension; no calls completed and no results were examined. A pre-result runner correction is cryptographically linked to the original freeze and cohort. The correct `.venv` run completed all roots. Full trace and reproduction in `experiments/M-716_disposition.md`.
- The M716 three-family slate selects M717 Compute allocation. External source audit: Hwang & Park, Box Thirding (ICML 2026), paper pseudocode is an anytime lift/shift/discard procedure for data-poor best-arm identification; per-arm independent rewards are a key transfer assumption. M717 uses N=64, T=32, independent arm streams, and a disjoint reference; it does not claim the paper's guarantee transfers.
- M717 independent implementation passed 5 focused tests; Tier1 native/Python top-64 parity passed on a fresh 380-legal-play fixture. Full seed-free workload of 2,144 native calls completed in 68.72s on an 857-legal-play root, below the 180s cap. Freeze SHA-256 `5433d728437e5d920749345d910584f72ac8c9f4ab80d0e01bb7a421813c2e41` binds 29 inputs and native binary `119d3f0f873db3d3ca53d4ddbc492d63c293a4cc6040dc3835630d34a4966e20`. Fresh local source seeds 7170201-7170500 are reserved in `M-717_seed_reservation.json`; next action is one-shot collection, then integrity inspection before any scoring.
## M717 disposition and M718 selection (2026-11-17)

- M717's 20-root cohort and all 42,880 calls completed under freeze `5433d728437e5d920749345d910584f72ac8c9f4ab80d0e01bb7a421813c2e41`. Result integrity and all call budgets passed. Primary B3-minus-equity-top32 independent-uniform regret was +4.270/root (root bootstrap 95% [-1.059,+10.694]); secondary B3-minus-paired-uniform +3.629 ([-1.015,+8.401]). Both frozen gates missed; classify inconclusive. B3 averaged 20 unique actions and 12 repeats; static equity-top1 mean regret 1.884, oracle match 55%. Runtime p95 58.49s/root. No strength inference.
- Fresh cohort SHA-256 `67c16fb4da8d0d6f4351f2b67f91238633e67c5284a5bd7488e59e198c7be237`, seeds 7170201-7170220. Retire used 7170201-7170220 and unused 7170221-7170500. No Macondo seeds, default/champion changes, or EX-182 promotion.
- Interpretation: B3's uniform arm introduction and repeat allocation displaced a strong heuristic prior in this fixed top-64/depth-2 setting; intervals remain wide. Do not retune on these roots. This finding does not establish B3 is generally weak. Disposition and exact reproduction commands are in `experiments/M-717_disposition.md`.
- M717's new three-family slate selects M718 Search structure: bounded delayed-resolution subgame search inspired by EPIMC. External source: Arjonilla, Saffidine & Cazenave (2024), `https://arxiv.org/abs/2408.02380`, v1. Their mechanism samples determinizations, delays perfect-information leaf evaluation to a fixed depth, merges an explicit public/information-state subgame, then resolves it with an imperfect-information algorithm. Their five-game OpenSpiel evaluation does not imply Scrabble gains. M683/M694 remain untested from cohort failures; M687 exact oracle exceeded caps, so M718 starts with exact tiny fixtures and a bounded seed-free Scrabble feasibility test.

## M718 disposition and M719 selection (2026-11-17)

- M718 Tier 1 passed 5/5 focused tests and the deterministic report: two-world shared-information value 0/PLAY, while the PIMC control yields -0.6/SAFE; full-game observation keys merge hidden worlds at root and separate the opponent's own rack. Artifact SHA `0c85c2d59a6e1a86117b78bdf2df588d098ff4e213883d1f2ccdbbc0021b9621`.
- M718 fixed-seed seed-free Scrabble feasibility probe was killed by its parent at the preregistered 6,000ms cap before producing a worker report. No numerical values were persisted and no replacement/expanded run was made. This closes adapter feasibility as failed; the exact-game mechanism remains supported, not falsified. Retire fixture seed 7180001. No Macondo seeds or strength inference.
- The three-family slate selected M719 pairwise decision ranking (Evaluation family). Mandi et al., ICML 2022/PMLR 162, transfer pairwise ranking loss over feasible solutions; original results are on combinatorial optimization benchmarks. Schutte et al., IJCAI 2024, motivate caution against empirical-regret overfit. No source code was copied. See M718 disposition and slate for perspectives and transfer limits.
- M719 preregistered 40 M714 development-only training roots and a fresh 20-root/12-action/128-world heldout diagnostic. Pairwise model freeze SHA `864b87991c938241807b07d3bd42629c380ca930e968ad7c4ab5e3595d677d35`; focused tests 4/4 and Tier 1 PASS SHA `bff249d6babadec31bec23475cc7ebd055b7672f3bbba4cfec57f295a5fd880b`. No heldout values accessed and no new seeds reserved.
- Next: implement the seed-free M719 eligible-root native runtime probe, then hash/freeze all treatment, reference runner, lexicon, environment, and loaded native binary before use of 7190201-7190500. No default/champion/EX-182 change.

## M719 disposition and M720 selection (2026-11-17)

- M719 pairwise model freeze from M714 development only: 40 roots/480 actions, source result/cohort integrity verified, heldout access false. Model SHA `864b87991c938241807b07d3bd42629c380ca930e968ad7c4ab5e3595d677d35`; Tier 1 PASS `bff249d6babadec31bec23475cc7ebd055b7672f3bbba4cfec57f295a5fd880b`; focused tests 4/4.
- The fixed seed-free fixture 7190001 had no eligible 12-40 legal-action root at turns 8-40. The registered fixture stop rule retired it before native reference calls; no seed replacement, target cohort, outcome, or source reservation. Pairwise-ranker strength/value hypothesis remains unadjudicated, not falsified. Full disposition in `experiments/M-719_disposition.md`.
- M719's three-family slate selects M720 Root candidate support: fixed 12 actions, four top-equity anchors plus eight best-equity representatives from distinct behavior cells. M669's bag-empty QD finding is only a stepping stone; M720 needs a new broad-bag descriptor freeze and fresh equal-call references. Next: preregister descriptors, fixture policy, and runtime gates before implementation/data.

## M720 preregistration (2026-11-17)

- M720 preregistration completed before implementation/data. Transfer: MAP-Elites cellwise quality-diversity selection to fixed legal-move supports; primary family Root candidate generation/action support, streak 1. No external code copied.
- Treatment: 4 frozen equity anchors plus up to 8 best-equity representatives from distinct cells in a 3x3 grid: newly exposed premium count (0/1/2+) × rack-leave value (<0/[0,5)/>=5); stable equity-order fallback fills to 12. Control equity-top12. Reference is the union of supports on 128 common hidden-rack worlds, equal calls per action.
- Seed-free fixture pool 7200001-7200100, first eligible public root only; stop if none. Runtime hard cap 180s/root and 512MiB parent-monitored RSS. If that gate passes, freeze all inputs before considering fresh target frame 7200201-7200500. No M669/M714-heldout/M716-M719 outcome tuning.
- Next implementation tasks: descriptor boundary tests, deterministic unique support/parity and real-state legality checks; then one-shot fixture/runtime probe. Preregistration path `experiments/M-720_behavior_cell_support_preregistration.md`.

## M720 disposition and M721 selection (2026-11-17)

- M720 seed-free fixture 7200004 (turn 14, 26 legal actions) passed full Python/native move-order parity and 1,536-call runtime at 22.10s, 11.3MiB RSS. Treatment/control support overlap was 12/12 on this fixture; no values persisted. Freeze SHA `d68f5bef66b03d5c48283714afa51bab0333da3f24fb663d2916ac2c41843cf1`; native SHA `119d3f0f873db3d3ca53d4ddbc492d63c293a4cc6040dc3835630d34a4966e20`.
- Source cohort: 20 roots from 87 games, through seed 7200287; cohort SHA `937ae5e2ea0aca67437adc5676226435d5d03fd99355682876986e4e4109a2f6`. Results: 31,104 common-world native calls; integrity PASS; result SHA `3665ae1cdff766160d434e8b3483d04ab0674c5367f87acf02f0bfde537ac4ed`. Treatment-minus-equity-top12 regret 0.000/root, root-bootstrap 95% [0,0]; both arms selected the union best on all roots. Treatment support differed on 14/20, overlap 11.85/12, and mean cell-stage new elites 1.15/root. Advancement/evidence-against gates both missed, so inconclusive. Retire used 7200201-7200287 and unused 7200288-7200500; no strength claim.
- M720 three-family slate selects M721 Data/opponent-characterization transfer: frozen M719 pairwise ranker without refit on fresh current-SearchAgent roots, compared against equity and frozen M714 ridge. This differs from M715's absolute-value model; M715 stopped at a result-serialization failure. New preregistration freezes fresh seed-free fixture pool 7210001-7210020 and target frame 7210201-7210500. No source seeds reserved.
- Next: implement M721 Tier1, collector, serialization schema prevalidation, then the one-shot seed-free 1,536-call runtime probe. No M720 values tune the new model; no production/default/champion/EX-182 changes.

## M722 disposition and M723 selection (2026-11-17)

- M722 call arithmetic amendment 01 corrected total work to 9,856 calls/root (4,800 each discovery arm + 256 validation). No compute or decision criteria changed. Focused helper tests passed 10/10; seed-free root 7220001 passed full runtime/integrity in 146.47s with 191 legal actions; 49 inputs froze under `f1a70c6d965610b529a82ad5e4ac06a78fa0a017b2f33ddac3e46401356c7090`.
- Target cohort captured 20 public roots in 22 games, SHA `848230d42d0b31abd139ee4325674e522fc0024f24c21bfa8c8913feb3360d0e`. The first one-shot scorer root (7220201, turn 14, 138 legal actions) failed the combined Python/native full-list/order/top-12 parity assertion before any native depth-2 value calls. Target rows are empty; no choices or value estimates were persisted. This is an implementation/integrity failure, not an algorithm result. Retire used source seeds 7220201-7220222 and unused reserved 7220223-7220500; do not retry.
- Independent M722 perspectives selected M723: fresh-seed continuation of the same all-legal screen hypothesis, using canonical Rust full-list order and separate Python/native legal-set and top-12-prefix checks. Four focused canonical parity tests pass. The M723 target frame 7230201-7230500 remains unreserved. Search family streak=2; after M723 route a different primary family. No strength/default/champion/EX-182 changes.
- Next: implement M723 collector, pre-call result schema, scorer, analyzer and Tier1; run the full 9,856-call seed-free fixture within 180s; freeze all sources/native/config before seed reservation.

## M721 disposition and M722 selection (2026-11-17)

- M721 Tier1 validated frozen M719/M714 provenance and the complete result schema before native calls. Seed-free fixture 7210001 was eligible (turn 16, 225 legal actions); 1,536-call runtime was 21.659s, Python/native top-12 parity passed, no values persisted. Freeze SHA `c166831da3e257aa1edc66553ea4aa9628ecc1a5093377371f6701b28de4ed70`, native SHA `119d3f0f873db3d3ca53d4ddbc492d63c293a4cc6040dc3835630d34a4966e20`.
- The fresh SearchAgent cohort captured 20 roots in 30 games, SHA `effeb1194cd0327d6a9dcdae7684e6cade9cea721fb0d82aa845e8dbe9006475`; 30,720 native calls completed in 555.16s. Integrity passed. Pairwise-minus-equity regret +0.765/root (95% root bootstrap [-0.088,+1.824]); pairwise-minus-ridge +0.093 ([-0.273,+0.504]); disposition INCONCLUSIVE. Retire used 7210201-7210230 and unused 7210231-7210500. No strength inference.
- Independent perspectives in M721's three-family slate identified candidate pruning as an untested structural assumption. M722 is preregistered: broad all-legal screening gets the same 4,800 discovery calls as the top-12 equity arm, then each selected action is evaluated on 128 independent common worlds. External notes include official Macondo search docs/changelog; no code copied.
- Next: implement M722 legality/parity/call-accounting tests and pre-call result schema, collect a seed-free SearchAgent fixture, and run one full-root parent-monitored runtime before freezing or reserving 7220201-7220500. No default/champion/EX-182 changes.


**2026-11-17 M728 disposition:** Tier1/Tier2/freeze passed, but the first target panel failed during game 29 after 28 HASTY max-score games; Macondo returned nonzero with empty captured output, no panel JSON was written, and the runner manifest remained stale. Partial spreads quarantined; HASTY 20296758-20296787 and unused SIMMING 20296788-20296817 retired, with no replacements or strength inference. M728 formally disposed as incomplete. Three-family slate selects M729 shared public-information search (Search structure/endgame, streak 1); preregister tiny exact hidden-rack counterexample first. See `experiments/M-728_disposition.md`, `M-728_post_disposition_three_family_slate.md`, and `session_checkpoints/2026-11-17-m728-incomplete-m729-checkpoint.md`.

**2026-11-17 M728 repair follow-up:** M729 provisional Search candidate withdrawn: it repeats M688 shared public-information MCTS, which passed correctness but failed runtime. Macondo client now preserves exit code/command/cwd/output tails; a generic atomic supervisor prototype persists heartbeat and terminal state and marks stale dead workers interrupted. Fake-child success, empty-output failure, timeout, and stale-worker checks pass; combined focused tests 21/21 and py_compile pass. No Macondo or seed data used. Supervisor integration/freeze in a generic fake-panel runner remains pending; then create a fresh three-family substantive slate. See `experiments/M-728_failure_diagnostics_repair.md` and `session_checkpoints/2026-11-17-m728-incomplete-m729-checkpoint.md`.

**2026-11-17 research continuation:** Integrated the atomic supervisor into `scripts/research_panel_runner.py`; frozen client/supervisor/runner/test bundle at `M-728_failure_repair_freeze.json`. Focused verification: 22/22 tests and py_compile; children were fake local Python processes, no Macondo or seeds. M729 is selected after a fresh three-family slate: joint posterior over hidden rack and opponent policy profile. M704/M705 heterogeneity motivates the mechanism; preregister exact tiny-world parity and a strict warmed runtime gate. See `experiments/M-728_post_repair_three-family_slate.md` and M728 repair note.

**2026-11-17 slate audit correction:** M729 joint rack/policy was withdrawn after M697 audit: the same posterior mechanism failed the 2,000ms warmed gate on three retries (2,999.47/2,931.77/2,965.74ms). M729 Search was withdrawn because it duplicates M688. Fresh M729 slate selects an independent fresh-seed reproduction of M728's unanswered reply-policy hypothesis under the diversity exception; preserve criteria and exclude all M728 data/seeds. See `experiments/M-729_post_repair_three-family_slate.md` and the updated current route.

**2026-11-17 M729 preregistered:** Following the source-overlap audit (M688 and M697 duplicates withdrawn), the new slate selects a fresh independent reproduction of M728's untested profile-conditioned reply policy. The same-family exception is recorded before implementation: M728 failed before any treatment arm, produced no panel JSON, and yields no algorithm data to tune. M729 preserves every M728 config, threshold, analysis method, and PCG64 bootstrap seed; it uses new seeds only after freeze/reservation. Next build the supervisor-backed one-shot collector and fresh Tier 2 roots. See `experiments/M-729_profile_reply_policy_preregistration.md` and `M-729_post_repair_three-family_slate.md`.


**2026-11-17 M729 Tier 2 and collection launch:** Tier 1 passed 40 focused tests, compile, and CLI checks. Fresh Tier 2 fixture passed 80/80 legality, 0/80 over the 6,000ms cap, and all throughput gates (median ratios 1.0). Source freeze `87957eda2cd5c7c5aa30e3cfa7ae5ea6a439152d61074ab812bb042195dee220`; fresh seed reservation `550cbbd2c9f77d2ed427740570498cde863b9cd01edc437d0b1e8fbcec179207`. Collector's first invocation failed before manifest/child launch due canonical-vs-byte freeze hash mismatch; append-only implementation/reservation amendments corrected and tested it without consuming seeds. One-shot collector subsequently launched. At checkpoint, HASTY max-score 30/30 complete and shared-T4 running; see `session_checkpoints/2026-11-17-m729-tier2-collection-active-checkpoint.md`. Frozen analysis script is prepared, with a disclosure amendment documenting first-control log visibility. No strength inference or promotion yet.


**2026-11-17 M729 incomplete:** The 7,200s one-shot collector aborted after 2,082.4s when Windows returned WinError 5 on `os.replace` during an outer-manifest heartbeat. Three HASTY panels completed 30 games; the fourth HASTY arm stopped with 16 logged games and no panel JSON; the SIMMING block did not launch. Collector and worker PIDs were absent at reconciliation. All reserved M729 ranges were retired; no retry, replacement, or paired analysis. The event is infrastructure-only; exact access-denial cause unknown. See `experiments/M-729_disposition.md`, `M-729_collection_infrastructure_diagnosis.md`, `M-729_interruption_reconciliation.json`, `M-729_seed_retirement.json`, and `session_checkpoints/2026-11-17-m729-incomplete-next-slate-checkpoint.md`. The hypothesis remains untested. M729 external transfer audit is saved; next substantive family must differ from Opponent action/reply.


**M729 file-lock cause isolated (2026-11-17):** A local two-second concurrency probe reproduced WinError 5: 767/1,823 `os.replace` attempts failed while a PowerShell reader held `FileShare.Read`; 0/1,783 failed when the reader shared `FileShare.Delete`. The agent had polled the active collection manifest with PowerShell `Get-Content`, so monitoring likely collided with the heartbeat. Exact handle overlap was not captured; attribution is likely, not proven. See `experiments/M-729_collection_infrastructure_diagnosis_amendment01.md`. All M729 seeds remain retired and no strength analysis ran. Future live monitoring must use delete-sharing reads or worker sidecars, with bounded retry/fault-injection before new long panels.


**M729 diagnosis correction (2026-11-17):** The earlier reported 0/1,783 failures for a delete-sharing reader was invalid because the PowerShell enum expression failed to open the reader. Archived probe `mitsake/scripts/research_fileio_race_probe.py` verifies actual opens: no-reader 0/1,775 errors; restrictive reader 773/1,673; delete-sharing reader 904/1,643. Concurrent manifest readers strongly reproduce WinError 5; delete-sharing did not protect this replace protocol. No live-manifest reads is the verified operating rule; bounded retry is supplemental. See `experiments/M-729_collection_infrastructure_diagnosis_amendment02.md`; amendment 01 is preserved but superseded on this point. No M729 outcomes were analyzed or changed.


**2026-11-17 M730 fixture gate / M731 route:** The frozen M730 seed-free fixture completed 20 local Greedy-vs-Random games but captured only 2 eligible roots vs the registered minimum of 5. Tier1 passed 6 focused symbolic-ranker tests, py_compile, and both CLI help checks. No native value call, label, GP/QD run, or target data access occurred. Retire local seeds 7300001-7300021; proposed M730 target ranges remain unreserved. Result is cohort infeasibility; symbolic transfer hypothesis unadjudicated. Correct M729 race rule remains: never inspect a live replace-on-write manifest. Three-family slate selects M731 Search structure/endgame. Next preregister bounded legal-state fixture and independent oracle, then synthetic two-world parity; no M675/M718 state/value reuse. Checkpoint: `session_checkpoints/2026-11-17-m730-fixture-infeasible-m731-selected.md`.


**2026-11-17 M731 fixture gate / M732 route:** M731 Tier1 passed 4 focused tests, compilation, CLI checks; source freeze `e26816ecdaeb2ec1b82b44a7b8ceb4caa9320c3b9e37cf4a753cf41e147046c9`. Its 20-game local fixture yielded only 2/3 eligible bag-one roots, so no value scoring or oracle ran. Retire fixture seeds 7310001-7310020; target frames 73101001-73102200 remain unused. Three-family slate selects M732 fresh Macondo HASTY/SIMMING competitive reproduction of M729's frozen profile reply policy. First audit frozen config/analysis and current seed ledger, then preregister safe no-live-manifest-read collection; use only fresh seeds and preserve all original criteria. No M729 logs/outcomes/seeds reuse. Checkpoint: `session_checkpoints/2026-11-17-m731-infeasible-m732-selected.md`.

## 2026-11-19 ? M732 preregistered and frozen, target data pending
Read the active research diversity policy and audited M729 frozen panel/analysis conditions, retired seeds, Macondo pin, and concurrent manifest-reader failure. M732 preregistered a fresh competitive reproduction in the Opponent action/reply family (streak 1). Tier1: 33 focused checks passed; analysis-alignment amendment adds tests, bringing the focused suite to 38 passed. Tier2: 20-root x four-arm local fixture, 80/80 legal, zero decision-cap overruns, throughput ratios 1.0, 154.932s. Freeze `cf38b34f?43681`, fresh reservation `1433b94e?25f6b`; analysis freeze amendment `747b8709?9d660a` accepts 29/30 common seeds and enforces throughput. No target games launched. Next validate every frozen input and reservation before one-shot collection; do not read live worker state or panel logs.


**2026-11-19 M732 terminal disposition and source diagnosis:** Collection stopped INCOMPLETE after five arms; the SIMMING/shared-T4 helper timed out and panicked, and remaining arms did not run. All target seeds retired. No individual scores/spreads or contrasts were inspected; five completed panel files remain quarantined. Official Macondo v0.13.9 source confirms `Solver.Solve` suppresses context cancellation/deadline errors before returning a potentially empty PV, while `endGameBest` indexes the first sequence item without checking. This establishes the failing code path but not the exact trigger position. Added source audit, seed ledger disposition, and three-family slate. Selected next substantive family is Compute allocation: fresh-root equal-call comparison of paired sequential best-arm identification versus uniform paired allocation. No outcomes/default/champion were changed.


**2026-11-19 M733 preregistration:** Prior-art audit found the initial compute-allocation candidate substantially overlaps M377 paired sequential halving and M682 LUCB; the joint rack/style candidate repeats M697. The slate was amended before M733 implementation or seed use. M733 now tests disagreement-directed adversarial position discovery: 40 fresh reachable roots, 8 common pilot worlds, top 20 disagreement vs disjoint random 20, independent 256-world regret valuation. Primary family Other. No seed reservation/implementation yet; next implement Tier1 and bounded seed-free fixture. External transfer note: Seung, Opper & Sompolinsky, *Query by Committee* (COLT 1992), https://doi.org/10.1145/130385.130417; analogy only, no guarantee transfer.


**2026-11-19 M733 Tier1 / fixture instrumentation:** Pure pilot disagreement, disjoint cohort selection, fixed holdout regret, deterministic seeds and failure-shape checks are implemented; focused suite passed 7/7 and py_compile passed. First fixture run on seed 7330001 had no captured terminal output or durable artifact. Per amendment 02, retire that fixture seed with no inference; next run the artifact-writing preflight once on fresh fixture seed 7330002. No source frame seed has been used.


## 2026-11-19 ? M733 disposition and M734 route

M733 diagnostic primary gate passed: 60 source roots, 20 mined and 20 disjoint controls, 3,072 holdout calls/root; difference in static-top-equity candidate-0 regret +1.79641 with frozen 95% root-bootstrap interval [+0.78885,+3.00490]. This is counterexample-discovery enrichment, not champion regret or strength. All scored roots had bag 11-20 and mined roots had more legal plays (449.85 vs 281.40), a post hoc confound. Interpretation amendment and full-frame retirement recorded. After the required distinct-family slate, select M734 Opponent action/reply: fresh M704 profile-policy confirmation with 600s SIMMING default, first seed-free budget/fault tests. M732 remains incomplete; don't inspect its completed panels. M734 seeds 20296938-20296997 remain unreserved.


## 2026-11-19 ? M734 feasibility disposition and M735 route

M734 Tier1 passed 27 focused tests. Tier2 used the standard 180s/600s helper ceilings, ran four HASTY panels, then stopped when SIMMING/max-score hit its 420s child cap; three arms were unlaunched. Total run 606.8s. This fails feasibility only; do not inspect completed fixture spreads. Retire 7340001-7340002. No target seeds reserved/used; next fresh Macondo seed 20296938. M704 reply-policy strength remains untested. New slate selects M735 Root candidate generation/action support: actual champion-action regret discovery with bag/branching-matched controls on entirely fresh public roots.

**M735 prototype state (2026-11-19):** Pure selection/matching helpers were added for champion-action support, pilot/holdout regret, bag/branching matching, matched-pair bootstrap, and separate world streams; 7 focused tests pass. This is not Tier1 pass: champion API/action determinism, native support parity, sampler/tile conservation, evaluator adapter, and timeout gates remain. No fixture/source seed used or reserved. See `M-735_prototype_status.json`.

**M735 champion adapter checkpoint (2026-11-19):** Added an isolated champion-action adapter with all registry settings explicit; eight focused tests pass, including config injection. This verifies arguments only, not action determinism or engine parity. Remaining Tier1 tasks are actual public-view repeatability/legality, support parity, sampler/tile conservation, evaluator, matching/bootstrap edge cases, and timeout cleanup. No seed used. Prototype status/hash updated.

**M735 handcrafted public-view smoke (2026-11-19):** Corrected inventory-consistent synthetic view passed actual champion determinism and top-12 union inclusion (3,140 legal plays; bag 85 + opponent rack 7 = 92 unseen). A prior invalid-view probe (unseen 92 vs claimed hidden pool 37) is explicitly excluded, yields no inference, and retires fixture ID 7350001. Corrected check used internal seed 0, no game/source seed. Still not a full Tier1 pass; see prototype status and pre-data note.


## 2026-11-19 M735 disposition / M736 route

M735 Tier2 fixture seed 7350002 failed before game start due the direct-script import path and was retired without inference. Amendment 04 corrected the launcher; fresh fixture 7350003 passed (bag 20, 109 legal moves, 12-action support, 96 pilot + 1,536 holdout calls, 34.36s). The source freeze/reservation preceded source invocation. M735 collected 80 roots from 80 fresh local games, balanced 40/40 by bag band; 80 pilots completed, 20 matched pairs were selected, and 40 holdout roots completed. All 120 workers were COMPLETE within 180s; aggregate wall 2,095.7s. Independent audit passed. Primary delta +2.150544 points/root, paired 95% CI [-0.632616,+5.580963]; neither advancement nor evidence-against gate passed. Inconclusive diagnostic, no strength inference. Retire fixtures 7350001-7350003 and full source frame 7350201-7350600; next fresh Macondo seed remains 20296938. Three-family slate selects M736 Search structure: shared-frontier batched fixed-world evaluation with exact scalar parity and a throughput gate. M736 preregistration is written; next implement batch Rust/Python API and seed-free Tier1. No champion/default/EX-182 change.


## 2026-11-19 M736 disposition / M737 route

M736 Tier1 passed Rust cargo check, maturin release build and 13 focused tests. The frozen six-root fixture passed exact scalar/batch value parity on 12 actions x 8 common worlds, public-view immutability and all branch quotas. Median scalar/batch throughput ratio was 5.385744x; min per-root ratio 3.503133x; outer wall 113.154s. Independent audit passed. This establishes a faster research diagnostic only; no playing-strength inference. Retire fixture frame 7360001-7360020; no Macondo seed used. Three-family slate selects M737 Search structure: opt-in batched diagnostic move policy versus the guarded champion at equal decision clocks. M737 preregistration is written. Next implement bounded agent and fresh local fixture; no fixture/target seed has been reserved.


**2026-11-19 M737 disposition / M738 route:** The opt-in 12-action common-world policy failed the 1,200ms local decision cap in three frozen one-shot frames: 1,735.932ms (adaptive/up to 32 worlds), 1,637.571ms (one 8-world batch), 1,550.650ms (one 4-world batch). Synthetic open-center timing did not generalize; no fixture result/action values, scores, strength data, or Macondo seeds were produced. Integrity audit verified launch-time freeze preflight and retired all frames. Champion/default unchanged; next Macondo seed 20296938. Search streak=2; the three-family slate selects M738 Belief-state inference: cached action-conditioned rack-particle update. Next inspect M704/M729 source and runtime evidence, formalize a small exact oracle and warmed gate, preregister before implementation/seed use. M738 has no seeds reserved.


**2026-11-19 M738 selection correction / registration:** A source audit withdrew the provisional cached rack-particle route before code or data use: M697 (not M729) exhausted exact support contraction and multi-temperature likelihood kernels without meeting the 2,000ms low-bag gate; M705's downstream profile-map rack posterior was inconclusive and worse than uniform overall; M727 missed its warmed gate. Revised slate selects Root candidate generation/action support: MAP-Elites public low-bag counterexample discovery with exact two-decision champion-action regret versus descriptor-matched random controls. Preregistration: `M-738_qd_adversarial_root_discovery_preregistration.md`. No M738 experiment seeds reserved; M738 Tier 1 implementation and focused tests are in progress. MAP-Elites source transfer recorded with arXiv:1504.04909; no code copied.


**2026-11-19 M738 Tier 1:** Corrected the provisional Belief-state route after auditing M697/M705/M727; M738 is registered as MAP-Elites adversarial root discovery in Root candidate support. Implemented the 24-cell archive, deterministic matched controls, fixed-first-action observation-consistent DP, and separate physical-index verifier. Focused verification: 12 tests passed (including M675 hidden-world regression), py_compile passed, and two-ply DP matched independent physical-index values on a deterministic legal low-bag state. No M738 source/fixture/target seeds reserved or used. Next: public-only collector, pilot archive/control pair freeze, supervised exact scorer, then frozen Tier 2 before any local reservation. Checkpoint: `session_checkpoints/2026-11-19-m738-qd-tier1.md`.

**2026-11-19 M738 Tier 2 / pre-source:** M738 pipeline now includes the public-only cohort collector, descriptor-pilot scorer, pre-exact elite/control freeze, exact scorer with independently reproduced pair list and hash chain, equal-cell bootstrap analysis, and implementation manifest. Tier 1 verification is 16/16 focused tests; py_compile passed. One-shot fixture 7380001-7380020 retired after revealing a missing `unseen` field in the exact-row adapter; no exact values were computed. The regression was fixed, freeze v02 passed a fresh fixture, and seed 7380021 produced a public low-bag root (bag 1, 8 hidden worlds, 78 plays); the exact two-decision solver completed in 29.703s / 34,160 expansions and matched the independent physical-index fixed-action oracle. No values were retained. Later pre-source audit strengthened exact scorer to reproduce all frozen elite/control identities from public cohort + pilots; freeze v04 is `edf48137fdf48a82e40cb32169896d644a5712de4c242f17820e530d3fd83241`. Source frame 7380201-7381400 remains unreserved/uninvoked; no Macondo seeds used. Next audit source collision/protocol, reserve once, collect 80 fresh roots, freeze same-cell pairs before exact values, then score only after integrity checks. Retired fixture and freeze history are preserved. Checkpoint updated: `session_checkpoints/2026-11-19-m738-pre-source.md`.

**2026-11-19 M738 source-frame disposition / M739 selection:** Preflight found no seed-key collision and verified freeze v05 hashes. One-shot source frame 7380201-7381400 was reserved and invoked. After 623 complete games, event counts were 64 eligible bag-1 and 51 bag-2 roots; collector lacked a per-stratum stop-at-quota guard and continued collecting after a stratum reached 40. The exact 40/40 cohort was impossible, so the full frame was retired and the process stopped. No public roots were persisted; no pilot or exact values opened; no Macondo seeds used. This is an infrastructure/protocol failure, not evidence for or against QD. Reservation and event trace are preserved; no replacement. Per diversity policy, M738 did not test a decision mechanism, so Search streak remains 2. The three-family slate selects M739 Opponent action/reply policy: cross-fitted conditional reply-choice modeling under sampled racks. Next inspect M615/M673/M704/M729 and preregister seed-free legal-action/calibration feasibility; no M738 source trace or historical outcomes may be reused. See M738 disposition and M739 slate.



**2026-11-19 M739 development disposition:** Tier1 retry passed 9/9; seed-free exact-logit oracle max probability error 1.39e-16 and 10,000 action-row fit runtime 0.179s. The fresh HASTY/SIMMING development collection completed 40/40 games in 948.92s. Frozen replay/cross-fit integrity passed: 227 HASTY and 221 SIMMING legal choices, 20 eligible game groups/profile, no search-rack leak, and no fold overlap. Conditional-logit minus per-profile training-selected equity-softmax mean was -0.45495 nats/choice (descriptive stratified game-cluster 95% CI [-0.55699,-0.35904]); HASTY -0.76138 and SIMMING -0.14852. Do not collect confirmation or tune on these labels. Retire used 20297000-20297039 and unused confirmation proposal 20297040-20297079; next fresh seed 20297080. No strength inference. M740 slate selects fresh QD champion-action counterexample discovery.


**2026-11-19 M740 fixture disposition:** Tier1 passed 5 focused tests. The one-shot registered fixture seed 7400001 produced no root meeting low-bag, hidden-world, and legal-play bounds. No regret/score values were retained; exact search and source collection did not run. Retire 7400001 without replacement. M740 source frame 7400201-7401400 remains unreserved and unused. Infrastructure-only failure; no hypothesis/strength inference and no champion/default change. Three-family slate selects M741 event-keyed common-random-world coupling.


**2026-11-19 M741 implementation checkpoint:** `m741_coupling.py` and focused tests implement injective event keys, stateless keyed draws with rejection sampling, and deterministic Fisher-Yates. `scripts/m741_validate_tier1.py` passed 10/10 in 0.16s; artifact `M-741_tier1_validation.json` records the limited claim. Amendment01 explicitly keeps full Scrabble Tier1 open. No fixture, rollout value, source freeze, or seed use.


**2026-11-19 M741 disposition:** Event-key primitive unit check passed 10/10 in 0.17s. The frozen seedless fixture generator processed 192 plies across six fixed canonical-deck rotations and found five eligible public roots (bag sizes 1-3); it wrote no root rows because the required quota was six (two per bag size). No exact or rollout evaluation ran. No hidden rack, bag order, random seed, or Macondo seed was persisted/used. Do not add rotations or rerun for replacement roots. M741 is fixture-infrastructure failure, not a mechanism result. Correct family route remains M739 Opponent action/reply streak 1; M740/M741 do not advance/reset. M742 slate selects direct competitive evaluation of time-bounded public-observation search.


**2026-11-19 M742 slate correction:** Source audit found EX-242's direct ISMCTS treatment screen was crushed (-50.8 mean vs simming); the preregistered confirm was not run. M683's public MCTS also did not receive algorithm values due cohort infeasibility. The first M741 slate's direct-MCTS selection is superseded before preregistration. Corrected slate selects M742 delayed-resolution subgame search, based on M718's abstract exact counterexample but with fresh bounded Scrabble feasibility gates. No EX-242 data were tuned; only its disposition was consulted. No seeds/code for M742.

**2026-11-19 M742 completion:** Preregistered and implemented the perfect-recall scenario-tree compiler with sequence-form LP. Tier 1 passed five focused tests, including 100 PCG64 four-layer extensive-form trees compared against independently enumerated normal-form LP values. Captured and froze a public NWL23 fixture (10 source plies; 48 board tiles; bag 38; 191 root plays; no actual racks, ordered bag, moves, scores, or outcomes persisted). Tier 2 child import preflight failed before worker start and was repaired before retry. Corrected worker then exceeded the frozen 20-second parent cap without an artifact. No per-arm values or diagnostics were produced; bottleneck unidentified. Disposition `FAIL_PARENT_RESOURCE_CAP`; do not repeat this fixture/runner unchanged. No Macondo seeds, strength evidence, or production/champion/EX-182 change. M742 advances Search family streak to 1. Three-family slate selects M743 Evaluation (lead/volatility-conditioned terminal utility, paired strength test, mean-spread guard). Next fresh Macondo seed remains 20297080. See M742 preregistration/amendments, source freezes, fixture freeze, Tier 1 results, disposition, and M743 slate.

**2026-11-19 M743 pre-collection freeze:** The calibrated margin/tiles probit pipeline, data integrity checks, train-only fitter, and one-shot sealed-test scorer are frozen before seed use (`M-743_implementation_freeze.json`, freeze id `bba7fe48e5b19cc4a6dd1323817cd7689f45fd71cfa51b17ad7536c6479c06fa`). Eight focused tests pass. The 200-game/100-cluster Macondo v0.13.8 simming seat-swap panel launched under its 8-hour cap; status pending. Do not launch a second collector. Next validate panel/turn agreement, prepare disjoint data, freeze train fit, and open sealed test once. No strength/default/champion/EX-182 claim.


**2026-11-20 M743 disposition:** Frozen one-shot Macondo-simming collection failed when the CGP helper exited 3221225794 (0xC0000142) during game index 54. The turn trace has 54 complete games across 27 seed clusters and one incomplete game; panel JSON, prepared data, model, and test score are absent. The status identifies `STATUS_DLL_INIT_FAILED`, but the failing DLL/root cause is unknown. The collector parent was not present at recovery, so its exit code is unreported. Retire all seeds 20297080-20297179 without retry or replacement; no partial outcome analysis or strength inference. Next fresh seed 20297180. Champion/defaults/EX-182 unchanged; M744 Root candidate support selected via the recorded three-family slate. See M743 disposition/recovery summary and M744 slate.


**2026-11-20 M743/M744 disposition checkpoint:** M743 one-shot collection failed at Macondo helper status 3221225794 (0xC0000142), leaving 54 complete games, one partial game, no panel JSON/model, and retired seeds 20297080-20297179. A post-disposition valid SIMMING_BOT smoke call on the checked-in sample fixture succeeded once in 4.31s; root cause remains unknown. M744 Pareto score/leave/exposure support built as opt-in; release build and 28 focused correctness/parity tests passed. First seedless timing fixture met support-width/time gates but lacked RSS. Amendment01 turn-9 run lost output to serializer error. Amendment02 turn-10 artifact recorded 14 unique legal supports/arm, 16.448/16.880ms rank times, 3.999s wall, and 387,444,736-byte peak working set; however its frozen runner retained status INCOMPLETE after a nonessential digest serialization error. Per amendment02, close Tier2 and do not collect the 300-root local cohort. No strategic values or strength inference. Neither M743 nor M744 advances the mechanism family streak; M742 Search remains the last substantive family (streak 1). Next fresh Macondo seed remains 20297180. Next task: create a three-family slate for M745. No production/default/champion/EX-182 change.


**2026-11-20 M745 disposition / continuation:** Preregistered RS-DO implementation freeze was made before the focused correctness run. A separate pre-freeze unseeded development smoke is preserved in amendment01 and is not confirmatory. Focused tests on registered cases 0, 59, and 119 passed; case 60 failed exact value parity (-1 vs -3). Pytest continued to case 119, but the full runner was not invoked. Cases 0-119 are retired; no full runner, Scrabble fixture, Macondo seed, or strength result. Search streak=2. Next action is an M746 three-family slate with a primary family other than Search; next fresh Macondo seed 20297180. Champion/default/EX-182 unchanged.


**2026-11-20 M746 Tier 1 / M747 route:** All 240 frozen proxy/payoff matrices ran in 0.556s, max RSS 48,693,248B. Focused tests passed 5/5 after seed-free assertion repair; initial direct-script launch failed import before case generation and was repaired by module invocation, documented in amendments 01-02. Smooth delta regret -0.028109 (95% CI [-0.053198,-0.003728]), below required -0.25. Mixed +0.017104 ([-0.009949,+0.045183]), inconclusive. Rare catastrophe +0.008661 ([-0.022891,+0.039896]); no harm gate. No Scrabble/Macondo data or strength claim. Close all M746 cases; Compute streak=1. Next M747 three-family slate. Champion/default/EX-182 unchanged; next fresh Macondo seed 20297180.


**2026-11-20 M747 Tier 1 / M748 route:** Focused checks passed 4/4. All 240 synthetic cases completed in 0.496s; max RSS 45,023,232B. Stable treatment/control regret delta 0 (control support contained exact best in all 80); Moderate +0.002027, 95% CI [0,0.006082]; Rank-Reversal -2.636008, CI [-2.812728,-2.461188]. Advancement failed; the rank-reversal gain is an anomaly only. All cases retired; no Scrabble/Macondo evidence. Root support streak=1. Next create M748 three-family slate; champion/default/EX-182 unchanged, next fresh Macondo seed 20297180.


**2026-11-20 M759?M764 integration-efficiency research checkpoint:** M759 fixed-root equal-work screen passed integrity on seeds 20297198?99; paired-minus-uniform spread deltas +72/-28, mean +22, underpowered. M760 preregistered eight-cluster replication (20297200?07; 32 games) passed all 16 cell audits; mean spread delta +18.3, descriptive cluster 95% interval [-75.4,+112.0], 4/8 clusters positive. Paired CPU +8.6%, decision wall +5.3%; no strength/efficiency support, no promotion/default change. Seeds retired. M761 same-opening diagnostic 39/40 valid pairs: paired/uniform geometric wall/CPU ratios 0.934/0.903. M762 phase diagnostic 119/119 valid: wall ratios 1.017 opening, 1.050 ply 10, 1.075 ply 20; late CPU 1.157; crossover hypothesis not met and opening finding did not replicate. M763 repeated late-state per-decision timing did not meet support (24/24 valid, state geometric wall/CPU 1.030/0.905; CPU clock quantized). M764 block timing: 23 valid late states, 368 decisions per arm; pooled paired/uniform wall/CPU 1.102/1.117; state geometric ratios 1.062/1.049. Wall slower in 16/23 states, CPU in 13/23, just below preregistered 60% gate: suggestive average late cost, not a complete preregistered pass. M765 per-root workload diagnostic is preregistered, not implemented. External transfer note on SH-RR / resource-constrained best-arm identification saved under references; no code copied. Current route: add opt-in per-root elapsed telemetry, validate it, then run M765 on 24 fixed ply-20 states. Exact commands and artifacts are in each M760?M764 disposition; official next Macondo seed 20297208. Champion/defaults unchanged; no commit/push.


**2026-11-20 M765/M766 completion:** Added opt-in Rust per-root elapsed-nanosecond telemetry, wired it to Python stats/decision records, and verified trace-off emptiness, trace-on sample-to-visit mapping, unchanged selected move/root schedule, 96 full evaluations, and expected paired schedule in focused tests. M765 collector aborted before persisting a boundary; seeds 950000-950023 retired and no hypothesis result. M766 preregistered fresh seeds 960000-960023, captured 24 valid states. Its collector mistakenly compared ordered candidate visits to a sorted schedule and marked all invalid; raw observations were preserved and `m766_analyze.py` reapplied the preregistered sorted-multiset criterion without editing observations. Corrected: 24/24 integrity, median root CV .166, median cost/paired-visit correlation -.025, estimated task-work ratio .990, paired estimated more work in 10/24. The registered costly-survivor mechanism is unsupported; do not implement cost-aware allocation. Observed worker-task elapsed ratio .976 did not explain paired wall ratio 1.086; CPU ratio 1.307 was variable. No strength claim, champion/default change, or official seed use. Updated gap audit and route to M767 diagnostic-only movegen shadow-bound parity/performance screen; official next Macondo seed remains 20297208.

## M770 disposition and next step

M767 persistent workers missed the preregistered practical efficiency gate. M768 and M769 were retired for protocol failures. M770 froze the exact M752 package and stopped when seed 20297298 had 23 Macondo helper calls in the turn trace but only 22 helper processes observed for CPU accounting. The preceding 26 clusters passed integrity, below the required minimum of 28; seeds 20297299-20297303 were not invoked. Retire the whole reserved block 20297272-20297303. Do not open or aggregate M770 outcomes; none were analyzed. There is no strength or efficiency inference and no champion/default change.

Next: preregister a controlled helper-process census experiment. Compare the 10 ms psutil process-tree poller with an independent Windows process-creation/completion census across controlled child lifetimes, including short-lived processes. Freeze fixture, expected counts, CPU accounting, and acceptance criteria before modifying the benchmark collector. Do not repeat M770 unchanged or reuse its seeds. See `AI_Vault/experiments/M-770_disposition.md` and the M770 integrity-stop checkpoint.


## M771/M772 measurement disposition and continuation

M771 direct-handle census passed fixture identity integrity for 450/450 children, with no collisions and complete source hashes. Yet target 1/5/10-ms execution produced actual minimum lifetimes 28.2/32.5/36.4 ms, so the sub-10-ms miss hypothesis remains untested. The 10-ms poll sampled 80.6% of direct-handle CPU overall. WMI preflight was denied before child launch; amendment 01 replaced it with retained Popen handles. No M770 outcomes or Macondo seeds were used.

M772 added opt-in direct Popen/GetProcessTimes telemetry at `macondo_bot_play`; ordinary subprocess path remains unchanged. Five SIMMING fixture pairs passed output/parsed-play/status parity, and the timeout comparison passed. The traced helper CPU total was 303.25 seconds versus the frozen 30-second cap. The runner omitted cap enforcement; therefore M772 is resource-invalid even though the raw JSON says PASS. Preserve raw data. Next preregister a fresh held-out validation with a calibrated enforced resource bound and direct call-to-trace reconciliation before any fresh official-seed confirmation. Next seed 20297304; M770 seeds retired; champion/default unchanged. Checkpoint: `session_checkpoints/2026-11-20-M771-M772-direct-telemetry.md`.


## M773 parity anomaly and M774 route

M773 preregistered a per-helper CPU watchdog and fresh 5-fixture parity screen, with hashes frozen before collection. The first fixture returned code 0 in both traced/untraced runs with empty stderr, but parsed plays and stdout hashes differed. Direct process times were valid (27.4375 CPU seconds, 2.301 seconds wall), and the 180-second cap did not fire. Per preregistration, stop after that mismatch; four fixture pairs and busy-loop/timeout controls were not launched. No M773 aggregate result JSON exists. This is a valid failed criterion, not proof of instrumentation causality. Pinned Macondo SIMMING defaults to runtime.NumCPU threads with per-thread RNG streams; schedule effects are plausible but unverified. Next preregister M774 using fresh fixtures, two trace-off repeats and one trace-on call per fixture with one SIMMING thread, plus CPU watchdog and timeout controls. M770 seed block retired; next official seed 20297304. Checkpoint `session_checkpoints/2026-11-20-M773-parity-anomaly.md`.


## M774 disposition / M775 route

M774 two synthetic opening CGPs passed exact single-thread repeatability and trace-on/off output parity (two controls plus one treatment per position); helper environment digests matched. This supports but does not prove that M773's multi-thread mismatch was scheduling nondeterminism. The Python `while True: pass` CPU control consumed only 0.046875 CPU seconds over 10.019s, so the registered CPU watchdog did not fire; wall timeout terminated it and the runner stopped before timeout-parity controls. M774 therefore leaves watchdog unverified. Next M775 preregister native Rust busy-loop CPU-watchdog test and separate timeout control. M770 seeds remain retired; next fresh official seed 20297304. Checkpoint `session_checkpoints/2026-11-20-M774-watchdog-control.md`.


## M775 watchdog pass / M776 strength confirmation route

The frozen native Rust spinner reached 0.265625s direct process CPU; retained-handle watchdog fired and terminated it, with no live PID. Traced/untraced sleeper controls both raised `TimeoutExpired` at 0.2s. M775 PASS, 0.807s wall, all source hashes valid. This validates the watchdog primitive only, no Scrabble strength result. Next preregister M776 fresh 32-cluster/64-game M752-package confirmation against Macondo v0.13.9 SIMMING, instrumented with one direct helper trace per Macondo turn; preserve M770 thresholds and minimum n=28, no interim outcome access. Reserve 20297304-20297335. M770's 20297272-20297303 remain retired. Checkpoint `session_checkpoints/2026-11-20-M775-watchdog-pass.md`.


## M776 direct-telemetry confirmation closed

M776 completed all 32 fresh clusters / 64 seat-swapped games. All clusters passed integrity and all 163 frozen source hashes matched before the single aggregate run. Strength was -23.80 points/game (95% CI [-49.59,+1.99]), 23 wins / 0 draws / 41 losses; the strength gate failed. Raw and conservative adjusted decision-wall ratios were 0.03433 and 0.03435, passing efficiency gates. Process-CPU ratio was 0.01223, so equal worker counts did not equalize compute. No strength superiority, promotion, or default change. Seeds 20297304-20297335 consumed; next seed 20297336. See `experiments/M-776_disposition.md`, aggregate, source freeze, collection progress, and data folders.

Next preregister M777 as a compute-matched frontier with a frozen baseline, materially higher-budget treatment, per-game process-CPU caps, a mechanism check for budget use/move changes, and fresh development/confirmation seeds. If scaling fails, test a structural hidden-rack/belief-state or candidate-selection mechanism. M776 is not confirmation data. Checkpoint `session_checkpoints/2026-11-20-M776-confirmation-closed.md`.


## M777 stopped at treatment compatibility guard

M777 source freeze matched (169 files) before the first official seed. Seed 20297336 completed the spread control, but the empirical-W/D/L treatment exited before panel creation: `SearchAgent` and native Rust both require `depth2_objective=spread` when parallel rollouts are enabled. The registered first-integrity-stop retired 20297336-20297363. No scores/outcomes were analyzed, no aggregate was run, and the objective hypothesis remains untested. This corrects the preregistration's false compatibility assumption; M623 was serial and inconclusive. Preserve all raw artifacts. Next: seedless fixed-position audit of worker aggregation/final ranking and serial/parallel parity before any new strength panel. No default/champion change. Disposition `experiments/M-777_disposition.md`; checkpoint `session_checkpoints/2026-11-20-M777-config-stop.md`.


## M778 feasibility pass and M779 transfer screen

M778 followed M777's pre-panel stop. Parallel legacy-fixed search did not retain per-root returns, so the M777 guard correctly prevented the treatment from running. M778 added a restricted path recording only complete raw returns and applying the existing empirical W/D/L rate and spread tie-break. Focused Rust helper test passed 1/1; temporary release-wheel Python/native tests passed 4/4, including a fixed-position parallel empirical search and rejection of incompatible CV, root-policy, and board-bingo settings. Full Rust suite was interrupted after an unrelated softmax test exceeded 60 seconds; full-suite pass is not claimed. No production default change.

M779 is preregistered on fresh seeds 20297364-20297391 to compare spread vs empirical W/D/L under the M752 package. Its runner explicitly loads and hashes the new native extension; freeze all inputs before invoking seeds. M777 seeds 20297336-20297363 remain retired. Checkpoint: `session_checkpoints/2026-11-20-M778-parallel-objective-feasibility.md`.


## M779 preseed loader correction and source freeze

The first seedless `--help` check found the wrapper was comparing the package initializer path with the compiled extension path. No seed or game was invoked. M779 amendment 01 now checks the `scrabble_native.scrabble_native` module path and hash before the panel starts. The original freeze is preserved; corrected freeze `M-779_source_freeze_02.json` covers 177 files and verifies with zero mismatches. A second seedless loader smoke passed. Reservation 20297364-20297391 remains untouched. Exact reproduction: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m779_run_all.py --execute`, then one aggregate only if at least 24 clusters pass.


## M779 stopped before panel startup

M779's corrected 177-hash source freeze and seedless native-loader check passed. The collector dispatched 20297364, but its child cluster runner exited 2 before creating a seed directory or launching any panel. The frozen collector captured but failed to persist child stderr/stdout on this early exit, so the exact startup diagnostic is unavailable. Per first-integrity-stop rule, retire 20297364-20297391. No panel/game/outcome exists, no aggregate was run, and no strength/efficiency inference is possible. No retry or production change. Next fresh official seed 20297392. Follow-up is a new collector with guaranteed startup diagnostics and seedless argv/cwd/runtime/asset/reservation/native-module preflight before reserving seeds. Disposition `experiments/M-779_disposition.md`; checkpoint `session_checkpoints/2026-11-20-M779-startup-stop.md`.


M779 startup cause resolved by source audit: `m779_run_all.py` still targeted `m777_run_cluster.py`, whose seed reservation ended at 20297363. It rejected 20297364 before creating M779 artifacts. The child stderr was not persisted, but the source-level route mismatch explains exit code 2. No game ran and all 20297364-20297391 remain retired. M780 now uses its own cluster runner and has a seedless preflight that asserts the resolved runner path, reports `game_invocations=0`, and saves startup stdout/stderr plus command provenance. M780 source freeze contains 189 hashes; preflight passed and collection began on 20297392.

## M780 collection in progress

M780 compares parallel legacy-fixed empirical W/D/L ranking against M752 spread ranking, changing only `depth2_objective`, on fresh seeds 20297392-20297419. The exact-runner/native seedless preflight passed and the 189-entry source freeze was valid before invocation. Integrity passed on 20297392 (438.6s) and 20297393 (1107.2s); 20297394 is underway. No outcomes have been reviewed or aggregated. Follow the preregistered first-failure, timeout, minimum-valid-cluster, and one-shot aggregation rules. Current runner: `mitsake/scripts/m780_run_all.py --execute` (session 24446). Preserve M752 champion/defaults. See M780 preregistration, reservation, source freeze, and `M-780_collection_progress.jsonl`.

M780 collection update: clusters 20297392-20297394 have passed integrity; cluster 20297395 is underway. No outcomes reviewed; frozen collection and promotion gates unchanged.

M780 collection update: clusters 20297392-20297395 have passed integrity; cluster 20297396 is underway. No outcomes reviewed; frozen collection and promotion gates unchanged.

M780 collection update: clusters 20297392-20297396 have passed integrity; cluster 20297397 is underway. No outcomes reviewed; frozen collection and promotion gates unchanged.

M780 collection update: clusters 20297392-20297397 have passed integrity; cluster 20297398 is underway. No outcomes reviewed; frozen collection and promotion gates unchanged.

M780 collection update: clusters 20297392-20297398 have passed integrity; seed 20297399 is next. No outcomes reviewed; frozen collection and promotion gates unchanged.

M780 collection update: seed 20297399 has started after integrity passed on 20297392-20297398. No outcomes reviewed.

M780 milestone: the first 8 clusters (seeds 20297392-20297399) passed integrity, with no outcomes inspected. Seed 20297400 is next. The experiment remains in collection under its frozen preregistration.

M780 collection update: seed 20297400 passed integrity in 1588.4 seconds; clusters 20297392-20297400 are valid. Seed 20297401 is underway. No outcomes reviewed; the cluster remained within its frozen 1810-second limit.

M780 collection update: integrity passed on 20297401 (11 valid paired clusters through 20297401); 20297402 is underway. No outcomes reviewed or aggregated.

M780 collection update: 12 clusters (20297392-20297402) have passed integrity; 20297403 is underway. No outcomes reviewed or aggregated.

M780 integrity update: 20297403 passed; 12 clusters (20297392-20297403) are valid. Seed 20297404 is underway. No outcomes reviewed.

M780 collection update: 20297404 passed integrity in 1292.8 seconds; 14 clusters through 20297404 are valid. Seed 20297405 is underway. No outcomes reviewed.

M780 update: 20297405 passed integrity in 858.6 seconds; 14 paired clusters through 20297405 are valid. Seed 20297406 is underway. No outcomes reviewed.

M780 update: 20297406 passed integrity; 15 paired clusters through 20297406 are valid. Seed 20297407 is underway. No outcomes reviewed.

M780 progress: 16 clusters through seed 20297407 passed integrity; seed 20297408 is underway. No outcomes reviewed or aggregated.

M780 update: 20297408 passed integrity (17 paired clusters valid through 20297408); 20297409 is underway. No outcomes reviewed.

M780 update: 18 clusters through seed 20297409 passed integrity; seed 20297410 is underway. No outcomes reviewed.

M780 update: seed 20297410 passed integrity; 19 paired clusters through 20297410 are valid. Seed 20297411 is underway. No outcomes reviewed.

M780 update: 20297411 passed integrity in 818.4 seconds; 20 paired clusters through 20297411 are valid. Seed 20297412 is underway. No outcomes reviewed.

M780 progress: 21 clusters through seed 20297412 passed integrity; seed 20297413 is underway. No outcomes reviewed.

M780 update: seed 20297413 passed integrity; 22 paired clusters through 20297413 are valid. Seed 20297414 is underway. No outcomes reviewed.

M780 update: 20297414 passed integrity; 23 paired clusters through 20297414 are valid. Seed 20297415 is underway. No outcomes reviewed.

M780 update: 20297415 passed integrity; 24 paired clusters through 20297415 are valid. Seed 20297416 is underway. No outcomes reviewed.

M780 update: 20297416 passed integrity; 25 paired clusters through 20297416 are valid. Seed 20297417 is underway. No outcomes reviewed.

M780 update: 20297417 passed integrity; 26 paired clusters through 20297417 are valid. Seed 20297418 is underway. No outcomes reviewed.

M780 progress: 27 paired clusters through seed 20297418 passed integrity; final seed 20297419 is underway. No outcomes reviewed.


## M780 closed; M781 routed (2026-11-20)

M780 completed all 28 paired clusters with integrity passing; all 112 games were collected and the frozen aggregate ran once. Paired empirical-win-probability minus spread delta was +5.4107 (95% CI [-18.6679,+29.4893]); strength advancement gate failed and evidence is inconclusive. Treatment absolute mean was -20.6429 (CI [-43.8737,+2.5880]), W/D/L 17-0-39, so the absolute strength gate failed. Raw/adjusted Macondo wall ratios 0.0319907/0.0320076 passed; CPU ratio 0.0113103 confirms unequal compute. Relative to spread, treatment cost ~7.3% more wall and ~6.5% more CPU. No confirmation, promotion, champion, or default change. Seeds 20297392-20297419 consumed; next fresh official seed 20297420. Do not rerun the aggregator or reuse these seeds. Full disposition and checkpoint: experiments/M-780_disposition.md, session_checkpoints/2026-11-20-M780-collection-closed.md.

Next action is preregistration of a development-only M752 budget curve against pinned Macondo, reporting whole-game wall and CPU separately and holding independent clusters for confirmation.


## M781 frozen budget-curve collection started (2026-11-20)

Preregistered the M752 8/16/32 uniform trial budget curve against pinned Macondo v0.13.9 SIMMING on eight fresh paired clusters, 20297420-20297427. Source freeze: 196 hashes. Five Python scripts compiled, SearchAgent accepted all three configs, and seedless exact-command/native-loader preflight passed with 0 game invocations. Launched m781_run_all.py --execute in exec session 15414. Cluster 20297420 passed all three arm integrity checks and cross-budget initial-state pairing in 1742.677s; cluster 20297421 was dispatched. No outcomes reviewed; no aggregate run. Continue by polling session 15414 and reading integrity-only progress. Checkpoint session_checkpoints/2026-11-20-M781-budget-curve-active.md.

M781 progress: seeds 20297420 and 20297421 passed integrity in 1742.677s and 720.302s respectively; all three budget arms and cross-arm initial-state fingerprints passed in both. Seed 20297422 dispatched. Collection remains active in exec session 15414. No outcomes inspected or aggregated.

M781 progress: seed 20297422 passed all three arm integrity checks and cross-budget initial-state pairing in 658.617s. Seeds 20297420-20297422 are valid (3/8); seed 20297423 dispatched. Collection remains active in session 15414. Outcomes remain unopened; no aggregation.

M781 progress: seed 20297423 passed all three arm integrity checks and cross-budget initial-state pairing in 666.742s. Seeds 20297420-20297423 are valid (4/8); seed 20297424 dispatched. Collection remains active in session 15414. No outcomes inspected or aggregated.


M782 closed: preregistered M752 8-vs-16 uniform-trial screen completed on seeds 20297428-20297435. Source freeze 196 hashes; seedless two-arm preflight passed; all 8/8 paired clusters passed integrity and telemetry (32 games, zero cap hits/fallbacks). One-shot aggregate: paired spread +5.8125, t95 [-51.5870,+63.2120], inconclusive/below +8; absolute spread -19.9375 (t95 [-68.3708,+28.4958], 4-0-12), gate failed. At 8: -25.75 (t95 [-62.2406,+10.7406], 7-0-9). Wall ratios 0.02660/0.04293 passed, CPU was not matched. No budget selected; no confirmation/promotion/default change. See M-782 disposition, aggregate, and checkpoint. Next audit Macondo v0.13.9 RangeFinder vs Mitsake posterior models for a fresh predictive diagnostic; next fresh seed 20297436.

M783 route audit closed before preregistration. Existing history-backed RangeFinder work M539-M553 already covered predictive lift, inference budget sensitivity, instability, and tactical decision value; the repeated route would not address known cost/value failures. No code, seed reservation, or panel was used. Correct the incomplete M782 handoff, keep 20297436 unused, and re-rank established-method integration gaps under the owner directive. See `experiments/M-783_rangefinder_route_audit.md`.

M784 rerank is complete. Prior archives through M782 and relevant EX-225/227/234/238/240/245-277 close unchanged repeats of inference, terminal/full-game rollout, bingo sampling, allocators, caching, PEG, and local clock policies. M785 preregisters cross-decision game-time banking, using EX-277's stability trigger but a new fixed per-game budget-transfer mechanism. No code or seeds used. Next: inspect exact SearchAgent game lifecycle and deadline/fallback paths, implement only an opt-in bank, add deterministic accounting and legality checks, then complete a seedless transfer pilot before reserving a fresh panel. See M784/M785 records.

M785 Tier 1 progress (2026-11-20): Opt-in per-game budget and cap-derived horizon implemented. Code inspection found the clock-only draft could not spend time on more than 64 trials; preregistration amendment 01 adds 64→128 cap scaling. Seedless controlled pilot on two distinct legal NWL-like miniature-lexicon opening fixtures: treatment first call used cap 6000ms, 64 trials, completed 768 samples across 12 roots in 261.1ms, banked 5738.9ms, no early stop/overrun; second call assigned 11738.9ms and 128 trials, completing 512 samples across four roots, no early stop/overrun. Fixed control on the same fixtures stayed at 6000ms/64: first 768 samples and second 256 samples, with zero transfer. This verifies the cap-to-trial mechanism only; the fixtures use a 12-word diagnostic lexicon and are not strength evidence. Focused Python/native tests passed; release extension built. Rust suite: 96 passed, one pre-existing long softmax full-support test filtered; `PYTHONHOME` must point at the installed Python base directory for embedded PyO3 tests. No official seeds reserved or consumed; 20297436 remains fresh. Next: complete the preregistered representative/fixed-position transfer audit, verify diagnostics in a panel-shaped row, freeze sources/config, then reserve the fresh block. Champion/defaults unchanged.

M785 Tier 1 completion (2026-11-20): Full NWL23 seedless transfer pilot passed. Warmed the pinned trie before timing; first legal no-play/exchange root returned in ~24-26ms and used zero simulations. On the second fixed legal root, control assigned 6,000ms/64 trials and completed 494 samples in 5,766ms. Treatment transferred 5,975.6ms from the first root, assigned 11,975.6ms/128 trials, and completed 1,007 samples in 11,739ms. Both returned legal actions; all per-decision and game overruns were zero; assigned caps and trial horizons stayed within 12s/128. Mechanism gates all pass in `M-785_seedless_pilot.json`; the pilot used no official seed and is not strength evidence. The treatment used about 2.03x the control wall time on this two-root diagnostic, so equal planned budgets are not evidence of equal realized compute. The first timing run exposed a 14.4ms overrun; inspection found a missing reserve in `_choose_impl`, then found a base-cap clip in the transfer path. Both were fixed and retested; keep the registered 250ms reserve. M785 source freeze and 20297436-20297440 reservation are prepared; no game has been invoked. Next run the frozen zero-game exact-command preflight, then (only if it passes) begin the serial, integrity-gated five-cluster screen.


M785 integrity stop (2026-11-20): zero-game exact preflight passed, but the first collector cluster failed before any game or Macondo helper call: both arms' SearchAgent constructors rejected the preregistered `search_cooperative_movegen_deadline=True` flag. Collector stopped correctly; 20297436-20297440 retired, no retry/aggregate/outcome inference. Corrected the guard and added a regression; focused game-time-bank tests pass. M786 preregisters the unchanged screen with fresh seeds 20297441-20297445. Next freeze M786 sources and run explicit config/CLI preflight, then collect only on pass.


M786 stopped (2026-11-20): Exact zero-game preflight passed. First cluster seed 20297441: both arms hit the frozen 900s outer watchdog before completing their paired two-game panel; 29 turn rows and 14 successful helper records per arm, helper CPU 858.594s control / 843.250s bank, zero helper timeout, paired initial state valid. This is an operational limit failure, not strength evidence. Collector stopped; retire 20297441-20297445; no aggregate/retry. M787 is preregistered on fresh 20297446-20297450 with 1800s/arm, 3700s/cluster and the same eight-hour cap; treatment and gates unchanged. Next freeze M787 and run exact config/CLI preflight before collection.


M787 stopped (2026-11-20): preflight passed; control finished both seat-swapped games (49 turns, 24 covered helpers) in 1623.15s. Its valid time-bank diagnostics were nested under `search_diagnostics`, but the frozen collector checked top-level and falsely failed integrity. Treatment process tree was stopped after the first arm failure; no paired outcome. Retire 20297446-20297450, no retry/aggregate. Also corrected planned resource analysis: use per-game `full_decision_wall_ms_by_decision`, not game wall including Macondo. M788 preregisters same arms/gates with these collector/analysis fixes and fresh seeds 20297451-20297455. Next freeze, verify corrected parser against preserved valid control panel, then exact preflight and collection.


M788 stopped (2026-11-20): corrected parser and resource metric verified; first control arm on 20297451 reached the 1800s watchdog at 41 turn rows/20 valid helper calls, 1664.547 helper CPU seconds. Panel incomplete; immediate arm stop worked and treatment was not launched. No outcome; retire 20297451-20297455, no retry/aggregate. M789 retains same arm/gates, corrected parser/analysis, fresh 20297456-20297460, 2700s/arm and 5500s/cluster, 8h total. Next exact preflight after source freeze.


M789 complete (2026-11-21): Five of five fresh clusters passed integrity; alternating arm order and seat swaps were retained. Full result and schema-recovery audit are in `experiments/M-789_disposition.md` and `M-789_aggregate.json`. The frozen aggregate command exposed a key-name mismatch before writing output. Left the frozen analyzer unchanged; a separately hashed recovery analyzer used `games_detail.index`, asserted one shared pairing key and opposite starting seats, and kept the preregistered means, paired cluster-t intervals, resource ratios, and gates. Mean spread delta +19.9 (95% CI [-88.96,+128.76]); bank treatment used 1.161x decision wall and 1.154x process CPU; advancement failed. No confirmation/promotion; champion/defaults unchanged. Next M790: inspect confidence stopping/elimination source and current search utility before any preregistration.

M790-M791 closed (2026-11-21): Audited exact pinned Macondo Stop99 and Mitsake stopping/utility; direct transfer was blocked by spread-vs-win-probability mismatch and repeated-SE validity concerns. M790's preregistered paired Hoeffding-mixture CS saved 0.87% work on separated arms (763.298/768), no certification; near/exact ties used full budget. M791 preregistered Waudby-Smith-Ramdas predictable plug-in empirical-Bernstein CS on fresh synthetic seed 79101; formula/range fixtures passed, zero false-best removals in 5,000 unique-best replicates/family (one-sided exact 95% upper 0.000599), but separated work savings were only 0.28% (765.871/768), with no certification. Both failed the registered >=15% practical gate. Mechanism diagnostics only; no Scrabble strength or real-sampler claim, official seeds, or code change. Do not tune/repeat. Confidence route closed; M792 returns to owner-ranked established integrations. Checkpoint `session_checkpoints/2026-11-21-M791-prpl-eb-closed.md`.


2026-11-21 / M792-M793: M792 serial seedless schedule/feasibility sub-gates passed on 12 legal NWL23 states (6/6 eligible completed depth four; 0/12 cap overruns >250ms; one late move changed). Full correctness remains open: no forced depth-four interruption/PRNG rollback or direct transition parity test yet. M793 preregistered parallel-worker parity. Partial Rust four-ply worker code compiles; adaptive Python and native parallel guards remain closed. No strength evidence, official seeds, or default changes. Next add identical-world parity and forced-interruption tests. Checkpoint experiments/M-793_implementation_checkpoint.md.


2026-11-21 / M793 closed, M794 frozen: Parallel depth-four worker now matches serial values on six NWL23 late positions and a blank-first hidden draw. Fourth-own-move private-board transition defect found by tile histogram and fixed. Forced worker interruption returned no partial values at all four plies; serial RNG rollback and actual zero-cap legal fallback passed. The 12-position 16-worker dispatch pilot completed all six late states at depth four with no cap/fallback or >250ms overrun; one late action changed. Added CLI route for opt-in to panel and depth-count histogram diagnostics. Focused panel tests and full depth-rollout tests passed; Python compile passed. M794 preregistration/source freeze/reservation and exact-command zero-game preflight complete; reserved 20297461-20297468, zero games invoked. Run frozen `m794_run_all.py --execute`, observe only integrity progress, stop on first invalid cluster. No promotion or default change.


2026-11-21 / M794 closed: frozen runner passed its exact preflight and all 8/8 reserved clusters (20297461-20297468) passed panel, legal-game, seat/rack pairing, helper and Mitsake CPU integrity. The one-shot registered aggregate: adaptive-control mean +6.0 points, cluster t95 [-26.32,+38.32], below +8/lower>0; adaptive absolute +16.75, t95 [-8.23,+41.73], W/D/L 8-0-8, lower-bound gate failed. No arm selected. Wall/Macondo geometric ratios 0.04198 control / 0.05099 treatment; CPU ratios 0.01687/0.02294. Adaptive depth4 dispatched 13 of 180 search decisions, with zero cap hits/fallbacks. Not compute matched; no confirmation/promotion/default change. M794 artifacts and disposition are final; aggregate is one-shot. Seeds consumed; next fresh 20297469. Next selected for preregistration: six-ply parallel continuation in the 9-14-unseen band, based on truncated Macondo horizon and operational headroom, but unverified. First preregister generalized parity/conservation/interruption/cap gates.


M795 preregistered (2026-11-21): The frozen hypothesis and strength/resource gates are in `M-795_six_ply_late_depth_preregistration.md`. This tests six plies only in the 9-14-unseen band vs fixed depth two. Next implement opt-in, test serial/parallel same-world parity and conservation at every ply, including blank/terminal/empty-bag, interrupt rollback and cap fallback; run a 12-position seedless pilot. No source implementation or seed reservation yet. Proposed 20297469-20297476 remains unreserved.


2026-11-21 / M796 closed on first integrity failure. Seed 20297477 passed both-arm integrity; seed 20297478 adaptive passed but control timed out incomplete after Windows Modern Standby triggered by explicit Power Button events. One valid cluster is below n>=7. Retire full block 20297477-20297484; 79-84 uninvoked. The power guard request was accepted/restored and AC was online. No outcome analysis, aggregate, strength claim, or promotion. Next fresh seed 20297485. Checkpoint session_checkpoints/2026-11-21-M796-power-button-stop.md; disposition experiments/M-796_disposition.md. Continue non-match research while host availability is unresolved.

2026-11-22 / M797-M798: Fixed Greedy generation captured 0/8 one-bag states; the bag-two one-tile intervention captured 4/8, under its preregistered six-position minimum. Neither ran PEG search; no TT evidence. M799 preregistered sustained legal one-tile moves at bag counts 2-20 and captured 8/8 states. Its first control search ran through the global Python installation and failed on a missing native diagnostic accessor after entering native search; result unknown, no result record, and seed 7990001 excluded from recovery. M800 preregistered seven untouched states and required the project venv; preflight passed and 14/14 paired calls completed. Every arm hit the six-second cap, with 0/7 full 32-world pairs. Actions matched all seven; treatment cross-world hits occurred in 3/7 positions (15 total). Practical gate failed; no node/wall ratios or strength inference. No Macondo, official seeds, or production changes. Next inspect PEG1 expansion, TT equivalence and accounting before proposing a structural compute reduction. Checkpoint `session_checkpoints/2026-11-22-M799-M800-shared-tt-diagnostic.md`.

2026-11-22 / M801: Registered exact aggregation of exchangeable one-bag draw faces. Focused Rust fixture passed exact value parity for duplicate+blank and all-distinct pools across two legal candidate moves. Maturin release build and M801 zero-search preflight passed. Fresh seeds 8010001-8010008 generated eight legal positions; all 16 paired calls returned, finalist support matched 8/8, and seven positions had duplicate faces. Every arm hit 6s; treatment added no completed physical-equivalent finalist/world mass. Median mass ratio 1.00 and mass-per-node ratio 0.962, so the mechanism gate failed. No strength inference. Source inspection attributes the null to the world-major all-or-nothing loop: iterative evaluation discards earlier depth on deeper timeout, preventing the grouped path from reaching duplicates. Next preregister common-depth round-robin across all finalists ? unique-world successors with no mixed-horizon candidate values. See M801 disposition/checkpoint and `references/peg1_exchangeable_draw_aggregation_2026-11-22.md`.

2026-11-22 / M802: Implemented opt-in common-horizon round-robin across all four finalists and physical final-draw worlds. Rust parity against physical per-world depth-three values passed; deterministic interruption after common depth one preserved exactly the completed vector. Release build, preflight and 16/16 paired calls passed. On fresh seeds 8020001-8020008, treatment completed a full depth-one vector on 5/8, below the 6/8 gate; no full depth-three pair. No strength inference. M803 preregistered a recombination with exact face-multiplicity weighting before fresh data.

2026-11-22 / M803: Exact grouped/physical round-robin parity passed on duplicate+blank and all-distinct fixtures; interruption preserved the common depth-one vector. Fresh seeds 8030001-8030008: 8/8 positions, 16/16 calls, finalist support matched; treatment reached common depth one on 4/8, equal to control, and had zero 25% completed-mass lifts. All had 6s cap, no depth-three pair. Registered gate failed; no strength inference. Close PEG cross-world TT, grouping and common-horizon packages for this 6s/four-finalist regime. Next rerank source-integration gaps using M800-M803 and select a different structural family. Checkpoint session_checkpoints/2026-11-22-M803-grouped-round-robin-stop.md.

## 2026-11-22 - M804-M808 bagless endgame research

M804's first cohort was diagnostically invalid and stopped before search; M805 corrected the multiset check but bounded exact search completed only 1/8 positions in six seconds. M806's runner failed to unpack the six-field native result and produced no treatment result. M807 used a fresh cohort and passed its local feasibility gate, completing common depth six on all eight bag-empty 7-14 rack-tile positions, at 146-4,645ms total decision wall. This is feasibility only: candidate differed from default on 6/8 and had no independent oracle or match evaluation. M808 added a default-off SearchAgent route with exact-small-ending priority and strict config guards. Release build, six focused Python tests, and focused Rust parity/interruption test passed. Candidate known limitation is omitted pass root action. No competitive seed was used, no defaults/champion changed. Host Modern Standby issue continues to block match work; next official seed 20297485 remains unreserved. See M804-M808 dispositions and `session_checkpoints/2026-11-22-M808-integration-closed.md`.

## 2026-11-22 - M809 pass action in bagless root search

Preregistered M809 before native/Python changes. Added a unique empty/non-horizontal pass key to restricted roots, carried the normal Pass action through native application, protected pass during broad-screen pruning, and mapped native selection to Python `pass_move()`. Rust shared-root parity against independently evaluated continuations and interruption checks passed with pass included. Release maturin build and 7 focused Python tests passed; bridge test verifies selected pass and legal-play fallback on zero completed depth. An initial focused test caught the candidate diagnostic count excluding pass and a tuple/list test assertion mismatch; corrected and reran successfully. No strategic inference, Macondo match, or seed. Candidate remains default-off, exchange not included. Host issue unresolved; next official seed 20297485 remains unreserved. See M809 preregistration/disposition/checkpoint.

## 2026-11-22 - M810 panel reachability and Colab host probe

Source audit found the verified M808/M809 opt-in was not exposed by the EX-043 match panel. Registered M810 before changes, added a default-off CLI flag, threaded it through `play_search_vs_macondo` and `_search_agent`, and recorded the package flag in panel JSON. Six focused panel/match tests and the seven-test M808/M809 suite passed. Full panel path was exercised with a mocked game function; no Macondo process/game/seed.

Colab auth/session diagnostic passed. Requested-T4 smoke observed a Tesla T4 (15,360 MiB; driver 580.82.07) and confirmed cleanup. Notebook saved at `external_runs/colab-smoke/codex-1795322044-03d4b7-log.ipynb`. No engine source or lexicon was uploaded. NASPA licensing pages describe developer/community license routes but do not establish this project's permission for ephemeral cloud processing; verify before upload. Next: Linux build/panel/helper telemetry preflight, then a separate fresh competitive registration on 20297485 only after runtime and data-rights gates. M794 remains the latest valid competitive screen and failed advancement.

2026-11-22 / M811: Packaged only an explicit source allowlist (162 files; SHA-256 d24fb7a9f79f681c374c96eb1ec74db76bac974fea587d1ed96e8304e7535734) and ran on requested T4. The first call lost its kernel connection without results; retry completed. Python 3.13.16, Rust/Cargo 1.99.0 and Go 1.27.2 were recorded; native maturin release build/import and EX-043 --help passed. Helper build against public Macondo v0.13.9 failed because the pinned helper requires context-bound InferenceDiagnostics and LastInferenceDiagnostics APIs. Go's implicit module fetch brought the Macondo data tree into the transient runtime (17 files, 29,935,886 bytes, including two ONNX models), outside the frozen M811 scope. Plugin cleanup confirmed. No project NWL23, game, or seed used. Classify as protocol/dependency failure; no strategic result. Do not repeat implicit Macondo downloads. Next preregister an audited source-only dependency build or resolve rights. See M811 disposition/checkpoint.

2026-11-22 / M812: Registered a source-only Macondo helper build after M811 exposed the context-bound dependency and implicit module-data transfer. Local comparison found exactly two changed Macondo source files. Packaged 220 hash-manifested files (211 non-test Macondo Go files; 818,541 bytes; SHA-256 7d0882eb05e01f4642121b53f14f16005c330551d33abacd87df25e9c35404d6), no data/model/lexicon/binary/test fixtures, GPL license included. First remote attempt exposed a relative replacement path bug; fixed runner path only and repeated the same archive. Go 1.27.2 on requested T4 resolved Macondo v0.13.9 locally and compiled helper with CGO_ENABLED=0; no Macondo module download. Binary SHA-256 c7cad4ea9a4a733d4441daa38c28189e325da4bb2c99f41d20f1218ff476706f. Cleanup confirmed. No helper invocation, NWL23, match, game, or seed. This closes source build only; cloud rights and panel runtime/CPU telemetry remain. See M812 disposition/checkpoint.

2026-11-22 / M813: Preregistered POSIX process CPU/lifecycle telemetry. Implemented wait4-based per-child CPU collection, Linux procfs watchdog, timestamp mapping to the existing FILETIME-shaped fields, and temp-file stdout/stderr capture; Windows path retained. WSL2 CPython 3.13.18: output/hash parity, wait4 versus /usr/bin/time within 0.03s, 0.20s CPU watchdog, two concurrent isolated children, timeout/reap, and exit-7 trace passed. Windows CPython 3.13.14: direct parity, frozen M775 spinner CPU cap, and timeout passed. Fixture corrections are recorded in disposition; no registered threshold changed. No games, Macondo/lexicon assets, or seeds. See M813 disposition/source freeze and external_runs/M813.

2026-11-22 / M814: Preregistered and passed asset-free Linux helper launch through M813 POSIX telemetry. Reused the exact M812 Macondo source-only archive and packaged 126 Mitsake Python source files only (293,395 bytes; archive SHA-256 365b3e57f86dce50673ff41a6c170fe5156cf4b2231c79a316d1e5984a6aa491). Requested T4 / Go 1.27.2 built helper with local Macondo replacement; ordinary Go dependencies downloaded but no Macondo module/data. One no-argument launch returned status 1 and the expected required-CGP diagnostic in 0.0113s; telemetry hashes, timestamps, CPU and timeout fields passed. Cleanup confirmed. No CGP, lexicon, game, match, or seed. This does not test a full panel or resolve NWL23 cloud rights. See M814 disposition/source freeze/checkpoint and external_runs/M814.

2026-11-22 / M815: Audited local NWL23 provenance/decision records and NASPA primary pages. Local attribution/export/alignment records establish source and intended engine-development use, not cloud-processing terms; no license agreement, receipt, or correspondence was found in repository paths searched. NASPA NWL2023 page invites free-software developers to include the list with credit and contact NASPA for details, but does not state whether this project's grant covers ephemeral Colab or a Macondo-derived KWG. No message sent; no lexicon transferred or seed used. Await existing license record or owner scope clarification. M794 remains latest valid competition; champion/defaults unchanged. See experiments/M-815_nwl23_cloud_rights_audit.md and official NASPA links in that note.

2026-11-22 / M816: Registered and completed local bagless endgame action-alignment diagnostic on eight fresh 7-10-tile states. Pinned Macondo v0.13.9 SIMMING decisions agreed with treatment 6/8 and default 4/8; all moves legal and treatment had no fallback (depths 4-6). Treatment mean decision wall/CPU 3.954/3.848s versus 0.160/0.152s control, about 24.7x wall. Macondo averaged 0.958s wall and 9.945s CPU, using its source-default runtime.NumCPU() endgame workers on a 16-logical-CPU host. Not worker-matched, not exact-optimality or competitive-strength evidence. No match, external transfer, or official seed. Next investigate default-off parallel root continuations with parity and CPU gates. See M816 disposition/source freeze/artifact manifest/checkpoint and external_runs/M816.

2026-11-22 / M822: Reimplemented the pinned Macondo/MAGPIE conservation-aware greedy leaf independently, with a 65,536-entry decision-scoped score-pair cache. Release build, two focused Rust tests, 10 focused Python tests, and preflight passed. Fresh local seeds 8220101-8220109 yielded eight eligible positions. Both width24 arms matched local pinned SIMMING 6/8 and chose the same root action 8/8; median depth 6/6, fallbacks 0/0. Treatment geometric paired CPU/wall ratios were 1.468/1.475, failing the preregistered +1 agreement gate. Independent post-run scan found all opponent root racks had zero stuck face score. No strength claim or defaults changed. M823 preregistered the source-derived exact cross-set shortcut with full-generation fallback. See disposition, checkpoint, and external_runs/M822.

2026-11-22 / M823: Native fast-scan fixture and preflight passed. Collector reached fresh positions but failed at pair zero after both legal arm actions returned: KeyError for missing SearchStats value. No outcomes/Macondo calls; retire seeds 8230101-8230120.

2026-11-22 / M824: Added bagless leaf-value telemetry and corrected collector. Fresh seeds 8240101-8240109 yielded eight states. Same-depth parity 7/7, one extra treatment depth, fallback 0/0; CPU ratio 0.9687 missed <=0.90. Roots all had zero stuck score.

2026-11-22 / M825: Shared packed cross masks per greedy-leaf state. Release build, focused native tests, ten Python tests, and preflight passed. Eight fresh states: same-depth action/value parity 8/8, CPU ratio 0.8585, median depth 6/6, fallbacks 0/0. Local efficiency gate passed, no strength inference. Root stuck score was zero throughout. Post-freeze guard compatibility correction awaits verification. M826 preregisters positive-stuck states against local SIMMING.


2026-11-22 / M826: Corrected shared-mask deadline-guard path passed focused release Rust test; release extension rebuilt; ten focused Python tests and seedless preflight passed. Full frozen capture block 8260101-8260200 examined 103 eligible band states in 216.874 s and found five positive-stuck states (4,4,10,10,4 face points), below required eight. No search or Macondo actions ran. Closed as preregistered feasibility shortfall, not hypothesis falsification. Artifacts and continuation are in M826 disposition/checkpoint.


2026-11-22 / M827-M828: cross-fit control variate synthetic gates passed; preregistered fresh-root transfer test failed (raw contrast MSE 41.964157, treatment 45.497131; 1/6 roots improved), runtime 100.79s. Local NWL23 only, 6 roots, 320 common worlds each; no Macondo or strength claim. Exact dispositions and checksummed artifacts are under `experiments/M-827_*` and `experiments/M-828_*`. Current next action is M829 fixed-width Pareto support on new roots.


2026-11-22 / M829-M830: M829 stopped before outcomes on support-width integrity; seed frame retired. M830's bounded seedless preflight passed after two protocol amendments; fresh 6-root evaluation completed in 188.8s. Pareto treatment/control selected identical moves on all six roots (verified action-identity hashes), with zero validation difference and 3.40x median support-preparation time. M830 gate failed. Next M831 is fixed blank-count stratification with exact hypergeometric weights, synthetic falsification first. See `experiments/M-829_disposition.md`, `M-830_disposition.md`, and `M-831_research_slate.md`.


2026-11-22 / M831: exact blank-count stratification synthetic test completed with finite-bag probability/sampler checks and deterministic replay. At 64 worlds, aligned contrast-MSE reduction was 13.33% (gate 15%); regret gain +0.014386 with 95% interval [+0.010436,+0.017970]. Null regret penalty +0.002368 (interval [+0.000378,+0.004524]); misspecified family improved; max bias 0.00739. Runtime 298.708s of 300s. No real roots, Macondo, or strength claim. Next M832 adaptive allocation across blank strata using action-contrast dispersion; external source mechanism and limits are archived in `M-832_research_slate.md`.


2026-11-22 / M832: Preregistered adaptive blank-stratum allocation synthetic test passed all gates. Aligned contrast-MSE reduction 31.01%; regret gain CI [+0.01359,+0.01915]; null penalty +0.00243; common-mode allocation TV 0.08327; maximum absolute bias 0.00329. 9,000 progress rows, runtime 75.93/300s; frozen hashes validated. No real-root or strength inference. See experiments/M-832_disposition.md; next preregister an independently held-out fresh-root transfer diagnostic.


2026-11-22 / M833-M834: M832 adaptive blank-stratum allocation did not transfer to M736 depth-two values. M833 low-bag six-root result: 0.239% MSE reduction, 1/6 roots improved, sparse active strata. M834 fresh opening eight-root result with all three strata active: 0.668% worse MSE, 3/8 improved, 0 roots with worse mean reference regret, bootstrap interval [-0.254,+0.248], runtime 1885.94s. Exact allocator closed for this kernel; no strength/default change. Two M834 resource stops and the omitted preregistered secondary dispersion statistic are documented. Next M835 distinct-family slate.


2026-11-22 / M835-T1: Preregistered then source-froze a pure research-only exchange posterior and independently enumerated physical-tile oracle. Exact full-distribution equality held for every legal exchange action across five frozen pools; focused suite passed 6/6 in 5.15s. No Macondo, seeds, NWL23 runtime data, or agent integration. This validates the posterior only under a uniform legal-exchange action prior. Next M836: preregister a synthetic policy-mismatch robustness experiment and decide whether public exchange evidence remains useful beyond its matched generator. See `experiments/M-835_disposition.md`.


2026-11-22 / M836-M837: M836's synthetic output is quarantined because its required v02 pre-run freeze command failed even though the chained script ran; preserve exploratory values only. M837 attempt 01 retired before any value calls after tuple/list identity mismatch. Fresh attempt 02 passed source/cohort integrity and completed six roots. Tail-risk support changed membership but selected identical actions 6/6; held-out value and regret deltas were zero. Total 56.65s. No Macondo, official seed, cloud or production changes. The exact overlay is closed for this tested regime.


2026-11-22 / M838: ISMCTS synthetic strategy-fusion witness completed. Shared-information search chose the exact action 32/32 in balanced, skewed, and revealed conditions; determinization chose the unimplementable fused action 32/32 in the ambiguous balanced case. The raw result gate flag was wrong because its metric map used the shared-oracle action count for the baseline; a pre-frozen postrun audit applied the explicit preregistered action gates, leaving raw results intact. Runtime 5.20s. No Scrabble data or seed. Next M839 is a fresh local Scrabble feasibility test, not a strength claim.

2026-11-22 / M839 started: Read the current mission/policy, preserved existing dirty work, and audited the relevant M683/M688/M694/M742 failures to avoid repeating root-only key tests or the old broad runtime panel. Registered a distinct three-family slate and local transition diagnostic before fixture generation. Focused pre-run checks pass (2 tests); combinatoric preflight counts 720 physical assignments, 27 duplicate-token outcomes, exact mass 1, and confirms no seed/NWL23 game was touched. Next create a source/lexicon freeze, verify it, then execute only the registered local seed scan and bounded oracle. No Macondo/official seed or product integration.

2026-11-22 / M839 closed: formal source preflight passed, but the registered fixture acquisition exceeded 60s and had no durable progress. The parent interrupted the live process after >90s. The cap was cooperative between turns and did not preempt synchronous action generation. No fixture or hidden-world value exists. Retire all 8391001-8391010; no M839 outcome inference. Exact continuation is a distinct-family three-candidate slate; Search streak is two. See disposition/checkpoint.

2026-11-22 / M840 registered: generated a three-family slate after M839; Search family streak was two, so selected Belief. Preregistered an exact persistent latent exchange type posterior versus a type-reset model, one-observation equality control, 144 synthetic episodes, exact physical-instance posterior oracle, Brier threshold, and resource cap. New policy mechanisms differ from M836's exploratory configs. External primary sources reviewed: Richards & Amir (IJCAI 2007) and Hoang & Low (IJCAI 2013); transfer is limited to Bayesian hidden-rack evidence and persistent parametric type. No NWL23/Macondo/seeds used yet. Next implement, focused-test, freeze, then execute only seeds 8400001-8400144.

2026-11-22 / M840 closed: 4 focused tests passed; frozen source hashes valid; formal preflight passed; 144 synthetic episodes completed in 22.46s. Exact persistent/reset posterior matched the independent physical-instance oracle on all 194 unique cases; one-observation null exact. Brier reduction 0.0435%, below 5%; persistent lower in 2/3 pools. Type posterior averaged 0.5176. Frozen action-preference mismatch prior mass was 2/15, 29/120, and 0 by pool. Keep posterior math as verified stepping stone, reject this policy pair's predictive benefit, do not tune or reuse. No external/competitive data. Next slate should account for M839's unenforced cooperative cap and preserve open-ended algorithm search.

2026-11-22 / M841 registered: selected a seed-free parent-process watchdog diagnostic from infrastructure, evaluation, and search candidates. The fast-child and blocked-child gates are frozen; code/tests are not yet frozen and no child has run. This addresses the concrete M839 problem but makes no algorithm/strength claim. M840's exact filter remains a verified primitive with a failed 5% Brier gate. Next implement/focused-test M841, freeze, then run its synthetic controls. No NWL23, Macondo, seeds, or production changes.

2026-11-22 / M841 closed: all eight frozen synthetic direct-child watchdog gates passed; blocked child reaped at 1.010s. No game/seed/strength evidence.

2026-11-22 / M842 closed: fresh fixture at 8421001/ply34; exact audit hit 120s parent cap, no public state/values persisted; child reaped. Retire 8421001-8421010.

2026-11-22 / M843 closed as protocol-invalid exploratory: three focused tests passed and finite examples matched exact oracle, but formal runner executed before source freeze. Preserve VOI code/output, do not treat as confirmation; next experiment needs fresh data and freeze-first order.

2026-11-22 / M844 closed: frozen local play-choice posterior worker emitted no output before the 30s parent timeout and was reaped. No predictive value computed; hypothesis unadjudicated. Do not rerun or extend. See manifest and child lifecycle. Next M845 three-family slate.

2026-11-22 / M845: Completed the diversity slate and M844 candidate novelty correction. Candidate A (selected for M846 Tier 1 only): main-diagonal canonicalization of the exact-search TT key; first verify the automorphism, including word order, premium layout, blank identity, action sets, and exact values. Candidate B: QD whole-game program synthesis (defer; M669/M730 precedent and weak/failed transfer). Candidate C: shared-information search (defer; M838 synthetic pass, M839/M842 resource failures). Primary source recorded in the slate. No M846 code, tests, fixtures, NWL23, Macondo, or seeds used.

2026-11-22 / M846 closed: frozen attempt 03 passed synthetic parity/value checks and the 10% symmetric-node gate (32.086% reduction). Asymmetric fixture had identical nodes. This is exploratory because code preceded detailed prereg; no speed/strength claim. Protocol/runtime/harness failures from attempts 01-02 remain archived. M847 is preregistered before implementation to test fresh reachable bagless transfer and process CPU; local seed frame 8471001-8471032 is reserved only for that capture.
2026-11-22 / M847 closed: supervised capture reached 8/8 fresh reachable bagless states in 24.51s; comparison finished 8/8 in 18.10s. Exact values/actions and legal transitions matched. Every board was asymmetric under transpose; node counts were identical on all eight, failing the 4/8 node-reduction gate. Process CPU had 15.625ms quantization and one zero-duration treatment call; its geometric ratio is unreliable. No strength inference or defaults/champion change. Cohort/source and pair artifacts are frozen; do not rerun. Route M848 to a preregistration slate across three distinct families.
2026-11-22 / M848 slate: compared Evaluation, Opponent policy, and Belief mechanisms after the Search-family streak reached two. Selected M849 exact late-game objective disagreement using terminal spread vs win/loss utility. Quackle documents score/tile-conditioned win-probability lookup over simulated futures; transfer is a hypothesis because its table is self-play calibrated. No seeds/data/code yet. See M-848_research_slate.md/.json.
2026-11-22 / M849 closed without objective evidence. Attempts 01/02 were a zero-test selector and embedded Python startup failure. Attempt 03 entered the test but hit 60s. Audit found the in-memory fixture reused M846, violating M849 provenance. Preserve artifacts; no Tier 2, no retry. M850 slate compared Search/Belief/Evaluation and selected M851 sampled Scrabble information-set search: share decision statistics across sampled hidden worlds keyed by observable state. See M849 disposition and M850 slate.
2026-11-22 / M851 Tier-1 pass: 12 focused tests passed under the 30s watchdog after correcting a pre-launch relative executable path. The synthetic key shares hidden rack/bag partitions with the same public view, keeps observable changes distinct, and the without-replacement sampler conserves counts/replays. This is not a game search or Scrabble transfer result. M852 three-family slate selected M853 sampled information-set search on fresh local reachable states; see M851 results and M852 slate.
2026-11-22 / M853 capture closed as implementation defect: all 32 local seeds 8530101-8530132 were invoked; zero eligible roots because `game.turn` (0/1 side ID) was compared to >=4 instead of the loop ply. Capture exited 2 in 126.9s, no parent timeout, no rollout. Retire block; no algorithm inference. A continuation needs a pre-registered same-family correctness exception and fresh local seeds.
2026-11-22 / M854 protocol stop: the source predicate repair passed its two focused checks, but the worker retained hard-coded seeds 8530101-8530132 and captured eight roots from retired seeds 8530101-8530108. Quarantine captured positions; do not inspect/use. No rollout. Reserved 8540101-8540132 was never invoked and is retired. Future repair must bind seed arguments/config to reservation and assert at runtime.
2026-11-22 / M855 completed after the documented M853/M854 protocol repairs. Fresh local seeds 8550101-8550108 yielded 8 roots; 128/128 determinized two-decision rollouts passed integrity and reached a future own turn. All 128 future observable keys were unique (128 shared groups, 128 determinization nodes); 0/8 roots met the cross-hidden-rack merge gate. Capture/rollout parent times 25.92/52.44s. This is a narrow one-reply Greedy feasibility failure, not general ISMCTS falsification or strength evidence. M794 remains competitive baseline; next slate must leave Search family. See M855 result/checkpoint.

2026-11-22 / M856 slate selected fixed-tail CVaR of continuation spread for M857 Tier 1 after a three-family comparison. No code, game data, or seeds yet; exact oracle and lead/trail counterexamples required. See experiments/M-856_three-family_slate.md.

2026-11-22 / M857 preregistered a seed-free discrete-CVaR mechanism test. The treatment fixes tau=.25 and selects tail direction by observed score margin; fractional-tail arithmetic at .30 is an oracle edge case, not a tunable treatment. Exact fixtures/gates are frozen in the preregistration. Next implement, source-freeze, and run once.

2026-11-22 / M857 closed Tier-1 mechanism pass: 20 focused tests, 1.475s, exact oracle/mechanism gates passed and frozen hashes matched. Synthetic only, no Scrabble strength. Next action is a separately preregistered fresh local position-transfer study with common worlds and mean-spread reporting. See M857 result artifacts.

2026-11-22 / M857 selection correction: selected CVaR mechanism already exists as margin_cvar25 and M630/M631; M857 test remains valid arithmetic only. Do not continue the transfer. The next action is M858 three-family slate with code-symbol/experiment-history audit.
2026-11-22 / M858 selected M859 after audited three-family slate: exact finite sequential computation planning, distinct from one-step M412/M691 and single-signal M843. Prior-art amendment records independent query randomness. M859 source and oracle implemented; freeze hashes before running exact tests once. Tier 1 only, synthetic and no strength inference.
2026-11-22 / M859 Tier 1 passed after amendment02 repaired the malformed-query test fixture only; initial v01 failure and correction remain recorded. Corrected freeze v02 passed 4 tests and exact generator, all 12 adaptive policies matched independent oracle, dynamic 1 vs myopic/static 3/4, null 1/2, 1.622s. No Scrabble transfer/strength. Next M860 three-family slate.

2026-11-22 / M860 preregistered targeted OOS vs untargeted outcome-sampling MCCFR on fresh finite nonlocality game. Tier 1 only; implement isolated estimator/oracle/tests, freeze before one bounded run. No game/benchmark seeds, Scrabble data, strength evidence, or production changes.

2026-11-22 / M860 freeze v01 registered before execution. Python 3.13.14; exact frozen source hashes and reproduction commands in experiments/M-860_oos_source_freeze_v01.md. Next execute focused tests and one runner under the combined 30s cap; stop on mismatch/failure/timeout; no retries.

2026-11-22 / M860 closed: four tests passed; runner under cap; effect-size gate and independent-integrity coverage incomplete. Result is exploratory, not a Tier-1 pass. No production/default/champion change. Preserve output and do not reuse streams. Next M861 is a fresh non-Search family slate.

2026-11-22 / M861 slate and preregistration completed after archiving M860. Selected Belief/POMCP history-tree planning; no code execution yet. Exact noisy/perfect/null oracle and leaked-state control frozen in preregistration. Next implement isolated prototype, review, hash/freeze before tests or runner.

2026-11-22 / M861 source freeze v01 registered before execution. Hashes, commands, output directory, and Python 3.13.14 are in experiments/M-861_pomcp_source_freeze_v01.md. Execute focused tests then one runner under 30s; stop on any mismatch/failure/timeout; no retries.

2026-11-22 / M861 v01 source hashes matched; tests stopped at 3 passed/1 failed due float representation only, before runner. Failure retained. Amendment01 and fresh seed block recorded; v02 frozen. Next run tests and runner once under 30s.

2026-11-22 / M861 v02 runner exited pre-trajectory with NameError; preserved logs and retired attempted seed block. Amendment02 and v03 hashes recorded. This is the final permitted source attempt; run once under 30s and stop on failure.

2026-11-22 / M861 completed as a finite mechanism pass under v03; v01/v02 stops preserved. All seven gates passed, no source change after freeze, combined run 18.712s. Root value bias in noisy SAMPLE arm is a concrete anomaly, not a gate failure. Next M862 three-family slate on root allocation; no Scrabble claim.

2026-11-22 / M862 three-family slate refined after external primary-paper audit. Selected paired-world SR-MCTS, combining tree-aware max-min elimination with common-random-number coupling; explicitly outside the source guarantee. Next preregister a fresh exact tree with aligned, null, and heterogeneous covariance controls before implementation.

2026-11-22 / M862 preregistration and source freeze v01 completed before test/runner. Exact table, all controls, caps, source assumptions, and fresh split seeds are in the vault. Next run hash check, four focused tests, and one runner under 30s; no repeats.

2026-11-22 / M862 source freeze v01 superseded before execution when review found reward-support comparison was not automated. Amendment01 added exact support/bounds audit; v02 frozen. No test or seed has yet run. Execute v02 once, no retries.

2026-11-22 / M862 v02 stopped pre-run on eliminated-subtree reporting bug; frozen output preserved; no runner streams touched. Amendment02 and fresh labels recorded, v03 frozen. One final permitted run under 30s.

2026-11-22 / M862 disposition: no algorithm result; final source attempt failed only in exact float diagnostic assertion before runner. All source snapshots and failed outputs preserved; no run seeds consumed, no retry authorized. Next M863 Evaluation-family slate addresses M861 root-value bias with cross-fitted held-out estimates.


2026-11-22 / M863 three-family slate selected Evaluation: freeze adaptively selected continuation policy then measure on independent outcomes. External mechanisms: Double Q-learning and adaptive holdout; no source code copied. M827/M828 feature-control-variate cross-fit failure recorded as adverse prior evidence. v01/v02 hash checks stopped before tests; v03 source hashes passed, focused tests 2/3 due a frozen work-count assertion defect. Runner never started; no registered data consumed. M863 untested and closed without repair/replay. Next M864 three-family slate.


2026-11-22 / M864 completed the required three-family slate after M863's pre-run verification stop. Root support/QD selected over Belief-mode stratification and distributional search backup because M819/M821 provide fresh narrow support-omission evidence; M740's QD attempt never reached its mechanism test due source-fixture infeasibility. The proposed M865 must prove deterministic legal-root feasibility before collection and cannot reuse M740 cohorts. No M865 seeds/source frame reserved. M863 is infra-only and does not advance/reset family streak.


2026-11-22 / M865 feasibility-only execution: all 13 frozen source hashes matched; 4 focused tests passed (1.302s); runner completed 264 local seeds 8651001-8651264 in 582.832s, status FRAME_EXHAUSTED. Only 24 eligible roots; even/odd descriptor coverage 3/4 with 3 shared cells, below preregistered 16. No root states or values were persisted, so QD remains untested. Retire consumed feasibility labels and cancel unused conditional source frame 8652001-8653200. Do not widen or relax; next M866 slate.


2026-11-22 / M866 three-family slate selected M867 Data-family source population test. Fixed profiles GG/GH/HG/HH are balanced across even/odd seeds, paired against fresh GG controls. The test is only whether policy-source diversity broadens descriptor coverage; no root state or value output. PSRO is transferred only as a population-sampling idea, not as an equilibrium algorithm. M865 remains a low-coverage source failure; do not use its rows.


2026-11-22 / M867 completed: 256 paired local games, 639.581s, all rows complete and profile-balanced. Policy mixture gate failed (1 shared parity cell treatment vs 2 control; union 4/4 identical; eligible 10/128 vs 9/128). No root states or values retained. Retire labels 8661001-8661128. Do not expand/replay; next M868 three-family slate must choose a materially different source method.

2026-11-22 / Post-run audit corrected M865 interpretation: >=16 common descriptor cells were impossible (maximum 9 from tile conservation/world support/play bins); occupancy dimension is constant. M865's observed counts remain descriptive, but source-coverage inference is withdrawn; classify as protocol/design failure and leave QD untested. M740 used same impossible threshold (separate fixture failure remains). M867's lower >=4 gate was attainable and its registered fixed-population result remains. M868 slate selected seedless goal-conditioned reachable-trajectory witness search for M869 Tier 1; next inspect engine APIs, prove descriptor support and information boundaries, then preregister/freeze before any games. No seeds used, no strength evidence, champion/defaults unchanged.

2026-11-22 / M869 preregistered and v01 frozen before tests/data. The selected trajectory-search mechanism was refined after adversarial review into phase-conditioned policy-program QD, a structural change from M867's fixed profiles. 64 discovery and 32 held-out local seed labels; paired Greedy controls; <=9 descriptor cells; >=3 and +1 held-out coverage gate; 600s cap. Exact interval/token seed audit passed. Source/import/test/NWL23 hashes and commands are frozen in `M-869_qd_policy_source_freeze_v01.md`. Next verify hashes, run only `test_m869_qd_source.py`, then if it passes run the frozen runner once. No results yet.

2026-11-22 / M869 source freeze v01 was superseded before tests or seeds after pre-run review: the policy genome needed an explicit public bag-threshold phase switch, output needed durable per-arm logging/status, and the QD genotypes needed preservation. Amendments 02/04/05 record these changes; v02 hashes final implementation/tests/import closure and preregistration. Exact seed-range audit passed. No tests or game labels invoked. Next: verify all v02 hashes, run focused tests once, then frozen runner once only if tests pass.

2026-11-22 / M869 source freeze v03 supersedes v01/v02 before any test/seed execution. Final amendment specifies compact early-stop statuses and preserves the genotype/descriptor/archive lineage needed for the QD memory. Exact code, tests, import closure, and NWL23 input hashes are in `experiments/M-869_qd_policy_source_freeze_v03.md`; no game data yet. Next recompute all listed hashes, then run only the focused test module once; runner only if all tests pass.

2026-11-22 / Pre-test command resolution stop: the v03 focused-test path used `..\\.venv` from `mitsake/`; PowerShell reported command not found, so pytest did not launch and no seed/game was invoked. Preserve v03. Freeze v04 corrects the path to `.\\.venv` from the same working directory; code/protocol/hash inputs are unchanged. Next re-audit v04 hashes and run the focused test once. No result inference.

2026-11-22 / M869 closed at registered INITIAL_ARCHIVE_EMPTY stop. All 18 hashes matched; focused 8/8 in 8.36s. Runner 136.029s: 32 paired discovery seed identities/64 games; 8 treatment programs yielded 0 eligible roots, Greedy controls 2/32 in two distinct cells; no initial archive, children, or held-out execution. Event audit passed schema/count/completion/digest. Retire full 8691001-8691096, including unused labels. No QD efficacy/strength inference. See result/disposition/seed-retirement/checkpoint. Next compare Root bootstrap, uncertain-QD compute allocation, and Belief support search in M870 three-family slate.

2026-11-22 / M870 three-family slate completed after M869 initial-archive failure. Selected a direct new-seed Greedy steppingstone for QD policy search over uncertain-QD resampling and belief/action-disagreement source targets. Selection is based on M869's 0/32 treatment vs 2/32 control bootstrap observation; M869 data/labels remain retired. M871's primary endpoint must require offspring-generated held-out source coverage above matched Greedy, not merely Greedy archive initialization. After M871, rotate family for M872.

2026-11-22 / M871 preregistration and source freeze v01 completed before tests/seed execution. Exact Greedy parent, eight public-threshold late-phase mutations, Jeffreys descriptor-rate archive, 64 bootstrap/32 mutation-control/64 held-out identities, feasible <=9 descriptor gate, and 900s cap are frozen. Seed range collision audit passed. All 19 source/import/test/lexicon hashes are in M-871_greedy_seeded_qd_source_freeze_v01.md. Next recompute hashes, run focused tests once; run one-shot panel only if all pass. No test/game rows yet.

2026-11-22 / M871 v01 stopped before any game: all 19 hashes matched; focused tests 6 pass/1 fail because replay test called `_play_program` with an extra positional argument (test harness defect). No game seed/runner/output invoked. Frozen rule retires full range 8711001-8711160; no repair/replay on v01 labels. Preserve artifacts. Next only through a pre-execution correctness amendment and wholly fresh audited seed block; algorithm unchanged/unadjudicated.

2026-11-22 / M871 v02 protocol failure: focused tests passed 7/7 (6.55s), and all 21 frozen hashes matched. The runner nevertheless used hardcoded retired v01 seeds 8711001-8711160 after Amendment 06 reserved 8712001-8712160. Provenance-only audit: 256 complete rows, expected stage counts, wrong seed ranges. Do not inspect/use candidate outcomes; quarantine raw output and close INVALID_PROTOCOL_SEED_BINDING with no algorithm inference. Retire 8712001-8712160 too; no M871 retry. M872 slate selected a seedless Runtime reservation-bound guard, distinct from the two Root experiments. See M871 disposition/retirement and M872 slate.

2026-11-22 / M872 reservation-bound seed guard passed its frozen seedless suite: five hashes matched before/after; 8/8 tests in 0.23s. Rejected stale/mismatched schedules and duplicate/unauthorized slots before factory use; consumed reservations remain consumed after factory error. This validates the helper only. No seeds/data/strength result; runner integration remains mandatory. Root streak remains two.

2026-11-22 / M873 three-family slate selected Belief active identifiability sampling over Search 1-PEG and Compute best-arm stopping. M840's weak action disagreement motivates selecting information-rich public states instead of tuning the same posterior. Next audit M840/M844 implementation and prior art, preregister held-out proper-scoring tests and integrate M872 guard. No seed reservation. See M873 slate.

2026-11-22 / M873 Tier 1 closed PASS at finite-model level: 12/12 tests in 0.19s, six hashes pre/post matched. Expected information scoring and rack-marginalized style posterior matched independent exhaustive references. No Scrabble transfer or strength result. Next audit reachable public-state runtime, then preregister discovery-only active-context selection vs matched random held-out scoring; integrate M872 guard before any fresh labels.

2026-11-22 / EX-286 closed: 20/20 valid states; expected-work ratio .9761 and CPU ratio .9890 passed, realized completed-root-work ratio .8234 failed. Agreement 7/20 treatment vs 5/20 control, cluster interval [0,+25] points; advancement gates failed. All source/output hashes matched. Labels 2860101-2860110 retired. No strength/default/promotion claim. Current route is pinned integration-efficiency work; no EX-287 or discovery experiment. See disposition and close checkpoint.
2026-11-23 / EX-250 stopped at registered synthetic fixture-eligibility gate. v01 stopped before import/data; amendment01 fixed direct-script import and v02 was frozen before execution. 32 views/96 pairs completed with no paired mismatch or cap hit, but only 10/32 had legal roots/reuse (24 required). The 0.915 all-row ratio and [0.863,0.967] cluster interval are descriptive only, not an efficacy estimate. No official seeds, NWL23 assets, Macondo, strength result, or defaults changed. See EX-250 preregistration, v02 freeze, result JSON, disposition, and checkpoint. Do not reuse/re-run; continue permitted source/correctness work pending host/rights resolution.

2026-11-23 / EX-251 completed its preregistered fresh eligible-opening diagnostic. 32 positions selected solely by legal-root availability; 96 pairs; no move/trial/cap mismatches; cache-reuse criterion passed 32/32. Geometric treatment/control decision-wall ratio .783479, position-cluster bootstrap 95% [.767092,.799130]. Both local diagnostic gates passed. Synthetic 12-word opening only, no strength or NWL23/Macondo inference, no default change. EX-250's sparse fixture failure remains separately recorded and its cohort was not reused. See EX-251 result/disposition/checkpoint.

2026-11-23 / Resumed asset-free verification after the user directed continuation. The installed Python/Rust path passed 	ests/test_depth2_rollout.py -k movegen_context_cache: 1 passed, 109 deselected, 0.98s. Combined with Rust cargo test --lib movegen_context (9 passed), this reconfirms cache-off/on output, opt-in configuration, cache reuse in serial legacy max-score replies, blank/crossing parity, and deadline behavior. This remains correctness evidence only; no strength data or production-default change.

2026-11-23 / EX-256 passed its frozen asset-free mechanism gate. Incremental child context matched full rebuild over 67 synthetic occupancy transitions; best-move output parity passed; release context-construction geometric mean ratio 0.11495 (8.70x), 10k operations/fixture/repeat. No actual search integration or strength result. Next preregister isolated serial depth-2 integration with end-to-end synthetic-decision timing; no licensed assets/seeds until gates clear. See EX-256 artifacts.

2026-11-24 / EX-257 disposition: the frozen serial depth-2 incremental-context treatment passed exact max-score/count and cache-accounting parity (Rust 12/12; Python/native 1/1) but failed the complete-work timing gate. Treatment/control geometric mean was 1.015016, above the registered maximum 0.90; release batch took 0.51s. No seeds/assets/strength result. Eager pre-priming was removed from search after results; post-removal Rust and Python/native regressions passed. Do not tune/repeat. Full strength remains contingent on reliable host and NWL23 rights. See EX-257 artifacts/checkpoint.