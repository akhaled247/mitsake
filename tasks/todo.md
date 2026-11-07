# Todo: NWL23 Macondo elite

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) (snapshot)  
**Load rules:** [`AGENT_LOAD_RULES.md`](../ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=S-BELIEF-SEARCH-CORE|status=ACTIVE|open_tasks=1|blocked=rung13|next=M-311-LIVE-COLLECTION|last_slice=M-310-DATA-PREREG|last_gate=COLLECTION-DESIGN-FROZEN
```

**Context:** Rung 13 **BLOCKED**; lead court **EX-182**. Last phase **HALT** Track C ([`M-215`](../ai-vault-scrabble/AI_Vault/experiments/M-215_search_core_reply_cal_synthesis.md)).

**Owner decision 2026-10-31:** Complete preregistered EX-239 unchanged. After disposition, use the broader two-lane research process in [`RESEARCH-EXPLORATION-POLICY.md`](../docs/spec/RESEARCH-EXPLORATION-POLICY.md): integrated hypotheses are allowed; exploration may use up to 6000 ms/decision with bounded effort/panel time. Formal promotion remains on EX-182 and the existing significant-win confirm.

---

## Phase S-SEARCH-CORE-REPLY-CAL (complete — 2026-10-25)

All tasks **M-205–M-215** checked; M-209 **HALT** (Track C). Full task bodies: [`archive/todo-s-search-core-reply-cal-completed.md`](archive/todo-s-search-core-reply-cal-completed.md).

---

## Phase S-BELIEF-SEARCH-CORE (ACTIVE)

### Task M-232: EX-224 deterministic counter-search replies

Preregistered `EX-224_counter_search_preregistration.md`; seeds `20263981`–`20264000`, hasty guardrail `20264001`–`20264005`. Original Rust inner reply lookahead, with three score candidates evaluated against a shared sampled own refill and best immediate counter. No EX-222/223 retuning.

- [x] Pre-change full pytest, focused counter-selection/legality tests, native rebuild, post-change full pytest (427 baseline / 434 post-change passed, 1 existing skip)
- [x] SC-RUN, eligible 20-game confirm, hasty guardrail, matching timelines and results
- [x] Disposition and routing: ambiguous confirm, no promotion; EX-226 registered

### Task M-233: EX-225 legal-state depth-2 transitions

Preregistration: `EX-225_legal_transition_preregistration.md`. Fresh seeds `20264006`–`20264030` registered. Repair sampled refill order and terminal transitions through the existing native GameSnapshot kernel; exact threshold remains 6.

- [x] Pre-change full pytest: 434 passed, 1 existing skip (431.33s)
- [x] Independent native rollout witness: old Rust/Python trial -39.176 versus both rule kernels -88 (48.824 optimism); diagnostic-only binding
- [ ] Rules-oracle regressions for new legal-state kernel
- [x] Opt-in implementation, release native build, post-change full pytest (434 passed, 1 existing skip, 397.68s)
- [x] Screen, eligible confirm, guardrail, matching timelines and results
- [x] Disposition: ambiguous confirm, rung 13 remains blocked; next mechanism required

### Task M-234: EX-226 bingo-stratified hidden-rack worlds

Survey: [`M-234_bingo_sampling_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-234_bingo_sampling_survey.md). Preregistration: [`EX-226_bingo_stratified_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-226_bingo_stratified_preregistration.md). Seeds `20264031`–`20264050`, guardrail `20264051`–`20264055`.

- [x] Pre-change full pytest: 434 passed, 1 skipped (386.24s)
- [x] Deterministic lexicon-derived bingo rack classes, exact hypergeometric class mass, stratified Rust legal-state estimator
- [x] Rust tiny-bag tests for blank/duplicate patterns, exact class probability and unbiased weighted expectation
- [x] Release maturin build; Rust unit tests: 10 passed
- [x] Post-change full pytest: 434 passed, 1 skipped (385.44s)
- [x] Crushed 5-game screen (mean -53.0, 95% CI -92.45..-13.55; score rate 0.00); no confirm
- [x] Hasty-cgp guardrail, same-seed timelines and results; panel/replay divergence audited
- [x] Disposition: crushed, rung 13 remains blocked; EX-227 registered

### Task M-235: EX-227 branch-complexity clock allocation

Survey: [`M-235_chess_clock_allocation_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-235_chess_clock_allocation_survey.md). Preregistration: [`EX-227_branch_complexity_clock_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-227_branch_complexity_clock_preregistration.md). Fresh seeds `20264056`–`20264075`, guardrail `20264076`–`20264080`.

- [x] Reserve fresh screen, confirm and guardrail blocks before preregistration or code
- [x] External mechanism survey and frozen single-intervention preregistration
- [x] Pre-change full pytest: 434 passed, 1 skipped (381.65s)
- [x] Branch-complexity cap policy, focused tests (33 passed), Rust tests (11 passed), release build, post-change full pytest (435 passed, 1 skipped)
- [x] Crushed screen: mean -45.0 (95% CI -111.14..+21.14), score rate .20; no confirm
- [x] Hasty-cgp guardrail, same-seed timelines and results; effective cap saturated at 1800 ms in screen
- [x] Disposition: crushed, rung 13 remains blocked; EX-228 registered

### Task M-236: EX-228 root PUCT rollout allocation

Survey: [`M-236_go_puct_root_allocation_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-236_go_puct_root_allocation_survey.md). Preregistration: [`EX-228_root_puct_allocation_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-228_root_puct_allocation_preregistration.md). Fresh seeds `20264081`–`20264100`, guardrail `20264101`–`20264105`.

- [x] Reserve fresh screen, confirm and guardrail blocks before preregistration or code
- [x] Survey the next mechanism from Go Monte Carlo tree search and preregister one root PUCT intervention
- [x] EX-228 invalidated after timeline audit showed >96 visits (union supplied 14–16 roots); preserve artifacts and consume seeds
- [x] Register corrected EX-229 seeds before implementation; pre-change pytest 437 passed, 1 skipped
- [x] Truncate PUCT root to 12; release build, Rust 11 tests, focused tests 35 passed, post-change pytest 437 passed, 1 skipped
- [x] EX-229 screen −10.8 (95% CI −85.16..+63.56); confirm −24.2 (95% CI −80.17..+31.77), score rate .40, ambiguous; guardrail +15.4 (95% CI −56.29..+87.09)
- [x] Same-seed screen, confirm, guardrail timelines; confirm 470 turns; visit audit 226 decisions, max roots 12, max visits 96, zero violations
- [x] Disposition: corrected PUCT ambiguous, rung 13 remains blocked; continue to next external mechanism

### Task M-237: EX-230 counterfactual move-choice rack belief

Survey source: Richards & Amir, *Opponent Modeling in Scrabble* (IJCAI 2007); the mechanism combines feasible rack hypotheses with a model of the opponent's move choice. Preregistration: [`EX-230_counterfactual_move_choice_belief_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-230_counterfactual_move_choice_belief_preregistration.md). Fresh screen `20264131`–`20264135`, eligible confirm `20264131`–`20264150`, guardrail `20264151`–`20264155`.

- [x] Register fresh seeds and freeze a single hard counterfactual support filter (top 3 legal plays or within 15 points)
- [x] Survey and record external mechanism provenance; no source/data copied
- [x] Pre-change full pytest; implement posterior support filter and explicit fallback/ESS diagnostics
- [x] Release build, focused posterior tests, post-change full pytest
- [x] Crushed screen (mean -43.2; 95% CI -103.3..+16.9; score rate .40); no confirm; guardrail +77.4 (95% CI -12.8..+167.6); timelines and loss audit
- [x] Disposition: crushed, no promotion; EX-231 followed on fresh seeds

### Task M-238: EX-231 bingo quiescence disposition

