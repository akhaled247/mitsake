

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

## M-440–M-444 - Rack mobility mechanism and native cost (2026-11-12)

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

## M461–M462 (2026-11-12)

M461's baseline-first-preserving K=32 two-ply order reduced nodes but failed runtime and tail gates; K=8 was neutral. M462 tested root PVS on the 36 reused M458 development positions. Exact/legal parity passed; wall GM .766, node GM .735, 15/18 groups faster, maximum group ratio 1.30. Frozen development gate passed. Next collect fresh validation states and evaluate PVS vs baseline without reuse. Defaults/champion unchanged.


## M463 (2026-11-12)

Fresh 20-game validation cohort completed and audited (19 eligible exact positions across 14 groups). Root PVS preserved exact utilities/legal moves and passed timing gate (wall GM .851, node GM .823, 12/14 groups faster, max group 1.089). This is not playing-strength evidence. Next: preregister PVS for the budgeted exact solver and test completion/choice quality at equal deadlines.

## M465 (2026-11-12) — Fresh bounded PVS validation

Collected 60 fresh games (seeds 20267705–20267764), audited 94 eligible positions in 45 game groups, and completed the fixed three-budget analysis in 153.647s. All legal/exact checks passed. PVS completed 50/48, 67/63, and 83/80 positions at 100/300/1000ms; Holm p=.250/.1875/.250, so the preregistered gate failed with only 2–4 discordant groups per budget. The first analyzer launch stopped before reading outcomes due an auditor/analyzer gate-key typo; a pre-outcome erratum and copied runner changed only that lookup, leaving the frozen analyzer and freeze untouched. No Macondo screen, default change, or strength claim. M464 remains unconfirmed. See `experiments/M-465_bounded_pvs_validation_results.md` and `M-465_analysis_gate_erratum.md`.

## M466 registered (2026-11-12) — One larger bounded-PVS replication

Following M465's positive-but-sparse completion counts, preregistered a single fresh 360-game replication on seeds 20267765–20268124 (72 fixed five-game batches). The treatment, three budgets, grouped endpoint, exact sign tests, Holm correction, and hard correctness gate remain unchanged; minimum audit coverage is 200 eligible game groups. Collector, auditor, watchdog, analyzer, relevant code/runtime, NWL23, and prior M465 report are frozen (19 inputs; freeze SHA-256 `9268167481874907b9794b3496b2aed73ca9c55fb412f02ff7eecf35c8dbc238`). Script compilation, exact batch/seed mapping, and supervisor preflight passed. Collection is the next action; no outputs or outcome analysis exist yet.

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
