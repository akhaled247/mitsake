# EX-250: PVS in one-bag PEG — results

**Disposition:** activation/fidelity-inconclusive; no exploration confirm and no rung promotion.  
**Preregistration:** [EX-250 PVS PEG preregistration](EX-250_pvs_peg_preregistration.md)  
**Survey:** [M-265 Chess PVS survey](M-265_chess_principal_variation_search_survey.md)  
**Trace files:** treatment [JSONL](traces/EX-250_treatment_replay.jsonl), control [JSONL](traces/EX-250_control_replay.jsonl)

## Screen results

| Arm | Seeds | Games | Mean spread | 95% CI | Record / score rate | Cap-hit | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| PVS PEG treatment | 20264811–20264815 | 5 | −6.0 | [−68.63, +56.63] | 1–4 / .20 | .1356 | 582.0s |
| Matched EX-182 control | 20264781–20264785 | 5 | −12.6 | [−85.59, +60.39] | 1–4 / .20 | .6545 | 2333.7s |

Both screens were non-crushed and remain exploratory. Their descriptive treatment-minus-control mean difference is +6.6 points; five games per independent arm are not confirm evidence and do not clear a rung.

## Preregistered activation and fidelity gate

Treatment diagnostics recorded 59 search decisions, 17,638 PVS scouts, 37 PVS re-searches, 8 PEG finalists, **zero physical finalist worlds completed**, and **two PEG fallbacks**. Scouts exceeded re-searches, satisfying that counter invariant, but the preregistered continuation gate required at least one completed physical world and zero fallbacks. It therefore failed. The treatment did exercise PVS, but did not complete the PEG work whose value-selection effect the experiment was designed to evaluate. The preregistered outcome is an activation/fidelity stop; neither confirm block was run.

Treatment mean search time was 3,596 ms/decision against its 6,000 ms budget. The control averaged 7,055 ms/decision and hit the depth-2 cap on 65.45% of decisions. Treatment depth-2 fallback trials totaled 1,639 of 43,056 full-plus-fallback trials; control recorded 18,256 fallbacks of 60,288 such trials. Treatment exact endgame solved once (408 nodes, .041s); control also solved once (408 nodes, .041s). No rung-13 significant-win claim is supported.

## Timeline diagnosis and replay divergence

Same-seed timelines were generated for all ten completed screen games. Replay outcomes diverged from panel spreads in nine of ten games (seed 20264813 matched at −47); this degree of divergence makes move-level replay diagnostic only.

| Arm / seed | Panel spread | Replay spread |
|---|---:|---:|
| Treatment 20264811–15 | −41, +120, −47, −45, −17 | −51, +159, −47, −66, +125 |
| Control 20264781–85 | +133, −61, −19, −54, −62 | +67, −133, −4, +43, −74 |

Four treatment panel losses ranged from −17 to −47; the lone win was +120. In replay, the treatment outcomes changed sign on seeds 20264812 and 20264815 and stayed negative on the other three. Control replays also changed sign on seed 20264784. The replay traces show variable opening scores and cap hits, with no stable turn sequence that can be attributed to PVS under this nondeterministic harness. The treatment replay included opening scores such as MODELiST (90), PROCURER (67), and UPsTART (74), but those turns do not explain the panel's game outcomes reliably. No opponent-bingo causal claim is made from the divergent replays.

## Commands and provenance

Screens ran with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `--search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union`; treatment additionally used `--search-depth2-peg1-pvs`. Exact JSON artifacts are `bench-external/EX-250_treatment_screen_20264811_5games.json` and `bench-external/EX-250_control_screen_20264781_5games.json`.

Treatment timeline replay used `--max-games 5 --trials 64 --candidates 12 --rollout-depth 2 --ms-cap 6000 --peg1-pvs`; control used the same court without `--peg1-pvs`. An initial treatment replay command incorrectly combined `--peg1-pvs` with `--peg1-iterative-tt` and exited during agent construction before replaying a game; the valid PVS-only command produced the linked trace.

Both panel JSON files report git revision `24f491e0f00b1419b2217c6eb2da1fdd974bd466` (short `24f491e`). The worktree was dirty; that revision does not contain these uncommitted changes. The full Rust release build/tests and full pytest gate passed before these screens, with 466 passed and 1 skipped in pytest. No source code changed afterward.

## Seed disposition and next action

The replacement treatment screen `20264811–20264815` and control screen `20264781–20264785` are consumed. Registered exploration confirms `20264786–20264805` were not run and remain unavailable for reuse under the no-recycling rule. Guardrail `20264806–20264810` was not run and remains reserved only for that guardrail or can be abandoned. The interrupted original treatment block `20264776–20264780` remains consumed. Continue with a new, preregistered mechanism and fresh seeds starting at `20264816`; retain the post-EX-239 exploration policy and frozen EX-182 promotion court.