Preregistration: [`EX-231_bingo_quiescence_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-231_bingo_quiescence_preregistration.md). Screen/confirm seeds `20264156`–`20264175`; hasty guardrail `20264176`–`20264180`.

- [x] Rust opt-in one-cycle extension after an opponent seven-tile bingo; release build and Rust/Python tests
- [x] Screen +24.6 (95% CI -61.43..+110.63); confirm -34.35 (95% CI -78.40..+9.70), score rate .30; ambiguous, no promotion
- [x] Guardrail +46.4 (95% CI -55.22..+148.02); screen, confirm, and guardrail timelines with bingo loss patterns
- [x] Results and disposition: extension did not clear rung 13; proceed to new mechanism

### Task M-241: EX-232 incremental cross-mask maintenance

Survey: [`M-241_incremental_crossmask_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-241_incremental_crossmask_survey.md). Preregistration: [`EX-232_incremental_crossmask_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-232_incremental_crossmask_preregistration.md). Seeds `20264181`–`20264185`, eligible confirm `20264181`–`20264200`, guardrail `20264201`–`20264205`.

- [x] Register fresh seeds and preregister the single incremental cross-mask intervention
- [x] Pre-change full pytest: 439 passed, 1 skipped (385.80s)
- [x] Incremental updater and exact parity test; release build; Rust unit suite 13 passed; focused Python tests passed
- [x] Post-change full pytest: 440 passed, 1 skipped (383.98s)
- [x] Screen +9.2 (95% CI -78.72..+97.12), not crushed; confirm -2.35 (95% CI -44.00..+39.30), score rate .50, ambiguous
- [x] Hasty-cgp guardrail -41.0 (95% CI -155.36..+73.36), score rate .60; screen, confirm, and guardrail timelines complete
- [x] Results memo and disposition: no promotion, rung 13 remains blocked
- [x] Register fresh EX-233 seeds and preregister Go progressive widening as the next mechanism

### Task M-242: EX-233 Go progressive widening

Survey: [`M-242_go_progressive_widening_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-242_go_progressive_widening_survey.md). Preregistration: [`EX-233_progressive_widening_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-233_progressive_widening_preregistration.md). Seeds `20264206`–`20264210`, eligible confirm `20264206`–`20264225`, guardrail `20264226`–`20264230`.

- [x] Register fresh seeds before preregistration and code
- [x] Survey progressive widening/unpruning in primary Go MCTS sources
- [x] Freeze one intervention: start with 4 roots, add one per 8 completed trials, PUCT within active roots, hard cap 12 roots/96 visits
- [x] Progressive widening allocator and fixed-schedule tests; release build; Rust 14 tests passed; focused tests passed; full post-change pytest 442 passed, 1 skipped (390.05s)
- [x] Screen +41.0 (95% CI -89.68..+171.68), not crushed; 20-game confirm +16.95 (95% CI -33.07..+66.97), score rate .45, ambiguous
- [x] Hasty-cgp guardrail +20.60 (95% CI -62.47..+103.67), score rate .60; all 3 timelines complete (screen, 20-game confirm, guardrail)
- [x] Result memo, loss audit, session124 checkpoint and routing updated; no promotion, rung 13 remains blocked

### Task M-243: EX-234 board-conditioned bingo-threat prior

Survey: [`M-243_board_conditioned_bingo_threat_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-243_board_conditioned_bingo_threat_survey.md). Preregistration: [`EX-234_board_conditioned_bingo_threat_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-234_board_conditioned_bingo_threat_preregistration.md). Seeds `20264231`–`20264235`, eligible confirm `20264231`–`20264250`, guardrail `20264251`–`20264255`.

- [x] Register fresh screen, confirm and guardrail blocks before preregistration/code
- [x] Survey board-specific bingo probability mechanisms and freeze one candidate-board threat prior
- [x] Pre-change full pytest: 442 passed, 1 skipped (507.74s)
- [x] Implement and test exact public-tile weighting and board-conditioned bingo feasibility
- [x] Release build, Rust/focused tests, and post-change full pytest (444 passed, 1 skipped); guardrail floors unchanged
- [x] Run screen, eligible confirm, guardrail and matching timelines; classify with mean + 95% CI
- [x] Update results/checkpoint/routing; EX-234 is ambiguous, rung 13 remains blocked

### Task M-244: EX-235 bound-aware exact endgame transposition table

Survey: [`M-244_chess_transposition_bounds_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-244_chess_transposition_bounds_survey.md). Preregistration: [`EX-235_bound_aware_endgame_tt_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-235_bound_aware_endgame_tt_preregistration.md). Seeds `20264256`–`20264260`, eligible confirm `20264256`–`20264275`, guardrail `20264276`–`20264280`.

- [x] Register fresh screen, confirm and guardrail blocks before preregistration/code
- [x] Survey chess alpha-beta transposition-table bound semantics and freeze one intervention
- [x] Pre-change full pytest: 442 passed, 1 skipped
- [x] Implement typed exact/lower/upper transposition entries in Rust exact endgame search
- [x] Validate against reference minimax and bound-probe tests; Rust 17/17, release build, focused tests 7/7, full post-change pytest 444 passed / 1 skipped
- [x] Run screen, eligible confirm, guardrail and all matching timelines; confirm is ambiguous (−6.2, 95% CI −51.50..+39.10), no promotion
- [x] Update results/checkpoint/routing; rung 13 remains blocked

### Task M-245: EX-236 history-ordered exact endgame

Survey: [`M-245_chess_history_heuristic_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-245_chess_history_heuristic_survey.md). Preregistration: [`EX-236_history_ordered_endgame_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-236_history_ordered_endgame_preregistration.md). Seeds `20264281`–`20264285`, eligible confirm `20264281`–`20264300`, guardrail `20264301`–`20264305`.

- [x] Register all fresh seed blocks before preregistration and implementation
- [x] Survey chess history-heuristic cutoff move ordering; freeze one exact-endgame action-ordering intervention
- [x] Run the EX-236 pre-change full pytest gate before code changes: 444 passed, 1 skipped (386.97s)
- [x] Implement per-solve history scores for Rust exact-endgame alpha-beta action ordering
- [x] Validate exact value against reference minimax and stable tie ordering; Rust 18/18, release, focused 7/7, post-change pytest 444 passed / 1 skipped
- [x] Run screen and guardrail with matching timelines; screen crushed (−53.6, 95% CI −123.49..+16.29), no confirm; rung remains blocked
- [x] Update results/checkpoint/routing; proceed to a new mechanism

### Task M-246: EX-237 RAVE-style rack-leave evidence sharing

Survey: [`M-246_go_rave_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-246_go_rave_survey.md). Preregistration: [`EX-237_rack_leave_rave_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-237_rack_leave_rave_preregistration.md). Seeds `20264306`–`20264310`, eligible confirm `20264306`–`20264325`, guardrail `20264326`–`20264330`.

- [x] Register all fresh blocks before preregistration and implementation
- [x] Survey Go RAVE/AMAF and freeze a sibling rack-leave sharing adaptation
- [x] Pre-change full pytest gate passed before code changes: 444 passed, 1 skipped (387.74s)
- [x] Implement direct/shared leave-value blending for final candidate ranking only
- [x] Verify physical rack-leave signatures, beta, sibling aggregation, and singleton no-op; Rust 20/20, release build, focused 46/46, post-change pytest 445 passed / 1 skipped
- [x] Screen −19.8 (95% CI −120.98..+81.38), eligible confirm −42.2 (95% CI −86.76..+2.36), score rate .30; ambiguous, no promotion
- [x] Hasty guardrail +47.6 (95% CI −16.54..+111.74); screen, confirm, and guardrail timelines complete; substantial replay divergence recorded
- [x] Results/checkpoint/routing closed; EX-238 registered on fresh seeds

### Task M-247: EX-238 independent parallel rollout batches

Survey: [`M-247_go_leaf_parallel_rollouts_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-247_go_leaf_parallel_rollouts_survey.md). Preregistration: [`EX-238_leaf_parallel_rollouts_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-238_leaf_parallel_rollouts_preregistration.md). Seeds `20264331`–`20264335`, eligible confirm `20264331`–`20264350`, guardrail `20264351`–`20264355`.

- [x] Register fresh screen, confirm, and guardrail blocks before preregistration
- [x] Survey Go MCTS leaf-parallel evaluation and freeze a four-worker independent-rollout intervention
- [x] Pre-change full pytest gate passed: 445 passed, 1 skipped (428.95s)
- [x] Implement opt-in four-worker independent rollout batches with stable reductions
- [x] Rust correctness 20/20, release build, focused Python tests 47/47, and full post-change pytest (446 passed, 1 skipped)
- [x] Screen +30.6 (95% CI -33.34..+94.54); eligible confirm -23.45 (95% CI -70.93..+24.03), score rate .25; ambiguous, no promotion
- [x] Hasty guardrail +74.0 (95% CI +2.45..+145.55); matching timelines: screen 118, confirm 474, guardrail 115 turns; confirm replay MAE 37.65, guardrail exact match
- [x] Results/checkpoint/routing closed; serial default retained; rung 13 remains blocked

### Task M-248: Monte Carlo antithetic sampling survey

Survey: [`M-248_monte_carlo_antithetic_sampling_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-248_monte_carlo_antithetic_sampling_survey.md).

- [x] Survey NeurIPS work on antithetic variates and distinguish within-candidate negative association from EX-220 cross-candidate common worlds
- [x] Register EX-239 screen/confirm seeds `20264356`–`20264375` and guardrail `20264376`–`20264380` before preregistration
- [x] Freeze one intervention: four without-replacement rack pairs per candidate, independent residual draw orders, unchanged eight-trial arithmetic mean
- [x] Baseline full pytest: 446 passed, 1 skipped (439.87s)
- [x] EX-239 preregistration written; no implementation or strength panel has run

### Task M-249: EX-239 antithetic rack-pair implementation and gates — complete

Preregistration: [`EX-239_antithetic_rack_pairs_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-239_antithetic_rack_pairs_preregistration.md). Implement `search_antithetic_rack_pairs` as a default-off Rust sampler; verify exact uniform rack marginals, without-replacement pair association, unchanged residual-draw marginals, and paired outcome diagnostics.

- [x] Implement and test the opt-in sampler without EX-238 parallel rollout batches
- [x] Rust tests 21/21, release build, focused tests 37/37, and full pytest 447 passed / 1 skipped; preserve all quality floors
- [x] Run registered screen (+18.4, 95% CI −64.12..+100.92), confirm (−22.0, 95% CI −68.84..+24.84), hasty guardrail (−12.4, 95% CI −52.43..+27.63), matching timelines, results, and disposition
- [x] No advancement: confirm ambiguous; rung 13 remains blocked

### Task M-250: Complete-game rollout survey and preregistration

Survey: [`M-250_complete_game_rollout_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-250_complete_game_rollout_survey.md). Preregistration: [`EX-240_complete_game_rollouts_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-240_complete_game_rollouts_preregistration.md). Seeds `20264381`–`20264415` registered before preregistration.

- [x] Survey Scrabble simulation and full-game rollout mechanisms; document provenance and avoid copied GPL source
- [x] Register treatment/control screens, combined 20-game treatment/control confirm, and guardrail seed blocks
- [x] Freeze full-game terminal-spread rollout treatment and matched 6000 ms EX-182 control

### Task M-251: EX-240 implementation, gates, and exploration panels

Implement the opt-in complete-game rollout package in Rust. Current hypothesis and comparison are frozen in the EX-240 preregistration.

- [x] Rust terminal full-game rollout implementation, native diagnostics bridge, court guards, and focused runtime test for terminal score margin
- [x] Release build, Rust tests 21/21, focused tests 45/45, and full pytest 448 passed / 1 skipped
- [x] Run treatment/control screens, both 10-game exploration confirm arms, and treatment guardrail; preserve all panel JSONs and 35 same-seed timeline games
- [x] Results and disposition: treatment-control difference -14.1 (95% Welch CI -89.9..+61.7), ambiguous, no discovery signal or rung promotion; guardrail did not collapse

### Task M-252: Next exploration survey and integrated package

Continue under the owner-approved two-lane exploration policy. EX-240 is disposed; rung 13 remains blocked. Survey a new mechanism, register fresh seeds before preregistration, and run a new package within the stated exploration effort/compute caps. Do not reuse the EX-240 seeds or promote from exploration evidence.

- [x] Survey CFR/MCCFR and information-set regret matching in primary sources; record transfer limits and provenance
- [x] Reserve fresh EX-241 treatment/control screen, confirm, and guardrail blocks `20264416`–`20264450` before preregistration
- [x] Preregister one integrated chance-sampled CFR+ hidden-rack response package and quality gates

### Task M-253: EX-241 MCCFR implementation and gates

Implement `search_depth2_mccfr_rack_response` as a default-off Rust chance-sampled CFR+ solver over the preregistered local Scrabble response game. The formal court and quality floors remain frozen.

- [x] Rust unit tests for regret updates, strategy normalization, and matching-pennies convergence
- [x] Legal response/transition, hidden-rack non-leakage, and deadline-fallback coverage
- [x] Release build, focused tests, and full pytest before panels (450 passed, 1 skipped)
- [x] Run both screens, treatment/control confirm arms, treatment guardrail, and all 35 mirrored timelines
- [x] Write results/disposition: treatment confirm -47.4 (95% CI -81.64..-13.16), control +7.4 (-29.86..+44.66), treatment-control -54.8 (approx. 95% Welch CI -109.06..-0.54); reject, no rung promotion

### Task M-254: ISMCTS survey, fresh seeds, and preregistration

Survey shared information-set search with availability-aware opponent actions, register a new EX-242 treatment/control panel family, and freeze one package under the exploration policy. Keep promotion on the EX-182 court.

- [x] Survey Cowling, Powley, and Whitehouse's ISMCTS mechanism and document the Scrabble transfer and limitations
- [x] Register fresh EX-242 seeds `20264451`–`20264485` before preregistration
- [x] Preregister the integrated information-set search package and gates before implementation

### Task M-255: EX-242 information-set MCTS implementation and gates

Implement the preregistered shared information-set tree with rack-legal opponent response subsets. Keep it default-off and preserve the frozen EX-182 promotion court.

- [x] Pre-change full pytest (450 passed, 1 skipped); focused UCB availability, tree-sharing, legal-response, and hidden-rack tests
- [x] Rust/Python wiring, release build, Rust 2/2, focused Python 2/2, rollout suite 28/28, post-change full pytest (452 passed, 1 skipped)
- [x] Registered treatment/control screens and treatment guardrail; treatment screen crushed (−50.8, 95% CI −175.79..+74.19), so no confirms; all 15 same-seed timelines
- [x] Results, disposition, and session checkpoint; no promotion, rung 13 stays blocked

### Task M-256: Persistent rack SMC survey, fresh seeds, and preregistration

Survey full-history opponent-rack belief propagation using sequential Monte Carlo, then preregister one treatment/control exploration package. Keep the EX-222 move-likelihood and temperature fixed; promotion stays on the frozen EX-182 court.

- [x] Survey Scrabble opponent modeling and SMC resampling; document sequential hidden-rack transition, provenance, and limits
- [x] Register EX-243 blocks `20264486`–`20264520` before preregistration
- [x] Preregister persistent history-conditioned particle filtering, exact known-draw conditioning, ESS resampling/fallbacks, matched-budget screens, confirm, and guardrail

### Task M-257: EX-243 persistent rack SMC implementation and gates

Implement the preregistered per-game hidden-rack particle filter and feed its weighted current-rack distribution to the existing Rust depth-2 simulator. Keep the mode default-off and the EX-182 promotion court unchanged.

- [x] Pre-change full pytest (452 passed, 1 skipped); focused SMC tests; post-change full pytest (457 passed, 1 skipped)
- [x] Python-to-Rust weighted-particle wiring; Rust sources were unchanged in this slice, so no release rebuild was needed
- [x] Registered treatment/control screens; treatment +19.2 (95% CI −91.67..+130.07), control −87.6 (−141.01..−34.19); no confirms because targeted replay showed 9/11 decisions falling back with `persistent_posterior_below_16`
- [x] Treatment timeline complete (124 turns); control timeline timed out before any rows, so it is recorded incomplete. Guardrail withheld after the core mechanism failed fidelity.
- [x] Results, disposition, and session checkpoint; no rung promotion, rung 13 stays blocked

### Task M-258: Action-conditioned particle proposal survey and EX-244 registration

Use a guided SMC proposal conditioned on the observed opponent play, with exact proposal correction; preserve the EX-222 action likelihood and all quality floors. Apply the owner-approved exploration lane after EX-239.

- [x] Survey guided sequential Monte Carlo proposals and ancestor-specific importance correction
- [x] Register fresh treatment/control screen, combined 20-game confirm, and guardrail seeds `20264521`–`20264555` before preregistration
- [x] Preregister EX-244 correctness gates, 6000 ms exploration budget, 2-hour screen cap, and 4-hour confirm cap

### Task M-259: EX-244 guided rack SMC implementation and gates

Implement the preregistered observation-guided proposal and exact target-to-proposal correction. Keep it default-off. Run strength panels only after exact small-state enumeration, tile conservation, no-leak checks, and Rust/Python consumer parity pass. The frozen EX-182 promotion court remains unchanged.

- [x] Implement action-conditioned proposal and exact small-state proposal/importance-weight checks; focused tests and full pytest passed (458 passed, 1 skipped)
- [x] Release native build; Rust sources unchanged in the final Python proposal update
- [x] Amendment 1 treatment panel stalled after one line and produced no JSON; matched-control screen completed; outcomes recorded without a strength claim
- [x] Local multi-turn diagnostic found `guided_refill_action_no_support` history resets after several observed plays; Amendment 2 panels withheld at the registered fidelity gate
- [x] Results, seed disposition, and session checkpoint recorded; rung 13 remains blocked

### Task M-260: EX-245 cached move-generation context — closed

Apply the post-EX-239 exploration policy to a matched 6000 ms screen of cached board-derived lane context. Formal promotion remains on EX-182.

- [x] Survey Wolges lane reuse and preregister EX-245 before implementation
- [x] Register treatment `20264591`–`20264595`, control `20264596`–`20264600`, confirm reservations `20264601`–`20264620`, and guardrail `20264621`–`20264625`
- [x] Release build, focused Rust/Python checks, and full pytest after implementation (459 passed, 1 skipped)
- [x] Treatment screen crushed at −46.8 (95% CI −134.67..+41.07); control −77.6 (−260.55..+105.35); no confirm under the preregistered stop rule
- [x] Telemetry/replay gate failed: context counters absent; treatment replay stopped after two games when Macondo exceeded 4 GB without progress
- [x] Results, checkpoint, seed disposition, and routing updated; no rung promotion

### Task M-261: EX-246 staged pre-endgame search — closed

Use the owner-approved two-lane policy: coherent integrated hypotheses are allowed, with up to 6000 ms per decision, an 8-hour effort ceiling, a 2-hour five-game screen, and a 4-hour 20-game exploration confirm when justified. Preserve the frozen EX-182 promotion gate. EX-245's unused reservations cannot be recycled.

- [x] Survey staged one-bag pre-endgame mechanisms and record MAGPIE/Macondo provenance and falsification risks
- [x] Register EX-246 treatment, control, confirm, and guardrail blocks before preregistration
- [x] Implement the frozen staged PEG package and diagnostic telemetry
- [x] Release build, full pytest (460 passed, 1 skipped), and 28 Rust tests passed
- [x] Replacement screen crushed (−67.8, 95% CI −153.54..+17.94; score rate .20) and PEG fidelity failed (0 worlds, 1 fallback); no further EX-246 panels
- [x] Results, seed disposition, checkpoint, and routing updated; rung 13 remains blocked

### Task M-262: EX-247 chess-derived TT iterative PEG — closed

Continue under `RESEARCH-EXPLORATION-POLICY.md`: coherent packages are allowed, up to 6000 ms/decision, 8-hour effort ceiling, 2-hour five-game screen, and 4-hour combined 20-game exploration confirm when justified. Promotion remains frozen on EX-182. EX-246's unused blocks are consumed reservations and cannot be recycled.

- [x] Survey chess iterative deepening and transposition tables; record IJCAI/Stockfish provenance and risks
- [x] Register fresh EX-247 blocks before preregistration
- [x] Freeze stage budget, balanced screen, bounded TT, correctness/fidelity gates, and stop rules
- [x] Release build, 29 Rust tests, focused wiring/schema tests, and full pytest (463 passed, 1 skipped)
- [x] Treatment screen crushed (−54.8, 95% CI −141.48..+31.88; score rate .40); finalist completion failed and TT had zero hits/cutoffs
- [x] Results, checkpoint, seed disposition, and routing updated; no control or confirmation panel; rung 13 remains blocked

### Task M-263: EX-248 chess-derived late-move reductions disposition

EX-248 tested chess-derived late-move reductions for bounded one-bag PEG search under the post-EX-239 exploration policy. Its screen was positive but noisy; the independent treatment confirm had zero eligible states, so no LMR causal claim or promotion was made.

- [x] Survey chess-derived LMR and preregister the bounded PEG treatment under the exploration lane
- [x] Register and consume independent treatment/control screen, confirm, and guardrail seeds `20264701`–`20264735`
- [x] Complete release build, Rust/Python tests, full pytest, screens, confirms, guardrail, and same-seed timelines
- [x] Classify EX-248 as exploration-ambiguous; confirm had zero eligible PEG decisions, so no LMR causal claim or rung promotion
- [x] Write results/checkpoint and update seed ledger; continue with a new mechanism

### Task M-264: EX-249 chess aspiration windows for bounded PEG

Survey aspiration-window search and preregistered an integrated iterative-TT PEG treatment with geometric window widening. The post-EX-239 exploration policy applies; rung promotion remains frozen on EX-182.

- [x] Survey official Stockfish iterative-deepening aspiration-window mechanism and document provenance
- [x] Register fresh independent EX-249 seed blocks `20264736`–`20264770` before preregistration and code
- [x] Preregister value-equivalence, activation/fidelity, quality, and exploration panel gates
- [x] Implement aspiration windows and focused correctness/parity checks; release build
- [x] Run replacement treatment screen; complete same-seed timeline; record interrupted control block as consumed
- [x] Stop after the preregistered fidelity gate failed: zero finalist worlds and zero aspiration re-searches
- [x] Write results/checkpoint and route next mechanism without rung promotion

### Task M-265: Survey and preregister EX-250 principal-variation search

Survey chess PVS and test zero-window scout searches for later actions in the existing one-bag PEG alpha-beta. Register fresh seeds before preregistration and implementation. Continue with aspiration off; promotion remains on EX-182.

- [x] Register independent treatment/control screen, confirm, and guardrail blocks `20264776`–`20264810`
- [x] Document primary-source mechanism, value-equivalence proof plan, fidelity gate, and stop rules
- [x] Preregister EX-250 before coding; implement PVS with Rust/Python counters, exact-value fixtures, release build, and passing tests
- [x] Mark interrupted treatment `20264776`–`20264780` consumed; amendment 1 registers replacement treatment screen `20264811`–`20264815`
- [x] Run treatment replacement and independent control screens; apply the preregistered gate (fidelity stop; no confirm)
- [x] Dispose EX-250 with results, timelines, seed ledger, and checkpoint; no rung promotion

### Task M-266: Survey and preregister EX-251 best-first PEG

EX-250 is closed at its preregistered activation/fidelity stop. Survey the next untried mechanism across the research ladder using the owner-authorized post-EX-239 lane. Select one package, register fresh seeds before preregistration and code, then return to the mandatory pre-change verification and panel loop. The frozen EX-182 court remains the formal promotion standard.

- [x] Survey B* sources and prior PEG finalist diagnostics; write the mechanism memo
- [x] Register fresh screen, control, confirm, and guardrail seed blocks before preregistration
- [x] Preregister one package with correctness, activation, fidelity, and screen gates
- [x] Run pre-change full pytest: 466 passed, 1 skipped in 470.97s
- [x] Implement B*-style finalist scheduling and the exhaustive finite-world correctness fixture; rebuild and test
- [x] Run treatment/control screens and same-seed timelines; dispose EX-251 at crushed-screen/fidelity gates
- [x] Write results and session142 checkpoint; mark screen/conditional seeds consumed or unavailable

### Task M-267: Survey and preregister EX-252 shared PEG transposition table

EX-251 was crushed (treatment mean −59.0) and completed zero physical PEG worlds despite two finalist expansions. Survey the next speed mechanism and share only fully specified, depth-valid endgame transpositions across physical worlds and finalists. The owner-authorized post-EX-239 lane remains active; formal promotion remains frozen on EX-182.

- [x] Survey Macondo shared pre-endgame/endgame TT mechanism and local PEG state-key safety
- [x] Register fresh independent screens, conditional confirms, and guardrail seeds `20264851–20264885`
- [x] Preregister EX-252 before code
- [x] Run pre-change full pytest, implement bag-aware decision-scoped TT reuse, add exhaustive safety fixture, rebuild and run full pytest
- [x] Run serial treatment/control screens; apply fidelity/crushed gates; replay completed games and write results/checkpoint

**EX-252 disposition:** treatment `20264896–20264900` completed: mean spread `−27.0` (95% CI `−138.5..+84.5`), score rate `.40`, but zero PEG worlds and zero cross-world TT hits. Control `20264856–20264860` timed out on its fifth game with no JSON; its four completed game lines are diagnostic only. No confirms ran; every EX-252 treatment/control block is consumed or unavailable for recycling. See [EX-252 results](../ai-vault-scrabble/AI_Vault/experiments/EX-252_shared_peg_tt_results.md) and [session143](../ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-02-session143-ex252-shared-peg-tt-fidelity-stop.md).

### Task M-268: Survey and run EX-253 lower-tail CVaR root selection

- [x] Survey empirical lower-tail risk selection and adapt one CVaR-25 root-selection mechanism; see [M-268 survey](../ai-vault-scrabble/AI_Vault/experiments/M-268_cvar_root_selection_survey.md)
- [x] Register treatment/control screens, conditional exploration confirms, and diagnostic guardrail `20264901-20264935` before preregistration and implementation
- [x] Preregister CVaR treatment, matched-budget spread control, activation/continuation gates, and frozen EX-182 promotion rule
- [x] Rust unit tests, `maturin develop --release`, Rust release tests (34 passed), and post-change full pytest (469 passed, 1 skipped)
- [x] Run all five blocks serially; treatment confirm ambiguous (`-29.9`, 95% CI `-61.7..+1.9`) versus control (`-30.5`, 95% CI `-78.0..+17.0`); no promotion
- [x] Replay all 35 panel games with mirrored 6,000 ms kwargs; document nondeterministic replay divergence and results
- [x] Close EX-253 and checkpoint session144

**EX-253 disposition:** CVaR-25 confirm was ambiguous and matched control nearly exactly; no promotion. Guardrail screen was crushed at mean `-40.0`, score rate `.20`. All EX-253 seeds `20264901-20264935` are consumed. See [results](../ai-vault-scrabble/AI_Vault/experiments/EX-253_cvar_root_selection_results.md) and [session144](../ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-02-session144-ex253-cvar-ambiguous-ex254-routing.md).

**Next seeds:** All EX-254 seeds `20264936-20264975` are consumed, including the aborted original treatment block. Replacement screen, matched control, confirms, and guardrail are complete. EX-255 blocks `20264976-20265010` are registered; next fresh seed after those reservations is `20265011`.

### Task M-269: Survey the next post-EX-239 exploration mechanism for EX-254

Use the owner-approved exploration policy to select a distinct package after EX-253's ambiguous CVaR result. The next mechanism must be grounded in accumulated EX-240+ evidence, external research, and the broader research ladder; preregister treatment/control courts before implementation. Keep EX-182 as the only promotion court.

- [x] Audit EX-253 and prior information-set search results; reject CVaR retuning and select a distinct sparse policy-tree mechanism
- [x] Survey DESPOT and record paper/repository provenance and mixed upstream licenses in [M-269 memo](../ai-vault-scrabble/AI_Vault/experiments/M-269_despot_sparse_policy_survey.md)
- [x] Register EX-254 treatment/control screens, conditional confirms, and guardrail from `20264936` before preregistration or implementation
- [x] Preregister one sparse scenario policy package within the 6,000 ms/decision, 8-hour effort, 2-hour screen, and 4-hour exploration-confirm caps: [EX-254](../ai-vault-scrabble/AI_Vault/experiments/EX-254_despot_sparse_policy_preregistration.md)
- [x] Complete EX-254 correctness/native build gates (469 passed, 1 skipped; Rust release tests 38 passed), treatment/control screens, eligible confirms, guardrail, mirrored timelines, and results
- [x] Disposition: treatment +4.0 (95% CI −77.5..+85.5), matched control −41.6 (−104.9..+21.7); difference +45.6 (approx. Welch CI −64.9..+156.1), ambiguous; no rung clear
- [x] Record guardrail +28.6 (−61.9..+119.1), 3–2; diagnostic non-collapse only; checkpoint session145
- [x] Survey bound-guided anytime expansion in [M-270](../ai-vault-scrabble/AI_Vault/experiments/M-270_despot_bound_guidance_survey.md), register fresh EX-255 blocks, and preregister [EX-255](../ai-vault-scrabble/AI_Vault/experiments/EX-255_bound_guided_despot_preregistration.md)
- [x] Implement bound-guided scenario-policy expansion and correctness tests; Rust release tests 41/41, maturin release build succeeded, full pytest 471 passed / 1 skipped
- [x] Run serial treatment/control screens, eligible 10-game confirms, and registered hasty-cgp guardrail; no pytest/panel overlap
- [x] Replay all 35 completed games with mirrored court settings, analyze loss patterns and live/replay divergence, and record results in [EX-255 results](../ai-vault-scrabble/AI_Vault/experiments/EX-255_bound_guided_despot_results.md)
- [x] Disposition: treatment −90.8 (95% CI −140.4..−41.2), control +10.1 (−71.3..+91.5); difference −100.9 (approx. Welch CI −204.5..+2.7), significant treatment loss; guardrail +6.6 (−116.9..+130.1), non-collapse diagnostic only; no rung clear
- [x] Reject bound pruning as too loose (zero prunes; mean confirm gap 147,539), survey separate implicit minimax backups in [M-271](../ai-vault-scrabble/AI_Vault/experiments/M-271_implicit_minimax_backup_survey.md), register EX-256 seeds, and preregister [EX-256](../ai-vault-scrabble/AI_Vault/experiments/EX-256_implicit_minimax_backup_preregistration.md)

### Task M-271: EX-256 implicit minimax heuristic backup

- [x] Survey, preregister, implement, early-stop after two harmful live games, and document the incomplete screen; see [EX-256 results](../ai-vault-scrabble/AI_Vault/experiments/EX-256_implicit_minimax_backup_results.md) and session147.

### Tasks M-272–M-273: EX-257–EX-259 rack-belief exploration

- [x] Survey and preregister resample-move belief (EX-257), direct draw-conditioned rack proposals (EX-258), and the corrected budget implementation (EX-259); keep the EX-222 likelihood fixed.
- [x] EX-257 screen missed its completion gate (11/57 full updates); retire its unused block.
- [x] EX-258 screen was crushed (−65.2, 95% CI −127.0..−3.4) and missed its particle-fidelity and total-budget gates; retire unused seeds.
- [x] Correct EX-259 inference-budget accounting; focused tests 26/26 and full pytest 481 passed / 1 skipped.
- [x] Run EX-259 treatment/control screens, 20-game exploration confirms, and the registered hasty-cgp guardrail serially; no pytest/panel overlap.
- [x] Replay all 45 completed EX-259 panel games, document compute/fidelity, panel/replay divergence, and loss patterns in [EX-259 results](../ai-vault-scrabble/AI_Vault/experiments/EX-259_draw_conditioned_budget_correction_results.md).
- [x] Disposition: confirms treatment −12.5 (95% CI −50.18..+25.18), control −68.0 (−106.88..−29.12), difference +55.5 (approx. Welch CI −0.4..+111.4), ambiguous; guardrail +55.2 (−20.19..+130.59), diagnostic only. No rung promotion.

### Task M-274: Survey and preregister variance-aware allocation

- [x] Survey UCB-V root allocation and its transfer limits in [M-274](../ai-vault-scrabble/AI_Vault/experiments/M-274_variance_aware_root_allocation_survey.md).
- [x] Register fresh EX-260 screens, confirms, and guardrail `20265211–20265265` before preregistration and implementation.
- [x] Preregister UCB-V over the EX-259 draw-conditioned rack model, matched `uniform_total` control, 48 total trials, and 5,000ms rollout cap in [EX-260](../ai-vault-scrabble/AI_Vault/experiments/EX-260_ucbv_draw_conditioned_allocation_preregistration.md).

### Task M-275: Implement and evaluate EX-260

- [x] Implement UCB-V and `uniform_total` root allocation with explicit 12-root / 48-total-trial limits and the preregistered reward normalization; keep the draw-conditioned posterior fixed across both arms.
- [x] Run focused allocation and particle-budget tests, Rust/Python parity where applicable, maturin release build, Rust release tests (47/47), and full pytest (484 passed, 1 skipped) before panels.
- [x] Run serial treatment/control screens and 20-game exploration confirms within the 8-hour effort, 2-hour screen-arm, and 4-hour paired-confirm caps; replay all 50 completed screen games and all 40 confirms.
- [x] Record compute, particle fidelity, panel/replay divergence, and loss patterns in [EX-260 results](../ai-vault-scrabble/AI_Vault/experiments/EX-260_ucbv_draw_conditioned_allocation_results.md). Treatment −48.75 (95% CI −88.96..−8.54), control −22.95 (−61.37..+15.47), treatment-control −25.8 (approx. Welch CI −81.41..+29.81); treatment significant loss vs Macondo, comparative effect ambiguous; no rung clear.
- [x] Do not run conditional hasty guardrail because treatment met the preregistered significant-loss rule; seeds 20265261–20265265 remain reserved to that guardrail.

**Next seed:** EX-260 screens/confirms `20265211–20265260` are consumed; its conditional guardrail `20265261–20265265` remains reserved and unused. EX-261 launch blocks `20265266–20265270` and `20265321–20265325` were retired after court-validation aborts before completed games. Treatment screen `20265376–20265380` completed and was crushed (−40.8, 95% CI −102.39..+20.79, score rate .40); control/confirm/guardrail blocks through `20265430` are retired unused. Next fresh seed: `20265431`.

### Task M-276: Survey the next post-EX-260 mechanism

- [x] Audit the EX-260 treatment-control result and select an untried candidate-conditioned bingo-threat extension; do not retune UCB-V.
- [x] Survey Richards and Amir's opponent modeling paper and Beal's generalized quiescence search; document local prior-art boundaries in [M-276](../ai-vault-scrabble/AI_Vault/experiments/M-276_predictive_bingo_threat_extension_survey.md).
- [x] Register EX-261 seed blocks from 20265266 before preregistration or implementation. Keep the EX-182 promotion court and significant-win rule frozen.
- [x] Preregister the 6,000ms matched-compute treatment/control and single predictive bingo-threat extension in [EX-261](../ai-vault-scrabble/AI_Vault/experiments/EX-261_predictive_bingo_threat_extension_preregistration.md).

### Task M-277: Implement and evaluate EX-261

- [x] Implement one selective extension after a simulated opponent reply/refill when the sampled rack has a legal bingo on the current board; continue one move by us and one opponent response.
- [x] Run focused correctness and legality tests, Rust/Python parity where applicable, Rust release tests, maturin release build, and required Python quality gates before panels.
- [x] Run the treatment screen and replay all completed games using mirrored arm kwargs. Treatment was crushed, so continuation correctly stopped before control/confirm/guardrail.
- [x] Write results and diagnostics; exploration evidence cannot clear rung 13. Record the missing panel-level incomplete-extension counter for the next package.

**EX-261 seeds:** Launch blocks `20265266–20265270` and `20265321–20265325` were retired after court-validation aborts before completed games. Treatment screen `20265376–20265380` completed and was crushed (−40.8, 95% CI −102.39..+20.79, score rate .40); all remaining blocks through `20265430` are retired unused. Next fresh seed: `20265431`.

### Task M-278: Strategic action abstraction survey and EX-262 preregistration — complete

- [x] Survey feature-based Scrabble action abstraction and document prior-art boundaries in [M-278](../ai-vault-scrabble/AI_Vault/experiments/M-278_strategic_action_abstraction_survey.md)
- [x] Register EX-262 treatment/control screen, conditional confirm, and guardrail blocks `20265431`–`20265485` before implementation
- [x] Preregister the strategic action abstraction, matched-budget control, fidelity gates, and stop rules in [EX-262](../ai-vault-scrabble/AI_Vault/experiments/EX-262_strategic_action_abstraction_preregistration.md)

### Task M-279: EX-262 screens, disposition, and conditional confirm — complete

- [x] Confirm registered screens and same-seed traces; treatment +54.8 (95% CI −40.92..+150.52), control −83.8 (−193.92..+26.32)
- [x] Run registered treatment/control 20-game confirms serially within the 4-hour cap
- [x] Replay all 40 confirm games with mirrored kwargs and summarize loss patterns and live/replay divergence
- [x] Write [EX-262 results](../ai-vault-scrabble/AI_Vault/experiments/EX-262_strategic_action_abstraction_results.md): treatment −26.35 (95% CI −71.74..+19.04), control +16.25 (−30.06..+62.56), treatment-control −42.60 (approx. Welch CI −109.6..+24.4)
- [x] Record fidelity issue: treatment 7,074.7ms mean search/decision and .7029 cap hits vs control 5,494.4ms and .4333; comparison is not equal-compute
- [x] Dispose unused hasty guardrail and all seeds through `20265485`; next fresh seed `20265486`. No adoption or promotion.

### Task M-280: Live panel move/reply telemetry — complete

Replay outcomes diverged from the actual EX-262 panel outcomes by a mean absolute 73.00 points/game for treatment and 65.05 for control; replay sign disagreed with live outcome in 5/20 and 3/20 games. Implement panel-time logging of actual selected plays, actual opponent replies, scores/spread, board/rack-public state, and per-decision search diagnostics without changing move selection. Validate record completeness and seat/turn alignment before using the data for causal loss attribution or fitting a risk term. Use the post-EX-239 exploration policy, keep promotion frozen on EX-182, and register any data-collection panel seeds before its preregistration.

- [x] Survey and preregister the live telemetry collection / response-exposure audit package
- [x] Add panel-only telemetry and focused schema/alignment tests; preserve existing engine behavior
- [x] Run EX-263 and audit all live turns; 120 events passed transition, seat, board, and public-information checks
- [x] Route the larger actual-reply audit to M-281; no engine defaults changed

### Task M-281: EX-264 actual reply exposure audit — complete

- [x] Register seeds `20265491–20265510` before preregistration and implementation
- [x] Run the 20-game observational panel within the approved exploration budget: mean −18.8 (95% CI −54.54..+16.94), 7–13, .35 score rate; no rung claim
- [x] Validate all 516 live events; 251 following actual opponent replies averaged 32.77 points, with 33 ≥70 and 69/251 lead flips
- [x] Replay all 20 seeds with mirrored search kwargs; report low action agreement and divergence as a replay diagnostic only
- [x] Write [EX-264 results](../ai-vault-scrabble/AI_Vault/experiments/EX-264_live_reply_exposure_results.md); keep EX-182 as the formal promotion court

### Task M-282: EX-265 lead-flip extension — complete

- [x] Survey chess selective extensions and preregister EX-265 before code; retain EX-182 promotion court
- [x] Run full pre/post pytest, release native build, native tests, focused court/trigger checks; no quality floors weakened
- [x] Complete both five-game screens and both 20-game exploration confirms serially; 9,205.4s combined confirm wall, no truncations
- [x] Replay all 50 games; verify 8,418/20,946 treatment activations and zero control activations; report panel/replay divergence and actual compute
- [x] Write [EX-265 results](../ai-vault-scrabble/AI_Vault/experiments/EX-265_lead_flip_extension_results.md): treatment −27.50 (95% CI −80.18..+25.18), control −7.45 (−46.29..+31.39), treatment-control −20.05 (approx. 95% CI −85.50..+45.40); ambiguous, no promotion
- [x] Leave conditional guardrail `20265561–20265565` unused under the preregistered substantive-evidence gate

### Task M-283: Survey and preregister EX-266 Gumbel root policy — complete

- [x] Survey Gumbel-Top-k root policy improvement and record transfer limits in [M-283](../ai-vault-scrabble/AI_Vault/experiments/M-283_gumbel_root_policy_survey.md); explicitly distinguish EX-209 plain sequential halving
- [x] Register fresh treatment/control screen, confirm, and conditional guardrail seeds `20265566–20265620` before preregistration and code
- [x] Freeze EX-266 treatment, rank prior, shared Gumbel draw, trial allocation, tie rules, runtime gates, and diagnostics in [EX-266 preregistration](../ai-vault-scrabble/AI_Vault/experiments/EX-266_gumbel_root_policy_preregistration.md)

### Task M-284: Implement and evaluate EX-266 — active

Implement the Gumbel root policy package in the Rust court. The expanded lane remains active: coherent integrated mechanisms, up to 6,000ms/decision and 8h effort/hypothesis, 2h per five-game screen, and 4h for paired 20-game exploration confirms. Preserve quality floors, compare matched configured compute and report actual usage. Formal advancement remains solely on the frozen EX-182 significant-win confirm.

- [x] Run pre-change full pytest from `ai-vault-scrabble/.venv`
- [x] Implement opt-in Gumbel Top-12 selection, shared-noise final choice, and diagnostics; focused correctness/parity tests passed
- [x] Build Rust release extension, run native tests, and pass post-change full pytest (498 passed, 1 skipped after telemetry correction)
- [x] Verify selected roots, final formula, disabled-mode parity, and diagnostics in synthetic court and same-seed replay
- [x] Run treatment/control screens serially; treatment screen crushed, so no confirms or guardrail
- [x] Replay completed panels, write results, and record seed disposition; no rung promotion

**Seed status:** EX-267 screens `20265621-20265630` are consumed; conditional confirms/guardrail `20265631-20265675` are retired unused. EX-268 blocks `20265676-20265730` are registered. Next fresh seed is `20265731`.

### Task M-285: Anytime SMC survey and EX-267 preregistration - complete

Surveyed the compute-bias risks in anytime Monte Carlo and particle cascades. The full cascade mechanism is deferred because its asynchronous parallel queue does not fit Mitsake's single-process inference update. EX-259 remains the strongest unresolved recent comparative signal, so EX-267 independently replicates its fixed 128-particle draw-conditioned rack model while enforcing a hard combined 6,000ms inference-plus-search deadline.

- [x] Register fresh EX-267 treatment/control screens, conditional confirms, and guardrail `20265621-20265675` before preregistration or code
- [x] Record primary-source provenance and transfer limits in [M-285](../ai-vault-scrabble/AI_Vault/experiments/M-285_anytime_smc_deadline_survey.md)
- [x] Freeze arms, 6,000ms total deadline, particle-fidelity gate, stop rules, and reporting in [EX-267](../ai-vault-scrabble/AI_Vault/experiments/EX-267_draw_conditioned_deadline_preregistration.md)

### Task M-286: Implement and evaluate EX-267 - complete

Implement the preregistered combined deadline accounting for treatment and control. Preserve the EX-259 proposal and likelihood unchanged. Run correctness/parity/release and project quality gates before serial panels. Exploration only; formal promotion remains on EX-182.

- [x] Pre-change full pytest gate: 498 passed, 1 skipped
- [x] Add opt-in combined 6,000ms deadline accounting, focused budget/fallback tests, release build, Rust tests, and post-change pytest: 501 passed, 1 skipped
- [x] Run treatment and control screens serially; treatment crushed (-62.0, 95% CI -211.89..+87.89; score rate .20)
- [x] Replay all ten completed games and audit deadline behavior; treatment/control overrun >100ms in 42/57 and 38/63 replay decisions, maxima 8,658ms and 9,096ms
- [x] Write [EX-267 results](../ai-vault-scrabble/AI_Vault/experiments/EX-267_draw_conditioned_deadline_results.md); no confirms/guardrail; retire conditional blocks unused
- [x] Route to cooperative deadline-aware GADDAG move generation; no rung promotion

### Task M-287: Deadline-aware move-generation survey and EX-268 preregistration - complete

Surveyed cooperative cancellation within Scrabble lexicon traversal after EX-267 showed uncancellable move generation overrunning the total decision budget. Registered EX-268 seeds before preregistration or code.

- [x] Record Appel-Jacobson and Gordon move-generation sources and transfer limits in [M-287](../ai-vault-scrabble/AI_Vault/experiments/M-287_deadline_aware_movegen_survey.md)
- [x] Register treatment, control, conditional confirm, and guardrail blocks `20265676-20265730`; next fresh seed `20265731`
- [x] Freeze EX-268 intervention and gates in [EX-268](../ai-vault-scrabble/AI_Vault/experiments/EX-268_cooperative_deadline_movegen_preregistration.md)

### Task M-288: Implement and evaluate EX-268 cooperative deadline move generation - complete

Implement optional deadline-aware root and reply GADDAG traversals while preserving unbounded movegen parity. Run focused correctness, native/Rust release, and project quality gates before serial exploration screens. Promotion remains frozen on EX-182.

- [x] Add cooperative cancellation checkpoints and legal partial-result/fallback behavior; separate treatment flag from shared total deadline
- [x] Verify bounded interruption, legal partial root/reply results, unbounded movegen parity, and Rust/Python panel/replay wiring
- [x] Build release extension; focused native tests 4 passed, focused Python tests 25 passed, full pytest 502 passed / 1 existing skip
- [x] Run treatment and control screens serially; treatment +40.2 (95% CI -24.21..+104.61), 3-2; control -6.2 (-173.04..+160.64), 2-3
- [x] Treatment deadline gate failed: 6/55 >100ms late (10.9%), p99 6155ms; control 37/62 >100ms late, p99 21193ms. No confirms or guardrail; retire conditional blocks.
- [x] Replay all ten completed games; write [EX-268 results](../ai-vault-scrabble/AI_Vault/experiments/EX-268_cooperative_deadline_movegen_results.md), update checkpoint and seed ledger

### Task M-289: EX-268 disposition and routing - complete

EX-268 did not clear its deadline gate. Treatment/control were compute-mismatched; no strength advantage claim or rung promotion. Conditional blocks retired. Continue under the post-EX-239 exploration policy.

- [x] Close EX-268 from panel JSON and replay artifacts
- [x] Survey the next clock-budget mechanism and register fresh EX-269 blocks
- [x] Update results, checkpoint, seed ledger, and routing docs

### Task M-290: Soft/hard decision-deadline reserve survey and EX-269 preregistration - complete

- [x] Survey Stockfish's soft optimum / hard maximum deadline mechanism; record GPL mechanism provenance only in [M-290](../ai-vault-scrabble/AI_Vault/experiments/M-290_soft_hard_deadline_reserve_survey.md)
- [x] Register EX-269 blocks `20265736-20265790` before preregistration/code; next fresh seed `20265791`
- [x] Preregister a 250ms finalization reserve with cooperative movegen in [EX-269](../ai-vault-scrabble/AI_Vault/experiments/EX-269_soft_hard_deadline_reserve_preregistration.md)

### Task M-291: Implement and evaluate EX-269 soft/hard deadline reserve - complete

Implement the preregistered 250ms reserve, preserve EX-268 cooperative movegen, and compare it with the cooperative no-reserve control. Run focused correctness, Rust/Python parity, release build, and full quality gates before serial screens. No promotion claim from exploration.

- [x] Add explicit reserve handling while retaining the 6,000ms end-to-end decision deadline
- [x] Test cap accounting, legal partial/fallback behavior, reserve-zero behavior, and panel/replay metadata
- [x] Build release extension and verify all quality floors before screens
- [x] Run serial screens and all required replays under the policy caps; treatment passed timing but was crushed on strength
- [x] Write results and checkpoint; no confirms/guardrail, no promotion; next fresh seed `20265791`

### Task M-292: Survey and preregister the next integrated exploration package - complete

EX-269 showed that a 250ms finalization reserve can satisfy the 6,000ms return-time gate while the tested treatment court loses badly on its five-game screen. Do not retune the reserve. Survey a distinct mechanism from the external research ladder, use treatment/control evidence and the replayed bingo-heavy losses to choose one coherent integrated package, and preregister EX-270 on fresh seeds starting at `20265791`.

- [x] Record a mechanism survey with primary source and license/provenance notes in [M-292](../ai-vault-scrabble/AI_Vault/experiments/M-292_parallel_bingo_strata_survey.md)
- [x] Register paired treatment/control screens and conditional follow-up blocks before the EX-270 preregistration; next fresh seed `20265826`
- [x] Preregister the integrated parallel 64-trial board-bingo strata package in [EX-270](../ai-vault-scrabble/AI_Vault/experiments/EX-270_parallel_board_bingo_preregistration.md)

### Task M-293: Implement and evaluate EX-270 parallel board-bingo strata - complete

Apply the post-EX-239 tools: use four-worker independent rollout jobs and 64 trials per candidate under a shared 5,750ms internal / 6,000ms end-to-end budget. Treatment adds exact candidate-board-conditioned bingo/non-bingo rack strata; the paired control remains uniform-rack. Retain all quality floors and frozen EX-182 promotion.

- [x] Run pre-change full pytest with Rust engine (503 passed, 1 skipped); record baseline
- [x] Generalize exact bingo strata and parallel rollouts to 64 trials; cover estimator, reduction, cap fallback, and combined mode
- [x] Verify Rust/Python movegen parity and release build; post-change full pytest (504 passed, 1 skipped); native bingo unit tests 3 passed
- [x] Run paired treatment/control screens serially within 2h each. Treatment was crushed (−58.4; 95% CI −141.24..+24.44; rate .20) and failed matched compute/deadline gates; no confirm or guardrail
- [x] Replay all ten games, record results/checkpoint, and route next iteration. Replay divergences: treatment MAD 70.0 (2/5 sign disagreements); control MAD 36.8 (1/5)

### Task M-294: Survey and preregister the next post-EX-239 exploration package - complete

EX-270's exact candidate-board bingo strata were too expensive: treatment averaged 7,441.9ms/search decision versus 2,895.1ms for control, with 39/60 decisions more than 100ms late. It completed only 2,560 parallel jobs versus 60,005 in control and was crushed. Do not retune its 64-trial allocation, reserve, or bingo sampler. Survey the next untried mechanism on the external research ladder, implement one coherent package using the relaxed exploration lane, and register fresh seeds from `20265826` before preregistration/code. Retain all quality floors and EX-182 formal promotion.

- [x] Survey Monte Carlo control variates using primary sources and prior EX-270 compute evidence; record provenance in [M-294](../ai-vault-scrabble/AI_Vault/experiments/M-294_control_variate_survey.md)
- [x] Choose one fixed-coefficient, exact-mean rack-point control variate; state a falsifiable variance/strength hypothesis
- [x] Register paired screens `20265826-20265830`, conditional confirms `20265831-20265850`, and guardrail `20265851-20265855` before preregistration or code
- [x] Preregister EX-271 under the post-EX-239 6,000ms / 8h / 2h / 4h exploration limits; keep promotion frozen on EX-182

### Task M-295: Implement and evaluate EX-271 rack-point control variate - complete

Add a default-off Rust control-variate correction to the EX-270 uniform, four-worker 64-trial court. For each sampled opponent rack, compute its tile face-point sum and subtract the exact expected sum from the unseen tile pool, adding that zero-mean correction to the raw point-differential trial value with the preregistered fixed coefficient. Do not change racks, samples, replies, allocator, objective, or trial count. Use matched treatment/control compute and the 6-second deadline policy. Retain all quality floors and frozen EX-182 promotion.

- [x] Run pre-change full pytest with Rust engine; baseline 504 passed, 1 skipped
- [x] Implement native estimator and telemetry; exact expectation, exhaustive tiny-bag unbiasedness, and synthetic variance checks pass
- [x] Verify Rust/Python bridge, panel/replay flag propagation, release build, and post-change full pytest (505 passed, 1 skipped)
- [x] Run paired screens serially within 2h each. Treatment was crushed (−46.4; 95% CI −102.82..+10.02; rate .20), variance ratio 1.0323, and compute was 18.9% above control; no confirm or guardrail
- [x] Replay all ten completed games; publish [EX-271 results](../ai-vault-scrabble/AI_Vault/experiments/EX-271_rack_point_control_variate_results.md), checkpoint, and route next iteration

### Task M-296: Survey and preregister the next post-EX-239 exploration package - complete

EX-271 falsified rack-point control variates: treatment increased variance by 3.2%, was crushed on the screen, and consumed 18.9% more search compute than the matched court. EX-272 initial screens exposed a candidate-pool mismatch, and its corrected treatment was stopped after three losses (partial mean −83.7; no 5-game classification). Survey the next untried mechanism, register fresh seeds beginning at `20265916` before preregistration or code, and preregister one package under the exploration policy. Keep EX-182 as the only formal promotion court.

- [x] Survey WU-UCT parallel root allocation and record provenance in [M-296](../ai-vault-scrabble/AI_Vault/experiments/M-296_unobserved_parallel_root_survey.md)
- [x] Register paired screens `20265856-20265860`, conditional confirms `20265861-20265880`, and guardrail `20265881-20265885` before preregistration or implementation
- [x] Preregister EX-272 with fixed 768-job budget, 8 minimum/128 maximum candidate visits, compute/deadline/correctness gates, and EX-182 promotion unchanged
- [x] Open the implementation/evaluation slice; retain quality floors and the frozen promotion rule

### Task M-297: Implement and evaluate EX-272 WU-UCT parallel root allocation - complete

Implement the preregistered WU-UCT candidate scheduler in Rust's four-worker parallel rollout court. Track completed visits and in-flight jobs per root candidate; use the fixed 26-point exploration scale, eight initial visits per candidate, 768 total jobs, and 128 maximum visits per candidate. Preserve pre-sampled candidate rack pools across treatment/control, deadline fallbacks, Rust/Python parity, and quality floors. EX-182 remains the promotion court.

- [x] Pre-change full pytest baseline: 505 passed, 1 skipped
- [x] Implement thread-safe dynamic assignment and in-flight counts; scheduler fixture passed
- [x] Audit exposed `equity_score_union` returning more than 12 roots; cap both parallel root policies to exactly 12 and verify 768-job accounting
- [x] Release builds, focused tests, Rust scheduler unit, and post-correction full pytest (507 passed, 1 skipped)
- [x] Initial paired screens on `20265856-20265860`: invalid matched-compute design (46,080 treatment vs 63,859 control jobs); do not promote or confirm
- [x] Replay all ten initial games (120 treatment turns, 125 control turns)
- [x] Corrected treatment stopped after three completed losses (−171, −16, −64; partial mean −83.7, 0–3) and six partial turns on seed `20265889`; no control run, CI, or formal crushed classification
- [x] Publish [EX-272 results](../ai-vault-scrabble/AI_Vault/experiments/EX-272_wu_uct_parallel_root_results.md), checkpoint, retire conditional blocks, and route next survey

### Task M-298: Survey the next post-EX-239 package - complete

EX-272 WU-UCT root allocation was harmful on the corrected screen and will not be retuned. Survey a distinct mechanism using the post-EX-239 exploration allowance. Register fresh seeds from `20265916` before the next preregistration or implementation. Keep all quality floors and the EX-182 promotion court unchanged.

- [x] Review EX-272 traces/results and survey learned move evaluation as a distinct supervised mechanism
- [x] Audit M-207 and EX-263/264 data for target availability, independent game groups, and hidden-information leakage
- [x] Add a deterministic data-audit utility and integrity tests; full pytest passed (510 passed, 1 skipped)
- [x] Record the finding and route a fresh teacher-labelled data collection package in [M-298 survey](../ai-vault-scrabble/AI_Vault/experiments/M-298_learned_evaluator_data_survey.md)

### Task M-299: Collect public-state teacher-ranked move data - complete

Build a bounded, reproducible collection path for supervised move evaluation. The existing artifacts do not contain independent teacher values, and their five candidate-data seed groups are insufficient for grouped train/validation/test evaluation. Collect new candidate states and independent teacher rankings under a frozen Rust teacher, store only public state plus the acting player's own rack, and split by complete seed/game. Do not train a model or use EX-264 outcomes. Use the post-EX-239 exploration policy's expanded budget for discovery while keeping the official EX-182 promotion court frozen.

- [x] Freeze the pairwise teacher-action target, public-state/action schema, Rust teacher court, deadline, and hidden-field gate in [M-299 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-299_teacher_data_pilot_preregistration.md)
- [x] Register and consume collection-only seeds `20265916-20265920`
- [x] Implement standalone collection and pairwise label materialization; focused integrity tests passed (7 passed)
- [x] Collect five complete games in 676.112s; 59 decisions, 1,052 candidates, no leakage/legality errors, no decisions over 6 seconds
- [x] Document that five groups are insufficient for grouped model evaluation; route a larger disjoint corpus in [M-300 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-300_teacher_data_corpus_preregistration.md)

### Task M-300: Collect grouped teacher-action corpus - complete with holdout deviation

Expand the M-299 integrity-passing pilot into a frozen grouped corpus using the same 5.75s Rust teacher and public-state schema. Training `20265921-20265939` plus M-299 pilot seeds and validation `20265940-20265947` are valid. Original test `20265948-20265955` was accessed for aggregate audit before model freeze and is retired; M-301 replaces it on `20265956-20265963`. No model fitting occurred in M-300. Preserve quality floors and the frozen EX-182 promotion court.

- [x] Preregister split, teacher, leakage rules, and collection wall caps before code or data
- [x] Register all 35 fresh collection seeds before collector implementation
- [x] Implement bounded batch collection with row-level public-state validation and reproducible manifests
- [x] Verify legality and Rust/Python move-generation parity on every captured position
- [x] Collect all 35 registered games in eight complete batches within per-batch and total effort caps
- [x] Report split group/row counts, teacher latency, hashes, and pilot limitations in [M-300 results](../ai-vault-scrabble/AI_Vault/experiments/M-300_teacher_data_corpus_results.md)
- [x] Preserve the audit deviation: test label/latency aggregates were read before model freeze; retire `20265948-20265955` from model use

### Task M-301: Replace the compromised held-out test split - complete

Collect eight fresh replacement test games on registered seeds `20265956-20265963` before any model fitting. Preserve training `20265916-20265939` and validation `20265940-20265947`; keep replacement test contents unopened until model, preprocessing, training procedure, and evaluation code are frozen. The original M-300 test seeds are permanently excluded from fitting, selection, and evaluation.

- [x] Register replacement seeds before preregistration in [benchmark-seeds.md](../docs/plan/benchmark-seeds.md)
- [x] Preregister replacement collection and sealing rules in [M-301 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-301_teacher_test_replacement_preregistration.md)
- [x] Collect five-game and three-game replacement batches within 2h each and 8h total
- [x] Verify batch completion and manifest hashes without opening/reviewing the replacement test JSONL


### Task M-302: Offline pairwise teacher-action ranker - complete, no-go

Use only M-299/M-300 training groups for fitting and M-300 validation groups for model selection. The replacement test corpus from M-301 remains sealed until the model, feature pipeline, training choices, and evaluation code are frozen. This is an offline mechanism evaluation, not a strength result; any later strength package requires its own preregistration, fresh panel seeds, matched compute, and use of the post-EX-239 exploration policy.

- [x] Preregister model class, features, grouped pairwise objective, static-equity baseline, validation metrics, and freeze point
- [x] Implement training/evaluation with focused checks and no access to replacement test content
- [x] Compare held-out validation ranking regret and latency to the static-equity baseline
- [x] Keep the replacement test unopened because the validation gate failed; retain the selected model only for provenance
- [x] Validation failed the preregistered gate; do not port this model or open the replacement test


### Task M-303: EX-273 Top-Two Thompson trial - closed

M-302 pairwise teacher-action imitation failed its grouped validation ranking gate. The transformer evaluator was not panel-ready because the project lacks clean training scale and an inference runtime. EX-273 then tested a Go best-arm-identification transfer under the post-EX-239 exploration budget. Treatment/control screens completed and were replayed, but the measured search-time gap exceeded the preregistered compute-match tolerance. No confirm or guardrail was run; conditional seeds were retired. See [`EX-273 results`](../ai-vault-scrabble/AI_Vault/experiments/EX-273_top_two_thompson_root_results.md).

- [x] Survey remaining mechanisms; EX-273 used a distinct best-arm-identification transfer
- [x] Cite Russo (COLT 2016), Research Index R-51
- [x] Register paired screen and conditional blocks before implementation
- [x] Preregister EX-273 before code/panel
- [x] Implement scheduler and pass focused correctness, replay, parity, and release-build gates
- [x] Run both paired five-game arms within their 2h caps and replay all completed games
- [x] Classify as compute-match failure; do not run confirm/guardrail; retire conditional seeds


### Task M-304: Parallel GADDAG lane generation - closed, no-go

Survey and preregister a clean-room parallelization of independent board-lane move generation, following the anchor-based GADDAG structure. First establish the likely speed ceiling and ensure deterministic merged candidate order; then implement a Rust root-generation path and compare it against the serial path with focused output parity and measured compute. Use the post-EX-239 exploration allowance, retain all quality floors, and keep formal promotion on EX-182.

- [x] Register fresh paired screen `20265994-20265998`, conditional confirm `20265999-20266018`, and guardrail `20266019-20266023`
- [x] Write the source/adaptation survey and preregister EX-274 before implementation
- [x] Implement lane-parallel root generation and focused correctness/parity checks
- [x] Build release Rust extension and run the matched five-game screen within 2h
- [x] Replay all completed games; classify crushed and fail the registered 20% root-generation speed gate


### Task M-305: EX-275 empirical win-rate objective - closed, ambiguous

Implement, test, run, and dispose of direct empirical-WDL root ranking under the post-EX-239 exploration policy. Keep the official promotion court frozen on EX-182.

- [x] Survey direct empirical win-rate selection and preregister/register EX-275 before implementation
- [x] Pass focused Rust/Python checks and release build
- [x] Run the paired screen, amended paired 20-game exploration confirm, and hasty guardrail on registered blocks
- [x] Replay all completed panel games and compare same-seed move choices
- [x] Classify confirm ambiguous and matched-compute gate failed (12.85% slower); leave objective default-off
- [x] Write [`EX-275 results`](../ai-vault-scrabble/AI_Vault/experiments/EX-275_empirical_win_rate_results.md)


### Task M-306: Bingo-aware empirical WDL survey and EX-276 preregistration - complete

Combine candidate-board bingo feasibility with exact hypergeometric post-stratification of empirical WDL. This tests a coherent interaction of the EX-234 and EX-275 mechanisms; it does not alter formal promotion.

- [x] Survey Heuri's board-conditioned bingo mechanism and Go Monte Carlo outcome ranking; document prior EX-234/275 limits
- [x] Register fresh paired screen, conditional confirm, and conditional guardrail seeds before preregistration/code
- [x] Preregister exact post-stratified WDL estimator, correctness gates, compute gates, and decision rules in EX-276


### Task M-307: EX-276 implementation, checks, panels, and disposition - complete

Implement serial board-bingo-stratified empirical WDL ranking with exact hypergeometric post-stratification. Preserve quality floors and the frozen EX-182 promotion court.

- [x] Implement candidate-level post-stratified WDL and one-stratum fallback; retain spread tie-break
- [x] Add exact-enumeration Rust tests, bridge/configuration tests, and reject unsupported parallel combination
- [x] Run focused baseline and post-change correctness tests; build the release extension
- [x] Run paired five-game treatment/control screens serially within their 2-hour caps
- [x] Replay all ten completed screen games with matching treatment/control settings
- [x] Apply preregistered gates: not crushed; treatment-control compute mismatch +73.90% exceeds ±5%; no confirm or guardrail eligible
- [x] Write results with CI, paired deltas, compute, cap-hit, bingo support, replay divergence, and loss paths; retire conditional seeds `20266084-20266108`
- [x] Update routing/checkpoint and open M-308 for a distinct mechanism survey

### Task M-308: Chess move-instability survey and EX-277 disposition - complete

- [x] Survey and cite Stockfish's move-instability clock mechanism; reject uncalibrated ProbCut for this package
- [x] Register paired screens `20266109-20266113` and conditional confirm/guardrail blocks before preregistration and code
- [x] Implement the serial equal-round move-stability stop rule with Rust diagnostics and Python configuration/replay wiring
- [x] Focused baseline, native release build, Rust scheduler tests, focused Python config/integration tests
- [x] Run both paired five-game screens under the post-EX-239 two-hour caps; treatment +9.0, control +59.8, paired -50.8 (95% CI [-193.33, +91.73])
- [x] Apply compute gate: treatment 4,374ms/decision vs control 6,015ms (-27.28%); no confirm or guardrail
- [x] Replay all ten completed games, record actual move agreement and loss patterns, retire conditional seeds `20266114-20266138`
- [x] Write [EX-277 results](../ai-vault-scrabble/AI_Vault/experiments/EX-277_move_instability_clock_results.md) and session174 checkpoint

### Task M-309: Live-game forensic loss audit - complete, 24-hour diagnostic scope

Reframe M-309 from selecting EX-278 to explaining where Mitsake loses spread in actual Macondo live games. Follow `scrabble-gated-dev` data, quality, and promotion rules. EX-263/EX-264 panel JSON plus live telemetry are primary evidence; never substitute replays for live turns. Do not implement a move mechanism, tune weights/defaults, or run a panel during this audit.

- [x] Validate live trace completeness, seats/turn order, board/score/bag transitions, final panel score agreement, and no hidden rack/bag leakage; record included/excluded games and turns
- [x] Build reproducible script and corpus; separate courts and use game-level uncertainty
- [x] Report phase, bag, score-margin and late-entry splits; reply score distributions, 70+ marker, sequences, lead flips and predecessor moves
- [x] Identify candidate-alternative evidence limitation; do not reconstruct actual decisions from replay
- [x] Publish audit report, findings, examples, limitations, and data-first next recommendation
- [x] Recommend more integrity-checked live data before selecting an intervention; no strength claim and rung 13 remains blocked

**Disposition:** Complete for this diagnostic timebox. Route to M-310 data-collection design only; do not start a strategy experiment from this corpus.

### Task M-310: Live loss-data collection design - complete

Prepare a preregistered observational collection on the named EX-264 court to increase independent-game precision before selecting an intervention. The plan preserves actual live turn records, independent seeds, full integrity gates, and game-level uncertainty; candidate-level evaluations are explicitly model-based, use equal compute and shared public-consistent worlds, and never infer hidden racks or reconstruct choices from replay. This is not a strength panel or promotion test.

- [x] Reserve seeds `20266169-20266188` before preregistration or instrumentation
- [x] Freeze court, privacy boundary, position sampling, equal-compute shared-world evaluator, integrity gates, and statistical analysis in [M-310 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-310_live_loss_collection_preregistration.md)
- [x] Record registration and no-strength/no-promotion status in the seed ledger

### Task M-311: Execute the M-310 live collection and model-based candidate audit - active

Implement only the preregistered live telemetry and offline evaluator, validate privacy and candidate parity, build the Rust extension if changed, and run the 20-game observational collection serially on seeds `20266169-20266188` within its four-hour cap. Run the integrity validator and offline candidate stage within its two-hour cap. Publish completion/exclusion counts and game-cluster uncertainty. No strategy change, strength claim, promotion, or reuse of these seeds.


**Goal:** discover and lock a stronger Rust search package for rung 13, then clear the ladder in order through macondo-elite. EX-239 remains governed by its frozen preregistration. For hypotheses after EX-239, use the owner-approved exploration lane and its expanded exploration tools: coherent multi-part packages, relaxed exploration search settings up to 6,000 ms per Mitsake decision, and up to 8 hours of effort per hypothesis. Cap each five-game screen at 2 hours and each justified 20-game exploration confirm at 4 hours; early stop on correctness failure or clearly harmful evidence when appropriate. Before panels, require focused correctness checks, Rust/Python parity where applicable, and a release build; preserve all project quality floors. Compare treatment and control at matched exploration compute, report actual compute, and replay completed panel games. Exploration results guide discovery only: the formal rung-13 clear still requires a separately preregistered significant-win confirm on the frozen EX-182 court. Evidence base: [`M-218_external_mechanism_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-218_external_mechanism_survey.md) · current prereg [`EX-239`](../ai-vault-scrabble/AI_Vault/experiments/EX-239_antithetic_rack_pairs_preregistration.md) · [`RESEARCH-EXPLORATION-POLICY.md`](../docs/spec/RESEARCH-EXPLORATION-POLICY.md).

### Task M-216: Recover environment + baseline gates

**Description:** Verify the mandated Windows test path (project venv, maturin, pytest) and record the pre-change gate.
**Acceptance criteria:**
- [x] `pytest --tb=line --override-ini addopts= -q` baseline recorded (green after phase-pin update)
**Verification:** session checkpoint; no code claims without it.

### Task M-217: EX-182 baseline timelines + loss audit

**Description:** Replay the EX-182 confirm seeds (`20263411`+ 10g) with `game_timeline_replay.py`; audit worst losses and determinism.
**Acceptance criteria:**
- [x] `traces/EX-182-baseline-timeline.jsonl` with 10 games
- [x] Loss-pattern notes (plies, phases, spread deltas) in the EX-206 results md
**Dependencies:** M-216.

### Task M-218: External mechanism survey

**Description:** Survey Macondo simming/inference/endgame, Quackle simulation, and public Rust engines; write a provenance memo with actionable mechanisms.
**Acceptance criteria:**
- [x] [`M-218_external_mechanism_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-218_external_mechanism_survey.md) with sources + license notes
**Verification:** memo cites upstream links; GPL code not copied.

### Task M-219: Package preregistration

**Description:** Select one primary search-core package, register fresh legal seeds, preregister its EX with pass/fail gates.
**Acceptance criteria:**
- [x] Seed block `20263711+` registered in `docs/plan/benchmark-seeds.md`
- [x] [`EX-206_depth2_inner_equity_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-206_depth2_inner_equity_preregistration.md) (hypothesis, court, gates)
**Dependencies:** M-218.

### Task M-220: Implement depth-2 inner static-equity eval

**Description:** Test-first rust-native knob `search_depth2_inner_eval=static_equity`: inner reply/counter select by score + leave(remaining); terminal value charges the opponent's post-draw rack.
**Acceptance criteria:**
- [x] `tests/test_m220_depth2_inner_equity.py` green
- [x] `maturin develop --release` installs; rust parity test for `best_play_static_equity`
**Dependencies:** M-219.

### Task M-221: Full gates + guardrail

**Description:** Rebuild native bindings; pass focused, full pytest, and solved-rung guardrail panels.
**Acceptance criteria:**
- [x] Full pytest exit 0 (**403 passed, 1 skipped** after M-220 + sequential halving)
- [x] `macondo-hasty-cgp` 5g guardrail not regressed (+19.4, knob-on court, artifact `M-221_guardrail_20263721_5games.json`)
**Dependencies:** M-220.

### Task M-222: EX-206 panel + timelines

**Description:** Run the preregistered SC-RUN 5g then confirm 10g vs `macondo-simming` on `20263711+`, plus same-seed timelines; publish JSON, diagnostics, and loss patterns.
**Acceptance criteria:**
- [x] SC-RUN 5g JSONs (EX-206, EX-207, EX-209) + confirm 10g JSONs (EX-207, EX-209)
- [x] Results mds with mean spread (95% CI) + gate classification (EX-206 crushed; EX-207 ambiguous; EX-209 SC-RUN +78.8 / confirm −15.7 ambiguous)
- [x] Timeline-script knob passthrough delivered; EX-220 matching timeline recorded. EX-221 matching individual seed traces recorded; five-game replay stopped at ~3.8 GB exact-search memory and limitation documented.
**Dependencies:** M-221.

### Task M-223: Disposition + routing

**Description:** Adopt, revise, or reject from evidence; update ladder/task/checkpoint state and open the next mechanism or rung.
**Acceptance criteria:**
- [x] EX-220 classified **crushed** (−56.0, 95% CI −120.0..+8.0; score rate .20); no confirm or promotion
- [x] EX-221 classified **crushed** (−101.4, 95% CI −161.9..−40.9; score rate 0.00); no confirm or promotion; rung 13 remains blocked
- [x] Checkpoint + DONE routing recorded; EX-222 opens a public-play-conditioned rack posterior experiment
**Dependencies:** M-222.

### Task M-225: EX-222 package and preregistration

**Description:** Use Macondo's public inference findings to define a new stateful public-play-conditioned rack posterior, register fresh seeds, and freeze one policy package.
**Acceptance criteria:**
- [x] M-218 addendum records Macondo PR #480/#531 mechanisms and GPL provenance; no source code copied
- [x] EX-222 preregistration written and seeds `20263901`–`20263920` registered before implementation/panel
**Dependencies:** M-223.

### Task M-226: Public-play rack posterior implementation

**Description:** Implement the preregistered particle posterior and residual refill-count sampling, then pass weighted rack particles into Rust depth-2 search. The model must use only public information and fall back to uniform sampling on unsupported transitions.
**Acceptance criteria:**
- [x] Python/Rust parity and legality tests for posterior samples and refill transitions
- [x] Telemetry reports posterior updates, particle count, ESS, fallbacks, and sampling time
**Dependencies:** M-225.

### Task M-227: EX-222 quality gates

**Description:** Rebuild Rust bindings; pass focused and full pytest before panel execution; run a solved-rung guardrail after substantive engine changes.
**Acceptance criteria:**
- [x] `maturin develop --release` succeeds
- [x] Full pytest green with no weakened floors (425 passed, 1 skipped on `cdac583` before EX-223)
- [x] `macondo-hasty-cgp` guardrail recorded
**Dependencies:** M-226.

### Task M-228: EX-222 panel + timelines

**Description:** Run the registered SC-RUN against `macondo-simming`; if not crushed, run the registered 20-game confirm. Replay matching seed timelines and publish full diagnostics.
**Acceptance criteria:**
- [x] JSON and results md with mean spread, 95% CI, score rate, cap-hit, posterior diagnostics, and loss patterns
- [x] Gate classified per S4; no promotion unless significant-win confirm
**Dependencies:** M-227.

### Task M-229: EX-222 disposition + routing

**Description:** Adopt or reject the belief package and open the next mechanism or advance the rung only if the confirm clears.
**Acceptance criteria:**
- [x] Update ladder state, plan snapshot, checkpoint, and routing index
- [x] Keep rung 13 blocked on crushed, loss, or ambiguous evidence
**Dependencies:** M-228.

### Task M-230: EX-223 win-probability objective

**Description:** Rank existing depth-2 trial values by a fixed normal-cdf win probability of the absolute margin. Constants are frozen in the EX-223 preregistration. No Macondo win-percentage table is copied.
**Acceptance criteria:**
- [x] Rust unit tests for the cdf and the saturation tie-break
- [x] `search_depth2_objective=win_prob` reaches Rust search and is rejected with incompatible allocators
**Dependencies:** M-229.

### Task M-231: EX-223 screen, confirm, and disposition

**Description:** Run the replacement SC-RUN on `20263961`–`20263965` after the `20263936` block aborted. Confirm on `20263961`–`20263980` because the screen was not crushed.
**Acceptance criteria:**
- [x] SC-RUN JSON plus results md with mean spread and 95% CI (screen +93.4, 95% CI +32.1..+154.7, not a clear)
- [x] Confirm classified ambiguous (−10.5, 95% CI −48.9..+27.9); no rung promotion
**Dependencies:** M-230.

**Task bodies archived:** M-118–M-204 → [`archive/todo-nwl23-m118-m204-completed.md`](archive/todo-nwl23-m118-m204-completed.md).

**Prior exit:** [`M-215_search_core_reply_cal_synthesis.md`](../ai-vault-scrabble/AI_Vault/experiments/M-215_search_core_reply_cal_synthesis.md) · checkpoint [`session109`](../ai-vault-scrabble/AI_Vault/session_checkpoints/2026-10-25-session109-m215-search-reply-cal-exit.md).

