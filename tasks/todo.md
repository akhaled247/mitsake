# Todo: NWL23 Macondo elite

**Initiative:** `NWL23-MACONDO-ELITE`  
**Plan:** [`tasks/plan.md`](plan.md) (snapshot)  
**Load rules:** [`AGENT_LOAD_RULES.md`](../ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md)  
**Constraints:** [`CONSTRAINTS.md`](../CONSTRAINTS.md)  
**Skill:** `.cursor/skills/scrabble-gated-dev/SKILL.md`

```text
LOOP|initiative=NWL23-MACONDO-ELITE|phase=M732_PROFILE_REPLY_FRESH_CONFIRMATION|status=ACTIVE|open_tasks=1|blocked=none|next=AUDIT_M729_FROZEN_CONFIGS_AND_SEED_LEDGER_THEN_PREREGISTER_M732|last_slice=M731_POST_DISPOSITION_THREE_FAMILY_SLATE|last_gate=M731_FIXTURE_ONLY_2_OF_3_ELIGIBLE_BAG_ONE_ROOTS_NO_VALUES|family_streak=Opponent_action_reply:1
```

**Current continuation (2026-11-17; M731 disposed, M732 selected):** M729 remains incomplete; all its seed blocks are retired and no paired analysis ran. Corrected file-lock probe reproduces WinError 5 under concurrent manifest readers; never inspect a live replace-on-write manifest. M730 stopped at 2/5 fixture roots; M731 stopped at 2/3 bag-one fixture roots. Neither computed values or labels. Retire local fixture seeds 7300001-7300021 and 7310001-7310020; M730/M731 proposed target ranges remain unused/unreserved. The three-family slate selects M732 Opponent action/reply: fresh-seed competitive reproduction of M729's frozen profile-conditioned reply policy. **Next:** audit M729 configs/analysis and current seed ledger; preregister a no-live-manifest-read collector and new seed blocks before code/reservation. No M729 logs/outcomes/seeds reuse; preserve every config/gate. No strength/default/champion/EX-182 changes. See `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-17-m731-infeasible-m732-selected.md`.

**Current mission continuation (2026-11-17; M723):** M722 passed Tier1 (10/10), corrected 9,856-call runtime (146.47s), and freeze, then stopped at the first target root's bundled parity check before native depth-2 values. Retire used source seeds 7220201-7220222 and unused reserved seeds 7220223-7220500; the action-support hypothesis remains untested. M723 is preregistered as a fresh-seed correctness-level continuation using Rust full-list order as canonical and separately checking Python/native legal sets and native top-12 prefix. Four focused parity tests pass; no target seeds are reserved. **Next:** implement M723 public-only collector, pre-call result shell, runner/analyzer/Tier1; then test one full root on fixture frame 7230001-7230020 and freeze before considering 7230201-7230500. Search family streak=2; after M723 use a different primary family. No production/default/champion/EX-182 changes. See M722 disposition/slate and M723 preregistration.

**Current mission continuation (2026-11-17):** M705 disposed after fresh data: 40 complete games/profile, 125 frozen states, integrity passed. Primary rack-Brier delta -0.0000127864 (stratified 95% CI [-0.0000533556,+0.0000267773]); advancement missed and upper endpoint >0 (inconclusive). HASTY harmed, SIMMING improved, and the equal-profile uniform guard failed. Retire seeds 20296538-20296617; next Macondo seed 20296618. Belief streak=1. M705 three-family slate selects M706 Opponent action/reply: test frozen M704 profile action maps as sampled depth-2 opponent replies under equal decision clocks versus current max-score and shared-T4 controls. **Next:** audit interfaces and preregister M706 before implementation or fresh seed reservation. No M705 label tuning, production/default/champion/EX-182 changes, or strength claim. See M705 disposition/slate.

**Current mission continuation (2026-11-16):** M694 Tier 1 retry passed 14/14 and its corrected source freeze verified, but the fixed RandomAgent fixture 6940001 yielded no eligible root. No MCTS simulations, utility values, or source cohort were produced. Do not rerun/replace fixture or reserve source frames 6940201-6940450 and 6941001-6941250. Search family streak=1. The M694 three-family slate selects a fresh competitive test of frozen M673 minimax-regret reply selection. See `ai-vault-scrabble/AI_Vault/experiments/M-694_disposition.md` and the current checkpoint.

**Next task:** audit the online SearchAgent/Macondo hook and compute parity, then preregister M695 before implementation or fresh seed reservation. Keep EX-182, defaults, and champion unchanged.

**Next task:** preregister M694 per `ai-vault-scrabble/AI_Vault/experiments/M-693_post_disposition_three_family_slate.md`: fresh quota-collected public-observation MCTS vs determinization/PIMC decision value on heldout worlds, equal simulation budget, explicit runtime counters. Keep champion/defaults unchanged.

**M675 complete, bounded mechanism supported:** see [disposition](../ai-vault-scrabble/AI_Vault/experiments/M-675_disposition.md). Four of five selected heldout legal roots had a positive exact clairvoyance gap; mean +5.90 spread points. Five dev roots matched the independent oracle. No strength inference. Local seeds 6750001-03 (instrumentation failure), 6750011-13, and 6750201-40 are retired; next fresh Macondo seed 20296238. M676 slate selects exact hidden-rack support contraction from opponent actions, prediction-calibration first. See M675 slate and checkpoint.

**M676 preregistered:** exact finite-support action-conditioned rack posterior at bag 1–3 versus fixed 64-particle T6/gamma=1 inference, prediction-only. First Tier 1 physical-subset oracle tests; then local label-blind runtime feasibility with seeds 6760001–6760020. No seeds reserved yet. Follow [`M676 preregistration`](../ai-vault-scrabble/AI_Vault/experiments/M-676_exact_low_bag_action_conditioned_belief_preregistration.md); do not collect Macondo data until both tiers and source freeze pass.

**M676 disposed as infeasible before Macondo data:** exact posterior math passed, but one of 28 local updates took 5.156s, exceeding the preregistered 2s maximum. Retire local 6760001–6760020; no Macondo seeds used. See [disposition](../ai-vault-scrabble/AI_Vault/experiments/M-676_disposition.md). M677 is selected for an infrastructure-only exact streaming softmax parity/latency test; preregister and freeze before using fresh local seeds.

**M677 complete:** streaming likelihoods matched materializing likelihoods on 26 fresh local states (max delta 1.67e-16, no move-count mismatches); exact posterior max TV 4.13e-16. Absolute local runtime gates passed, but paired likelihood median ratio was 0.999 with a severe streaming tail, so no speed advantage is claimed. Retire 6770001–6770020; no Macondo data. M678 selected from a three-family slate: shared rack-support GADDAG traversal; preregister exact parity before prototype work.

**M678 component complete:** five tests verified rack-compatibility bitsets exactly against a per-rack Counter oracle for duplicates, blanks, and prefix transitions. Frozen 100k-query synthetic microbenchmark: 27 rack support, 301,688 transitions, 0.196s bitset vs 19.726s naive (100.4x). Does not establish shared movegen speed. No seeds/game data. M679 selected to integrate bitsets into native GADDAG traversal; preregister and gate exact legal move/count/probability parity first.

**M679 complete:** Shared super-rack GADDAG likelihood matched independent per-rack legal counts/probabilities. On 27 local bag-1-3 states it was faster 27/27, median paired ratio 0.3473, max 183.25ms; no rack prediction or strength inference. Retire local seeds 6790001-20.

**M680 disposition:** Independent math audit corrected the old-rack prior from residual-pool multiplicity to full-rack physical-subset mass. Corrected exact expectation matched an independent full-rack/refill oracle; 7 focused tests passed. Local runtime passed on 35 states (median 38.08ms, max 1,554.22ms; 34/35 <=1.2s, all <=2s). The preregistered 180-game full Macondo cohort failed closed after 927.87s on helper panic `index out of range [0] with length 0`. No predictions or scoring; partial rack-label stream sealed and retired. Seeds 20296238-20296417 retired; next fresh seed 20296418. Belief family streak=2; M681 must use a different family.

**M681 disposition:** Tier 1 physical-index oracle parity passed on the focused fixture (9/9 tests). The fresh local cohort had 37 eligible games and 10 frozen roots per split. All 10 selected development treatment trees hit the 60s cap; no exact treatment, baseline, or cohort oracle values were obtained. Heldout policy values remain unopened. Classify as search feasibility failure, not a strategic falsification. Retire local seeds 6810201-6810240. See the M681 disposition and frozen artifacts.

**M682 disposed at development feasibility gate:** Five selected roots attempted; two completed, three exact-oracle calls hit the 60s cap, and seven remained. The registered 10/12 floor became unreachable, so no cohort regret statistics were computed and heldout values remain unopened. Retire local seeds 6820201-6820240. See [disposition](../ai-vault-scrabble/AI_Vault/experiments/M-682_disposition.md), partial/final artifacts, and continuation freeze. The three-family slate selects M683 Search structure: public-observation MCTS with shared information-state action statistics. First validate exact tiny-world observation semantics and hard worker deadlines; fresh roots only.

**Context:** Rung 13 cleared for the tested M595 package; current champion/default unchanged pending comparative adoption evidence. Lead court **EX-182**. Last phase **HALT** Track C ([`M-215`](../ai-vault-scrabble/AI_Vault/experiments/M-215_search_core_reply_cal_synthesis.md)).

**Owner decision 2026-10-31:** Complete preregistered EX-239 unchanged. After disposition, use the broader two-lane research process in [`RESEARCH-EXPLORATION-POLICY.md`](../docs/spec/RESEARCH-EXPLORATION-POLICY.md): integrated hypotheses are allowed; exploration may use up to 6000 ms/decision with bounded effort/panel time. Formal promotion remains on EX-182 and the existing significant-win confirm.

**Current research update (2026-11-11):** M430 corrected exact root perspective semantics and passed exhaustive Python/Rust checks. M431's preregistered same-budget diagnostic reduced exact continuation regret by 8.0 points on average across three reused bag-empty states (20????????0, 9????????5, 0????????0); all nine choices were legal and under 5.80s. This is a three-game-group mechanism signal, not strength evidence. The feature remains opt-in and disabled by default. M432 completed ten fresh games: six training exact-eligible rows all completed exact searches with unchanged actions; zero of five validation games had an eligible state, so its preregistered validation gate failed feasibility and no validation move values were opened. M433 is preregistered on seeds `20267265-20267284` to target fresh exact-endgame states with candidate slates ???????16; freeze its collector/runtime before collection. No strength or promotion claim; champion/default/EX-182 unchanged.

**Current research update (2026-11-13):** M536-M539 corrected the inference diagnosis: M532-M535 CGP snapshots contained no history, so no inference ran. History-aware GCG replay now passes exact parity on five states; budget10 true-leave LiftBits were positive in 3/5, but all 15 decisions expired the 3s context. This is opened-trace mechanism evidence only. Next M540 studies deadline-bounded inference; no competitive seed, champion, default, or EX-182 status changed.

---

## Phase S-SEARCH-CORE-REPLY-CAL (complete ???????? 2026-10-25)

All tasks **M-205????????M-215** checked; M-209 **HALT** (Track C). Full task bodies: [`archive/todo-s-search-core-reply-cal-completed.md`](archive/todo-s-search-core-reply-cal-completed.md).

---

## Phase S-BELIEF-SEARCH-CORE (ACTIVE)

### Task M-232: EX-224 deterministic counter-search replies

Preregistered `EX-224_counter_search_preregistration.md`; seeds `20263981`????????`20264000`, hasty guardrail `20264001`????????`20264005`. Original Rust inner reply lookahead, with three score candidates evaluated against a shared sampled own refill and best immediate counter. No EX-222/223 retuning.

- [x] Pre-change full pytest, focused counter-selection/legality tests, native rebuild, post-change full pytest (427 baseline / 434 post-change passed, 1 existing skip)
- [x] SC-RUN, eligible 20-game confirm, hasty guardrail, matching timelines and results
- [x] Disposition and routing: ambiguous confirm, no promotion; EX-226 registered

### Task M-233: EX-225 legal-state depth-2 transitions

Preregistration: `EX-225_legal_transition_preregistration.md`. Fresh seeds `20264006`????????`20264030` registered. Repair sampled refill order and terminal transitions through the existing native GameSnapshot kernel; exact threshold remains 6.

- [x] Pre-change full pytest: 434 passed, 1 existing skip (431.33s)
- [x] Independent native rollout witness: old Rust/Python trial -39.176 versus both rule kernels -88 (48.824 optimism); diagnostic-only binding
- [ ] Rules-oracle regressions for new legal-state kernel
- [x] Opt-in implementation, release native build, post-change full pytest (434 passed, 1 existing skip, 397.68s)
- [x] Screen, eligible confirm, guardrail, matching timelines and results
- [x] Disposition: ambiguous confirm, rung 13 remains blocked; next mechanism required

### Task M-234: EX-226 bingo-stratified hidden-rack worlds

Survey: [`M-234_bingo_sampling_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-234_bingo_sampling_survey.md). Preregistration: [`EX-226_bingo_stratified_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-226_bingo_stratified_preregistration.md). Seeds `20264031`????????`20264050`, guardrail `20264051`????????`20264055`.

- [x] Pre-change full pytest: 434 passed, 1 skipped (386.24s)
- [x] Deterministic lexicon-derived bingo rack classes, exact hypergeometric class mass, stratified Rust legal-state estimator
- [x] Rust tiny-bag tests for blank/duplicate patterns, exact class probability and unbiased weighted expectation
- [x] Release maturin build; Rust unit tests: 10 passed
- [x] Post-change full pytest: 434 passed, 1 skipped (385.44s)
- [x] Crushed 5-game screen (mean -53.0, 95% CI -92.45..-13.55; score rate 0.00); no confirm
- [x] Hasty-cgp guardrail, same-seed timelines and results; panel/replay divergence audited
- [x] Disposition: crushed, rung 13 remains blocked; EX-227 registered

### Task M-235: EX-227 branch-complexity clock allocation

Survey: [`M-235_chess_clock_allocation_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-235_chess_clock_allocation_survey.md). Preregistration: [`EX-227_branch_complexity_clock_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-227_branch_complexity_clock_preregistration.md). Fresh seeds `20264056`????????`20264075`, guardrail `20264076`????????`20264080`.

- [x] Reserve fresh screen, confirm and guardrail blocks before preregistration or code
- [x] External mechanism survey and frozen single-intervention preregistration
- [x] Pre-change full pytest: 434 passed, 1 skipped (381.65s)
- [x] Branch-complexity cap policy, focused tests (33 passed), Rust tests (11 passed), release build, post-change full pytest (435 passed, 1 skipped)
- [x] Crushed screen: mean -45.0 (95% CI -111.14..+21.14), score rate .20; no confirm
- [x] Hasty-cgp guardrail, same-seed timelines and results; effective cap saturated at 1800 ms in screen
- [x] Disposition: crushed, rung 13 remains blocked; EX-228 registered

### Task M-236: EX-228 root PUCT rollout allocation

Survey: [`M-236_go_puct_root_allocation_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-236_go_puct_root_allocation_survey.md). Preregistration: [`EX-228_root_puct_allocation_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-228_root_puct_allocation_preregistration.md). Fresh seeds `20264081`????????`20264100`, guardrail `20264101`????????`20264105`.

- [x] Reserve fresh screen, confirm and guardrail blocks before preregistration or code
- [x] Survey the next mechanism from Go Monte Carlo tree search and preregister one root PUCT intervention
- [x] EX-228 invalidated after timeline audit showed >96 visits (union supplied 14????????16 roots); preserve artifacts and consume seeds
- [x] Register corrected EX-229 seeds before implementation; pre-change pytest 437 passed, 1 skipped
- [x] Truncate PUCT root to 12; release build, Rust 11 tests, focused tests 35 passed, post-change pytest 437 passed, 1 skipped
- [x] EX-229 screen ???????10.8 (95% CI ???????85.16..+63.56); confirm ???????24.2 (95% CI ???????80.17..+31.77), score rate .40, ambiguous; guardrail +15.4 (95% CI ???????56.29..+87.09)
- [x] Same-seed screen, confirm, guardrail timelines; confirm 470 turns; visit audit 226 decisions, max roots 12, max visits 96, zero violations
- [x] Disposition: corrected PUCT ambiguous, rung 13 remains blocked; continue to next external mechanism

### Task M-237: EX-230 counterfactual move-choice rack belief

Survey source: Richards & Amir, *Opponent Modeling in Scrabble* (IJCAI 2007); the mechanism combines feasible rack hypotheses with a model of the opponent's move choice. Preregistration: [`EX-230_counterfactual_move_choice_belief_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-230_counterfactual_move_choice_belief_preregistration.md). Fresh screen `20264131`????????`20264135`, eligible confirm `20264131`????????`20264150`, guardrail `20264151`????????`20264155`.

- [x] Register fresh seeds and freeze a single hard counterfactual support filter (top 3 legal plays or within 15 points)
- [x] Survey and record external mechanism provenance; no source/data copied
- [x] Pre-change full pytest; implement posterior support filter and explicit fallback/ESS diagnostics
- [x] Release build, focused posterior tests, post-change full pytest
- [x] Crushed screen (mean -43.2; 95% CI -103.3..+16.9; score rate .40); no confirm; guardrail +77.4 (95% CI -12.8..+167.6); timelines and loss audit
- [x] Disposition: crushed, no promotion; EX-231 followed on fresh seeds

### Task M-238: EX-231 bingo quiescence disposition

Preregistration: [`EX-231_bingo_quiescence_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-231_bingo_quiescence_preregistration.md). Screen/confirm seeds `20264156`????????`20264175`; hasty guardrail `20264176`????????`20264180`.

- [x] Rust opt-in one-cycle extension after an opponent seven-tile bingo; release build and Rust/Python tests
- [x] Screen +24.6 (95% CI -61.43..+110.63); confirm -34.35 (95% CI -78.40..+9.70), score rate .30; ambiguous, no promotion
- [x] Guardrail +46.4 (95% CI -55.22..+148.02); screen, confirm, and guardrail timelines with bingo loss patterns
- [x] Results and disposition: extension did not clear rung 13; proceed to new mechanism

### Task M-241: EX-232 incremental cross-mask maintenance

Survey: [`M-241_incremental_crossmask_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-241_incremental_crossmask_survey.md). Preregistration: [`EX-232_incremental_crossmask_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-232_incremental_crossmask_preregistration.md). Seeds `20264181`????????`20264185`, eligible confirm `20264181`????????`20264200`, guardrail `20264201`????????`20264205`.

- [x] Register fresh seeds and preregister the single incremental cross-mask intervention
- [x] Pre-change full pytest: 439 passed, 1 skipped (385.80s)
- [x] Incremental updater and exact parity test; release build; Rust unit suite 13 passed; focused Python tests passed
- [x] Post-change full pytest: 440 passed, 1 skipped (383.98s)
- [x] Screen +9.2 (95% CI -78.72..+97.12), not crushed; confirm -2.35 (95% CI -44.00..+39.30), score rate .50, ambiguous
- [x] Hasty-cgp guardrail -41.0 (95% CI -155.36..+73.36), score rate .60; screen, confirm, and guardrail timelines complete
- [x] Results memo and disposition: no promotion, rung 13 remains blocked
- [x] Register fresh EX-233 seeds and preregister Go progressive widening as the next mechanism

### Task M-242: EX-233 Go progressive widening

Survey: [`M-242_go_progressive_widening_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-242_go_progressive_widening_survey.md). Preregistration: [`EX-233_progressive_widening_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-233_progressive_widening_preregistration.md). Seeds `20264206`????????`20264210`, eligible confirm `20264206`????????`20264225`, guardrail `20264226`????????`20264230`.

- [x] Register fresh seeds before preregistration and code
- [x] Survey progressive widening/unpruning in primary Go MCTS sources
- [x] Freeze one intervention: start with 4 roots, add one per 8 completed trials, PUCT within active roots, hard cap 12 roots/96 visits
- [x] Progressive widening allocator and fixed-schedule tests; release build; Rust 14 tests passed; focused tests passed; full post-change pytest 442 passed, 1 skipped (390.05s)
- [x] Screen +41.0 (95% CI -89.68..+171.68), not crushed; 20-game confirm +16.95 (95% CI -33.07..+66.97), score rate .45, ambiguous
- [x] Hasty-cgp guardrail +20.60 (95% CI -62.47..+103.67), score rate .60; all 3 timelines complete (screen, 20-game confirm, guardrail)
- [x] Result memo, loss audit, session124 checkpoint and routing updated; no promotion, rung 13 remains blocked

### Task M-243: EX-234 board-conditioned bingo-threat prior

Survey: [`M-243_board_conditioned_bingo_threat_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-243_board_conditioned_bingo_threat_survey.md). Preregistration: [`EX-234_board_conditioned_bingo_threat_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-234_board_conditioned_bingo_threat_preregistration.md). Seeds `20264231`????????`20264235`, eligible confirm `20264231`????????`20264250`, guardrail `20264251`????????`20264255`.

- [x] Register fresh screen, confirm and guardrail blocks before preregistration/code
- [x] Survey board-specific bingo probability mechanisms and freeze one candidate-board threat prior
- [x] Pre-change full pytest: 442 passed, 1 skipped (507.74s)
- [x] Implement and test exact public-tile weighting and board-conditioned bingo feasibility
- [x] Release build, Rust/focused tests, and post-change full pytest (444 passed, 1 skipped); guardrail floors unchanged
- [x] Run screen, eligible confirm, guardrail and matching timelines; classify with mean + 95% CI
- [x] Update results/checkpoint/routing; EX-234 is ambiguous, rung 13 remains blocked

### Task M-244: EX-235 bound-aware exact endgame transposition table

Survey: [`M-244_chess_transposition_bounds_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-244_chess_transposition_bounds_survey.md). Preregistration: [`EX-235_bound_aware_endgame_tt_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-235_bound_aware_endgame_tt_preregistration.md). Seeds `20264256`????????`20264260`, eligible confirm `20264256`????????`20264275`, guardrail `20264276`????????`20264280`.

- [x] Register fresh screen, confirm and guardrail blocks before preregistration/code
- [x] Survey chess alpha-beta transposition-table bound semantics and freeze one intervention
- [x] Pre-change full pytest: 442 passed, 1 skipped
- [x] Implement typed exact/lower/upper transposition entries in Rust exact endgame search
- [x] Validate against reference minimax and bound-probe tests; Rust 17/17, release build, focused tests 7/7, full post-change pytest 444 passed / 1 skipped
- [x] Run screen, eligible confirm, guardrail and all matching timelines; confirm is ambiguous (???????6.2, 95% CI ???????51.50..+39.10), no promotion
- [x] Update results/checkpoint/routing; rung 13 remains blocked

### Task M-245: EX-236 history-ordered exact endgame

Survey: [`M-245_chess_history_heuristic_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-245_chess_history_heuristic_survey.md). Preregistration: [`EX-236_history_ordered_endgame_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-236_history_ordered_endgame_preregistration.md). Seeds `20264281`????????`20264285`, eligible confirm `20264281`????????`20264300`, guardrail `20264301`????????`20264305`.

- [x] Register all fresh seed blocks before preregistration and implementation
- [x] Survey chess history-heuristic cutoff move ordering; freeze one exact-endgame action-ordering intervention
- [x] Run the EX-236 pre-change full pytest gate before code changes: 444 passed, 1 skipped (386.97s)
- [x] Implement per-solve history scores for Rust exact-endgame alpha-beta action ordering
- [x] Validate exact value against reference minimax and stable tie ordering; Rust 18/18, release, focused 7/7, post-change pytest 444 passed / 1 skipped
- [x] Run screen and guardrail with matching timelines; screen crushed (???????53.6, 95% CI ???????123.49..+16.29), no confirm; rung remains blocked
- [x] Update results/checkpoint/routing; proceed to a new mechanism

### Task M-246: EX-237 RAVE-style rack-leave evidence sharing

Survey: [`M-246_go_rave_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-246_go_rave_survey.md). Preregistration: [`EX-237_rack_leave_rave_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-237_rack_leave_rave_preregistration.md). Seeds `20264306`????????`20264310`, eligible confirm `20264306`????????`20264325`, guardrail `20264326`????????`20264330`.

- [x] Register all fresh blocks before preregistration and implementation
- [x] Survey Go RAVE/AMAF and freeze a sibling rack-leave sharing adaptation
- [x] Pre-change full pytest gate passed before code changes: 444 passed, 1 skipped (387.74s)
- [x] Implement direct/shared leave-value blending for final candidate ranking only
- [x] Verify physical rack-leave signatures, beta, sibling aggregation, and singleton no-op; Rust 20/20, release build, focused 46/46, post-change pytest 445 passed / 1 skipped
- [x] Screen ???????19.8 (95% CI ???????120.98..+81.38), eligible confirm ???????42.2 (95% CI ???????86.76..+2.36), score rate .30; ambiguous, no promotion
- [x] Hasty guardrail +47.6 (95% CI ???????16.54..+111.74); screen, confirm, and guardrail timelines complete; substantial replay divergence recorded
- [x] Results/checkpoint/routing closed; EX-238 registered on fresh seeds

### Task M-247: EX-238 independent parallel rollout batches

Survey: [`M-247_go_leaf_parallel_rollouts_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-247_go_leaf_parallel_rollouts_survey.md). Preregistration: [`EX-238_leaf_parallel_rollouts_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-238_leaf_parallel_rollouts_preregistration.md). Seeds `20264331`????????`20264335`, eligible confirm `20264331`????????`20264350`, guardrail `20264351`????????`20264355`.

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
- [x] Register EX-239 screen/confirm seeds `20264356`????????`20264375` and guardrail `20264376`????????`20264380` before preregistration
- [x] Freeze one intervention: four without-replacement rack pairs per candidate, independent residual draw orders, unchanged eight-trial arithmetic mean
- [x] Baseline full pytest: 446 passed, 1 skipped (439.87s)
- [x] EX-239 preregistration written; no implementation or strength panel has run

### Task M-249: EX-239 antithetic rack-pair implementation and gates ???????? complete

Preregistration: [`EX-239_antithetic_rack_pairs_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-239_antithetic_rack_pairs_preregistration.md). Implement `search_antithetic_rack_pairs` as a default-off Rust sampler; verify exact uniform rack marginals, without-replacement pair association, unchanged residual-draw marginals, and paired outcome diagnostics.

- [x] Implement and test the opt-in sampler without EX-238 parallel rollout batches
- [x] Rust tests 21/21, release build, focused tests 37/37, and full pytest 447 passed / 1 skipped; preserve all quality floors
- [x] Run registered screen (+18.4, 95% CI ???????64.12..+100.92), confirm (???????22.0, 95% CI ???????68.84..+24.84), hasty guardrail (???????12.4, 95% CI ???????52.43..+27.63), matching timelines, results, and disposition
- [x] No advancement: confirm ambiguous; rung 13 remains blocked

### Task M-250: Complete-game rollout survey and preregistration

Survey: [`M-250_complete_game_rollout_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-250_complete_game_rollout_survey.md). Preregistration: [`EX-240_complete_game_rollouts_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/EX-240_complete_game_rollouts_preregistration.md). Seeds `20264381`????????`20264415` registered before preregistration.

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
- [x] Reserve fresh EX-241 treatment/control screen, confirm, and guardrail blocks `20264416`????????`20264450` before preregistration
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
- [x] Register fresh EX-242 seeds `20264451`????????`20264485` before preregistration
- [x] Preregister the integrated information-set search package and gates before implementation

### Task M-255: EX-242 information-set MCTS implementation and gates

Implement the preregistered shared information-set tree with rack-legal opponent response subsets. Keep it default-off and preserve the frozen EX-182 promotion court.

- [x] Pre-change full pytest (450 passed, 1 skipped); focused UCB availability, tree-sharing, legal-response, and hidden-rack tests
- [x] Rust/Python wiring, release build, Rust 2/2, focused Python 2/2, rollout suite 28/28, post-change full pytest (452 passed, 1 skipped)
- [x] Registered treatment/control screens and treatment guardrail; treatment screen crushed (???????50.8, 95% CI ???????175.79..+74.19), so no confirms; all 15 same-seed timelines
- [x] Results, disposition, and session checkpoint; no promotion, rung 13 stays blocked

### Task M-256: Persistent rack SMC survey, fresh seeds, and preregistration

Survey full-history opponent-rack belief propagation using sequential Monte Carlo, then preregister one treatment/control exploration package. Keep the EX-222 move-likelihood and temperature fixed; promotion stays on the frozen EX-182 court.

- [x] Survey Scrabble opponent modeling and SMC resampling; document sequential hidden-rack transition, provenance, and limits
- [x] Register EX-243 blocks `20264486`????????`20264520` before preregistration
- [x] Preregister persistent history-conditioned particle filtering, exact known-draw conditioning, ESS resampling/fallbacks, matched-budget screens, confirm, and guardrail

### Task M-257: EX-243 persistent rack SMC implementation and gates

Implement the preregistered per-game hidden-rack particle filter and feed its weighted current-rack distribution to the existing Rust depth-2 simulator. Keep the mode default-off and the EX-182 promotion court unchanged.

- [x] Pre-change full pytest (452 passed, 1 skipped); focused SMC tests; post-change full pytest (457 passed, 1 skipped)
- [x] Python-to-Rust weighted-particle wiring; Rust sources were unchanged in this slice, so no release rebuild was needed
- [x] Registered treatment/control screens; treatment +19.2 (95% CI ???????91.67..+130.07), control ???????87.6 (???????141.01..???????34.19); no confirms because targeted replay showed 9/11 decisions falling back with `persistent_posterior_below_16`
- [x] Treatment timeline complete (124 turns); control timeline timed out before any rows, so it is recorded incomplete. Guardrail withheld after the core mechanism failed fidelity.
- [x] Results, disposition, and session checkpoint; no rung promotion, rung 13 stays blocked

### Task M-258: Action-conditioned particle proposal survey and EX-244 registration

Use a guided SMC proposal conditioned on the observed opponent play, with exact proposal correction; preserve the EX-222 action likelihood and all quality floors. Apply the owner-approved exploration lane after EX-239.

- [x] Survey guided sequential Monte Carlo proposals and ancestor-specific importance correction
- [x] Register fresh treatment/control screen, combined 20-game confirm, and guardrail seeds `20264521`????????`20264555` before preregistration
- [x] Preregister EX-244 correctness gates, 6000 ms exploration budget, 2-hour screen cap, and 4-hour confirm cap

### Task M-259: EX-244 guided rack SMC implementation and gates

Implement the preregistered observation-guided proposal and exact target-to-proposal correction. Keep it default-off. Run strength panels only after exact small-state enumeration, tile conservation, no-leak checks, and Rust/Python consumer parity pass. The frozen EX-182 promotion court remains unchanged.

- [x] Implement action-conditioned proposal and exact small-state proposal/importance-weight checks; focused tests and full pytest passed (458 passed, 1 skipped)
- [x] Release native build; Rust sources unchanged in the final Python proposal update
- [x] Amendment 1 treatment panel stalled after one line and produced no JSON; matched-control screen completed; outcomes recorded without a strength claim
- [x] Local multi-turn diagnostic found `guided_refill_action_no_support` history resets after several observed plays; Amendment 2 panels withheld at the registered fidelity gate
- [x] Results, seed disposition, and session checkpoint recorded; rung 13 remains blocked

### Task M-260: EX-245 cached move-generation context ???????? closed

Apply the post-EX-239 exploration policy to a matched 6000 ms screen of cached board-derived lane context. Formal promotion remains on EX-182.

- [x] Survey Wolges lane reuse and preregister EX-245 before implementation
- [x] Register treatment `20264591`????????`20264595`, control `20264596`????????`20264600`, confirm reservations `20264601`????????`20264620`, and guardrail `20264621`????????`20264625`
- [x] Release build, focused Rust/Python checks, and full pytest after implementation (459 passed, 1 skipped)
- [x] Treatment screen crushed at ???????46.8 (95% CI ???????134.67..+41.07); control ???????77.6 (???????260.55..+105.35); no confirm under the preregistered stop rule
- [x] Telemetry/replay gate failed: context counters absent; treatment replay stopped after two games when Macondo exceeded 4 GB without progress
- [x] Results, checkpoint, seed disposition, and routing updated; no rung promotion

### Task M-261: EX-246 staged pre-endgame search ???????? closed

Use the owner-approved two-lane policy: coherent integrated hypotheses are allowed, with up to 6000 ms per decision, an 8-hour effort ceiling, a 2-hour five-game screen, and a 4-hour 20-game exploration confirm when justified. Preserve the frozen EX-182 promotion gate. EX-245's unused reservations cannot be recycled.

- [x] Survey staged one-bag pre-endgame mechanisms and record MAGPIE/Macondo provenance and falsification risks
- [x] Register EX-246 treatment, control, confirm, and guardrail blocks before preregistration
- [x] Implement the frozen staged PEG package and diagnostic telemetry
- [x] Release build, full pytest (460 passed, 1 skipped), and 28 Rust tests passed
- [x] Replacement screen crushed (???????67.8, 95% CI ???????153.54..+17.94; score rate .20) and PEG fidelity failed (0 worlds, 1 fallback); no further EX-246 panels
- [x] Results, seed disposition, checkpoint, and routing updated; rung 13 remains blocked

### Task M-262: EX-247 chess-derived TT iterative PEG ???????? closed

Continue under `RESEARCH-EXPLORATION-POLICY.md`: coherent packages are allowed, up to 6000 ms/decision, 8-hour effort ceiling, 2-hour five-game screen, and 4-hour combined 20-game exploration confirm when justified. Promotion remains frozen on EX-182. EX-246's unused blocks are consumed reservations and cannot be recycled.

- [x] Survey chess iterative deepening and transposition tables; record IJCAI/Stockfish provenance and risks
- [x] Register fresh EX-247 blocks before preregistration
- [x] Freeze stage budget, balanced screen, bounded TT, correctness/fidelity gates, and stop rules
- [x] Release build, 29 Rust tests, focused wiring/schema tests, and full pytest (463 passed, 1 skipped)
- [x] Treatment screen crushed (???????54.8, 95% CI ???????141.48..+31.88; score rate .40); finalist completion failed and TT had zero hits/cutoffs
- [x] Results, checkpoint, seed disposition, and routing updated; no control or confirmation panel; rung 13 remains blocked

### Task M-263: EX-248 chess-derived late-move reductions disposition

EX-248 tested chess-derived late-move reductions for bounded one-bag PEG search under the post-EX-239 exploration policy. Its screen was positive but noisy; the independent treatment confirm had zero eligible states, so no LMR causal claim or promotion was made.

- [x] Survey chess-derived LMR and preregister the bounded PEG treatment under the exploration lane
- [x] Register and consume independent treatment/control screen, confirm, and guardrail seeds `20264701`????????`20264735`
- [x] Complete release build, Rust/Python tests, full pytest, screens, confirms, guardrail, and same-seed timelines
- [x] Classify EX-248 as exploration-ambiguous; confirm had zero eligible PEG decisions, so no LMR causal claim or rung promotion
- [x] Write results/checkpoint and update seed ledger; continue with a new mechanism

### Task M-264: EX-249 chess aspiration windows for bounded PEG

Survey aspiration-window search and preregistered an integrated iterative-TT PEG treatment with geometric window widening. The post-EX-239 exploration policy applies; rung promotion remains frozen on EX-182.

- [x] Survey official Stockfish iterative-deepening aspiration-window mechanism and document provenance
- [x] Register fresh independent EX-249 seed blocks `20264736`????????`20264770` before preregistration and code
- [x] Preregister value-equivalence, activation/fidelity, quality, and exploration panel gates
- [x] Implement aspiration windows and focused correctness/parity checks; release build
- [x] Run replacement treatment screen; complete same-seed timeline; record interrupted control block as consumed
- [x] Stop after the preregistered fidelity gate failed: zero finalist worlds and zero aspiration re-searches
- [x] Write results/checkpoint and route next mechanism without rung promotion

### Task M-265: Survey and preregister EX-250 principal-variation search

Survey chess PVS and test zero-window scout searches for later actions in the existing one-bag PEG alpha-beta. Register fresh seeds before preregistration and implementation. Continue with aspiration off; promotion remains on EX-182.

- [x] Register independent treatment/control screen, confirm, and guardrail blocks `20264776`????????`20264810`
- [x] Document primary-source mechanism, value-equivalence proof plan, fidelity gate, and stop rules
- [x] Preregister EX-250 before coding; implement PVS with Rust/Python counters, exact-value fixtures, release build, and passing tests
- [x] Mark interrupted treatment `20264776`????????`20264780` consumed; amendment 1 registers replacement treatment screen `20264811`????????`20264815`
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

EX-251 was crushed (treatment mean ???????59.0) and completed zero physical PEG worlds despite two finalist expansions. Survey the next speed mechanism and share only fully specified, depth-valid endgame transpositions across physical worlds and finalists. The owner-authorized post-EX-239 lane remains active; formal promotion remains frozen on EX-182.

- [x] Survey Macondo shared pre-endgame/endgame TT mechanism and local PEG state-key safety
- [x] Register fresh independent screens, conditional confirms, and guardrail seeds `20264851????????20264885`
- [x] Preregister EX-252 before code
- [x] Run pre-change full pytest, implement bag-aware decision-scoped TT reuse, add exhaustive safety fixture, rebuild and run full pytest
- [x] Run serial treatment/control screens; apply fidelity/crushed gates; replay completed games and write results/checkpoint

**EX-252 disposition:** treatment `20264896????????20264900` completed: mean spread `???????27.0` (95% CI `???????138.5..+84.5`), score rate `.40`, but zero PEG worlds and zero cross-world TT hits. Control `20264856????????20264860` timed out on its fifth game with no JSON; its four completed game lines are diagnostic only. No confirms ran; every EX-252 treatment/control block is consumed or unavailable for recycling. See [EX-252 results](../ai-vault-scrabble/AI_Vault/experiments/EX-252_shared_peg_tt_results.md) and [session143](../ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-02-session143-ex252-shared-peg-tt-fidelity-stop.md).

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
- [x] Disposition: treatment +4.0 (95% CI ???????77.5..+85.5), matched control ???????41.6 (???????104.9..+21.7); difference +45.6 (approx. Welch CI ???????64.9..+156.1), ambiguous; no rung clear
- [x] Record guardrail +28.6 (???????61.9..+119.1), 3????????2; diagnostic non-collapse only; checkpoint session145
- [x] Survey bound-guided anytime expansion in [M-270](../ai-vault-scrabble/AI_Vault/experiments/M-270_despot_bound_guidance_survey.md), register fresh EX-255 blocks, and preregister [EX-255](../ai-vault-scrabble/AI_Vault/experiments/EX-255_bound_guided_despot_preregistration.md)
- [x] Implement bound-guided scenario-policy expansion and correctness tests; Rust release tests 41/41, maturin release build succeeded, full pytest 471 passed / 1 skipped
- [x] Run serial treatment/control screens, eligible 10-game confirms, and registered hasty-cgp guardrail; no pytest/panel overlap
- [x] Replay all 35 completed games with mirrored court settings, analyze loss patterns and live/replay divergence, and record results in [EX-255 results](../ai-vault-scrabble/AI_Vault/experiments/EX-255_bound_guided_despot_results.md)
- [x] Disposition: treatment ???????90.8 (95% CI ???????140.4..???????41.2), control +10.1 (???????71.3..+91.5); difference ???????100.9 (approx. Welch CI ???????204.5..+2.7), significant treatment loss; guardrail +6.6 (???????116.9..+130.1), non-collapse diagnostic only; no rung clear
- [x] Reject bound pruning as too loose (zero prunes; mean confirm gap 147,539), survey separate implicit minimax backups in [M-271](../ai-vault-scrabble/AI_Vault/experiments/M-271_implicit_minimax_backup_survey.md), register EX-256 seeds, and preregister [EX-256](../ai-vault-scrabble/AI_Vault/experiments/EX-256_implicit_minimax_backup_preregistration.md)

### Task M-271: EX-256 implicit minimax heuristic backup

- [x] Survey, preregister, implement, early-stop after two harmful live games, and document the incomplete screen; see [EX-256 results](../ai-vault-scrabble/AI_Vault/experiments/EX-256_implicit_minimax_backup_results.md) and session147.

### Tasks M-272????????M-273: EX-257????????EX-259 rack-belief exploration

- [x] Survey and preregister resample-move belief (EX-257), direct draw-conditioned rack proposals (EX-258), and the corrected budget implementation (EX-259); keep the EX-222 likelihood fixed.
- [x] EX-257 screen missed its completion gate (11/57 full updates); retire its unused block.
- [x] EX-258 screen was crushed (???????65.2, 95% CI ???????127.0..???????3.4) and missed its particle-fidelity and total-budget gates; retire unused seeds.
- [x] Correct EX-259 inference-budget accounting; focused tests 26/26 and full pytest 481 passed / 1 skipped.
- [x] Run EX-259 treatment/control screens, 20-game exploration confirms, and the registered hasty-cgp guardrail serially; no pytest/panel overlap.
- [x] Replay all 45 completed EX-259 panel games, document compute/fidelity, panel/replay divergence, and loss patterns in [EX-259 results](../ai-vault-scrabble/AI_Vault/experiments/EX-259_draw_conditioned_budget_correction_results.md).
- [x] Disposition: confirms treatment ???????12.5 (95% CI ???????50.18..+25.18), control ???????68.0 (???????106.88..???????29.12), difference +55.5 (approx. Welch CI ???????0.4..+111.4), ambiguous; guardrail +55.2 (???????20.19..+130.59), diagnostic only. No rung promotion.

### Task M-274: Survey and preregister variance-aware allocation

- [x] Survey UCB-V root allocation and its transfer limits in [M-274](../ai-vault-scrabble/AI_Vault/experiments/M-274_variance_aware_root_allocation_survey.md).
- [x] Register fresh EX-260 screens, confirms, and guardrail `20265211????????20265265` before preregistration and implementation.
- [x] Preregister UCB-V over the EX-259 draw-conditioned rack model, matched `uniform_total` control, 48 total trials, and 5,000ms rollout cap in [EX-260](../ai-vault-scrabble/AI_Vault/experiments/EX-260_ucbv_draw_conditioned_allocation_preregistration.md).

### Task M-275: Implement and evaluate EX-260

- [x] Implement UCB-V and `uniform_total` root allocation with explicit 12-root / 48-total-trial limits and the preregistered reward normalization; keep the draw-conditioned posterior fixed across both arms.
- [x] Run focused allocation and particle-budget tests, Rust/Python parity where applicable, maturin release build, Rust release tests (47/47), and full pytest (484 passed, 1 skipped) before panels.
- [x] Run serial treatment/control screens and 20-game exploration confirms within the 8-hour effort, 2-hour screen-arm, and 4-hour paired-confirm caps; replay all 50 completed screen games and all 40 confirms.
- [x] Record compute, particle fidelity, panel/replay divergence, and loss patterns in [EX-260 results](../ai-vault-scrabble/AI_Vault/experiments/EX-260_ucbv_draw_conditioned_allocation_results.md). Treatment ???????48.75 (95% CI ???????88.96..???????8.54), control ???????22.95 (???????61.37..+15.47), treatment-control ???????25.8 (approx. Welch CI ???????81.41..+29.81); treatment significant loss vs Macondo, comparative effect ambiguous; no rung clear.
- [x] Do not run conditional hasty guardrail because treatment met the preregistered significant-loss rule; seeds 20265261????????20265265 remain reserved to that guardrail.

**Next seed:** EX-260 screens/confirms `20265211????????20265260` are consumed; its conditional guardrail `20265261????????20265265` remains reserved and unused. EX-261 launch blocks `20265266????????20265270` and `20265321????????20265325` were retired after court-validation aborts before completed games. Treatment screen `20265376????????20265380` completed and was crushed (???????40.8, 95% CI ???????102.39..+20.79, score rate .40); control/confirm/guardrail blocks through `20265430` are retired unused. Next fresh seed: `20265431`.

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

**EX-261 seeds:** Launch blocks `20265266????????20265270` and `20265321????????20265325` were retired after court-validation aborts before completed games. Treatment screen `20265376????????20265380` completed and was crushed (???????40.8, 95% CI ???????102.39..+20.79, score rate .40); all remaining blocks through `20265430` are retired unused. Next fresh seed: `20265431`.

### Task M-278: Strategic action abstraction survey and EX-262 preregistration ???????? complete

- [x] Survey feature-based Scrabble action abstraction and document prior-art boundaries in [M-278](../ai-vault-scrabble/AI_Vault/experiments/M-278_strategic_action_abstraction_survey.md)
- [x] Register EX-262 treatment/control screen, conditional confirm, and guardrail blocks `20265431`????????`20265485` before implementation
- [x] Preregister the strategic action abstraction, matched-budget control, fidelity gates, and stop rules in [EX-262](../ai-vault-scrabble/AI_Vault/experiments/EX-262_strategic_action_abstraction_preregistration.md)

### Task M-279: EX-262 screens, disposition, and conditional confirm ???????? complete

- [x] Confirm registered screens and same-seed traces; treatment +54.8 (95% CI ???????40.92..+150.52), control ???????83.8 (???????193.92..+26.32)
- [x] Run registered treatment/control 20-game confirms serially within the 4-hour cap
- [x] Replay all 40 confirm games with mirrored kwargs and summarize loss patterns and live/replay divergence
- [x] Write [EX-262 results](../ai-vault-scrabble/AI_Vault/experiments/EX-262_strategic_action_abstraction_results.md): treatment ???????26.35 (95% CI ???????71.74..+19.04), control +16.25 (???????30.06..+62.56), treatment-control ???????42.60 (approx. Welch CI ???????109.6..+24.4)
- [x] Record fidelity issue: treatment 7,074.7ms mean search/decision and .7029 cap hits vs control 5,494.4ms and .4333; comparison is not equal-compute
- [x] Dispose unused hasty guardrail and all seeds through `20265485`; next fresh seed `20265486`. No adoption or promotion.

### Task M-280: Live panel move/reply telemetry ???????? complete

Replay outcomes diverged from the actual EX-262 panel outcomes by a mean absolute 73.00 points/game for treatment and 65.05 for control; replay sign disagreed with live outcome in 5/20 and 3/20 games. Implement panel-time logging of actual selected plays, actual opponent replies, scores/spread, board/rack-public state, and per-decision search diagnostics without changing move selection. Validate record completeness and seat/turn alignment before using the data for causal loss attribution or fitting a risk term. Use the post-EX-239 exploration policy, keep promotion frozen on EX-182, and register any data-collection panel seeds before its preregistration.

- [x] Survey and preregister the live telemetry collection / response-exposure audit package
- [x] Add panel-only telemetry and focused schema/alignment tests; preserve existing engine behavior
- [x] Run EX-263 and audit all live turns; 120 events passed transition, seat, board, and public-information checks
- [x] Route the larger actual-reply audit to M-281; no engine defaults changed

### Task M-281: EX-264 actual reply exposure audit ???????? complete

- [x] Register seeds `20265491????????20265510` before preregistration and implementation
- [x] Run the 20-game observational panel within the approved exploration budget: mean ???????18.8 (95% CI ???????54.54..+16.94), 7????????13, .35 score rate; no rung claim
- [x] Validate all 516 live events; 251 following actual opponent replies averaged 32.77 points, with 33 ???????70 and 69/251 lead flips
- [x] Replay all 20 seeds with mirrored search kwargs; report low action agreement and divergence as a replay diagnostic only
- [x] Write [EX-264 results](../ai-vault-scrabble/AI_Vault/experiments/EX-264_live_reply_exposure_results.md); keep EX-182 as the formal promotion court

### Task M-282: EX-265 lead-flip extension ???????? complete

- [x] Survey chess selective extensions and preregister EX-265 before code; retain EX-182 promotion court
- [x] Run full pre/post pytest, release native build, native tests, focused court/trigger checks; no quality floors weakened
- [x] Complete both five-game screens and both 20-game exploration confirms serially; 9,205.4s combined confirm wall, no truncations
- [x] Replay all 50 games; verify 8,418/20,946 treatment activations and zero control activations; report panel/replay divergence and actual compute
- [x] Write [EX-265 results](../ai-vault-scrabble/AI_Vault/experiments/EX-265_lead_flip_extension_results.md): treatment ???????27.50 (95% CI ???????80.18..+25.18), control ???????7.45 (???????46.29..+31.39), treatment-control ???????20.05 (approx. 95% CI ???????85.50..+45.40); ambiguous, no promotion
- [x] Leave conditional guardrail `20265561????????20265565` unused under the preregistered substantive-evidence gate

### Task M-283: Survey and preregister EX-266 Gumbel root policy ???????? complete

- [x] Survey Gumbel-Top-k root policy improvement and record transfer limits in [M-283](../ai-vault-scrabble/AI_Vault/experiments/M-283_gumbel_root_policy_survey.md); explicitly distinguish EX-209 plain sequential halving
- [x] Register fresh treatment/control screen, confirm, and conditional guardrail seeds `20265566????????20265620` before preregistration and code
- [x] Freeze EX-266 treatment, rank prior, shared Gumbel draw, trial allocation, tie rules, runtime gates, and diagnostics in [EX-266 preregistration](../ai-vault-scrabble/AI_Vault/experiments/EX-266_gumbel_root_policy_preregistration.md)

### Task M-284: Implement and evaluate EX-266 ???????? active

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
- [x] Run paired treatment/control screens serially within 2h each. Treatment was crushed (???????58.4; 95% CI ???????141.24..+24.44; rate .20) and failed matched compute/deadline gates; no confirm or guardrail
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
- [x] Run paired screens serially within 2h each. Treatment was crushed (???????46.4; 95% CI ???????102.82..+10.02; rate .20), variance ratio 1.0323, and compute was 18.9% above control; no confirm or guardrail
- [x] Replay all ten completed games; publish [EX-271 results](../ai-vault-scrabble/AI_Vault/experiments/EX-271_rack_point_control_variate_results.md), checkpoint, and route next iteration

### Task M-296: Survey and preregister the next post-EX-239 exploration package - complete

EX-271 falsified rack-point control variates: treatment increased variance by 3.2%, was crushed on the screen, and consumed 18.9% more search compute than the matched court. EX-272 initial screens exposed a candidate-pool mismatch, and its corrected treatment was stopped after three losses (partial mean ???????83.7; no 5-game classification). Survey the next untried mechanism, register fresh seeds beginning at `20265916` before preregistration or code, and preregister one package under the exploration policy. Keep EX-182 as the only formal promotion court.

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
- [x] Corrected treatment stopped after three completed losses (???????171, ???????16, ???????64; partial mean ???????83.7, 0????????3) and six partial turns on seed `20265889`; no control run, CI, or formal crushed classification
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
- [x] Apply preregistered gates: not crushed; treatment-control compute mismatch +73.90% exceeds ????5%; no confirm or guardrail eligible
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

### Task M-311: Execute the M-310 live collection and model-based candidate audit - complete

Implement only the preregistered live telemetry and offline evaluator, validate privacy and candidate parity, build the Rust extension if changed, and run the 20-game observational collection serially on seeds `20266169-20266188` within its four-hour cap. Run the integrity validator and offline candidate stage within its two-hour cap. Publish completion/exclusion counts and game-cluster uncertainty. No strategy change, strength claim, promotion, or reuse of these seeds.

- [x] Validate 20/20 live games and all 242 search turns; integrity recheck reproduced the preregistered summary
- [x] Complete the fixed 80-position candidate audit: 77 complete, 79/80 actual moves in pool, 76 complete actual ranks
- [x] Publish game-cluster rank/regret intervals, bag-bin diagnostics, provenance note, sources, and continuation in [M-311 results](../ai-vault-scrabble/AI_Vault/experiments/M-311_live_candidate_audit_results.md)
- [x] Preserve rung-13 block and champion defaults

### Task M-312: Phase-specific rack-posterior feasibility - complete

The M-311 low-bag signal motivated an offline audit of the existing observed-play posterior on the same fixed M-310 positions. The posterior was broad (low-bag median ESS 166.8/256) and expensive (median 3.38s, p90 8.98s), failing the preregistered feasibility gate for a phase-gated strength package. No panel or engine change. See [M-312 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-312_posterior_phase_audit_preregistration.md) and [results](../ai-vault-scrabble/AI_Vault/experiments/M-312_posterior_phase_audit_results.md).

- [x] Freeze the 80-position data subset, existing 256-particle model, metrics, thresholds, and no-strength status before computation
- [x] Reconstruct public views/actions from live trace; zero reconstruction errors
- [x] Run per-bin posterior concentration, fallback, and compute audit
- [x] Reject the phase-gated posterior screen under its registered feasibility rule

### Task M-313: Live reply-model data feasibility - complete

Audit whether the 238 actual live opponent replies in the M-310 cohort can support a public-information response-choice model, addressing M-215's replay-derived reply-label deficiency. Preserve game grouping, distinguish observable action/score data from hidden racks, and do not treat the model as a strength result. Decide whether sufficient data exist before registering any response-model intervention.

- [x] Preregister the live cohort, public-only rack hypotheses, and grouped feasibility gates
- [x] Validate 218 replies across all 20 games and 1,744/1,744 rack-world legal-action/score witnesses
- [x] Actual reply appeared in the top 12 in 77.81% of rack worlds; registered feasibility threshold passed
- [x] Publish limitations and next study in [M-313 results](../ai-vault-scrabble/AI_Vault/experiments/M-313_live_reply_choice_audit_results.md)

### Task M-314: Live reply-choice likelihood calibration - complete

Use a public-only latent-rack model and leave-one-game-out validation to test whether a fixed softmax over all legal static-equity moves predicts live Macondo replies better than uniform choice and frozen temperature 6. Correct the conditional rack proposal with its exact hypergeometric mass; group validation by game. This is model feasibility only. No search behavior change or strength claim. A positive result requires separate fresh-seed, matched-compute strength preregistration before any search implementation.

- [x] Freeze the 218 live replies, exact conditional rack mass, 64 worlds, full legal-move normalization, temperature grid, and leave-one-game-out split
- [x] Complete all 20 held-out games within the 2-hour cap (1,408.4 seconds)
- [x] Fitted temperature was 3 in all folds; held-out log likelihood beat both baselines with positive game-cluster intervals
- [x] Preregister fresh-seed EX-279 before implementation; see [M-314 results](../ai-vault-scrabble/AI_Vault/experiments/M-314_live_reply_likelihood_results.md) and [EX-279](../ai-vault-scrabble/AI_Vault/experiments/EX-279_normalized_live_choice_posterior_preregistration.md)

### Task M-315: EX-279 normalized live-choice posterior - complete

- [x] Implemented opt-in Rust-native normalized all-legal-move likelihood, frozen `tau=3`, 64 particles; defaults unchanged.
- [x] Release build, focused correctness, and Rust/Python probability parity passed (13 focused tests).
- [x] Timing gate passed on 20 frozen positions: median 931 ms, p90 2,887 ms, maximum 5,110 ms.
- [x] Paired five-game screen completed on `20266189-20266193`; full panel replays archived.
- [x] Treatment/control compute gate failed: treatment +13.65% vs frozen +/-5% band; search timer includes inference. Strength screen is inconclusive; no confirm or hasty guardrail ran.
- [x] Retired conditional confirm `20266194-20266213` and guardrail `20266214-20266218`; next strength seed remains `20266219`.
- [x] Archived replay terminal-spread divergence as a separate reproducibility anomaly; replays are not extra strength evidence.

See [EX-279 results](../ai-vault-scrabble/AI_Vault/experiments/EX-279_normalized_live_choice_posterior_results.md) and [session 180 checkpoint](../ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-07-session180-ex279-screen.md).

### Task M-316: Batch normalized rack likelihood evaluation - complete

- [x] Preregistered before implementation; fixed 20 M315 timing states, 64 particles, tau=3, same RNG per paired update.
- [x] Release build and focused tests passed (13 tests); Rust formatting and diff checks are clean.
- [x] All 20 posterior outputs matched within the registered 1e-12 tolerance.
- [x] Median full-update time improved 78.88%: 941.8 ms serial to 188.3 ms batched. p90 improved 2,856.7 ms to 2,041.1 ms; maximum 5,018.4 ms to 4,224.9 ms.
- [x] Routed the opt-in normalized posterior through the batched implementation; defaults unchanged.

See [M-316 results](../ai-vault-scrabble/AI_Vault/experiments/M-316_batched_softmax_timing_results.md) and [preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-316_batched_softmax_timing_preregistration.md).

### Task M-317: EX-280 batched normalized posterior screen - complete

Fresh paired screen `20266219-20266223`, conditional confirm `20266224-20266243`, and hasty guardrail `20266244-20266248` were registered before EX-280 preregistration. The treatment is EX-279's exact tau=3, 64-particle posterior using M316 batching; control remains uniform rack sampling. The preregistration requires correctness, Rust/Python parity, release build, complete paired screen, non-crushed evidence, and treatment/control mean search compute within +/-5% before any confirm. Replay completed games and report any score divergence. See [EX-280 preregistration](../ai-vault-scrabble/AI_Vault/experiments/EX-280_batched_normalized_posterior_preregistration.md).


**Goal:** discover and lock a stronger Rust search package for rung 13, then clear the ladder in order through macondo-elite. EX-239 remains governed by its frozen preregistration. For hypotheses after EX-239, use the owner-approved exploration lane and its expanded exploration tools: coherent multi-part packages, relaxed exploration search settings up to 6,000 ms per Mitsake decision, and up to 8 hours of effort per hypothesis. Cap each five-game screen at 2 hours and each justified 20-game exploration confirm at 4 hours; early stop on correctness failure or clearly harmful evidence when appropriate. Before panels, require focused correctness checks, Rust/Python parity where applicable, and a release build; preserve all project quality floors. Compare treatment and control at matched exploration compute, report actual compute, and replay completed panel games. Exploration results guide discovery only: the formal rung-13 clear still requires a separately preregistered significant-win confirm on the frozen EX-182 court. Evidence base: [`M-218_external_mechanism_survey.md`](../ai-vault-scrabble/AI_Vault/experiments/M-218_external_mechanism_survey.md) ???? current prereg [`EX-239`](../ai-vault-scrabble/AI_Vault/experiments/EX-239_antithetic_rack_pairs_preregistration.md) ???? [`RESEARCH-EXPLORATION-POLICY.md`](../docs/spec/RESEARCH-EXPLORATION-POLICY.md).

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
- [x] Results mds with mean spread (95% CI) + gate classification (EX-206 crushed; EX-207 ambiguous; EX-209 SC-RUN +78.8 / confirm ???????15.7 ambiguous)
- [x] Timeline-script knob passthrough delivered; EX-220 matching timeline recorded. EX-221 matching individual seed traces recorded; five-game replay stopped at ~3.8 GB exact-search memory and limitation documented.
**Dependencies:** M-221.

### Task M-223: Disposition + routing

**Description:** Adopt, revise, or reject from evidence; update ladder/task/checkpoint state and open the next mechanism or rung.
**Acceptance criteria:**
- [x] EX-220 classified **crushed** (???????56.0, 95% CI ???????120.0..+8.0; score rate .20); no confirm or promotion
- [x] EX-221 classified **crushed** (???????101.4, 95% CI ???????161.9..???????40.9; score rate 0.00); no confirm or promotion; rung 13 remains blocked
- [x] Checkpoint + DONE routing recorded; EX-222 opens a public-play-conditioned rack posterior experiment
**Dependencies:** M-222.

### Task M-225: EX-222 package and preregistration

**Description:** Use Macondo's public inference findings to define a new stateful public-play-conditioned rack posterior, register fresh seeds, and freeze one policy package.
**Acceptance criteria:**
- [x] M-218 addendum records Macondo PR #480/#531 mechanisms and GPL provenance; no source code copied
- [x] EX-222 preregistration written and seeds `20263901`????????`20263920` registered before implementation/panel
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

**Description:** Run the replacement SC-RUN on `20263961`????????`20263965` after the `20263936` block aborted. Confirm on `20263961`????????`20263980` because the screen was not crushed.
**Acceptance criteria:**
- [x] SC-RUN JSON plus results md with mean spread and 95% CI (screen +93.4, 95% CI +32.1..+154.7, not a clear)
- [x] Confirm classified ambiguous (???????10.5, 95% CI ???????48.9..+27.9); no rung promotion
**Dependencies:** M-230.

**Task bodies archived:** M-118????????M-204 ???????? [`archive/todo-nwl23-m118-m204-completed.md`](archive/todo-nwl23-m118-m204-completed.md).

**Prior exit:** [`M-215_search_core_reply_cal_synthesis.md`](../ai-vault-scrabble/AI_Vault/experiments/M-215_search_core_reply_cal_synthesis.md) ???? checkpoint [`session109`](../ai-vault-scrabble/AI_Vault/session_checkpoints/2026-10-25-session109-m215-search-reply-cal-exit.md).



- [x] EX-280 completed both five-game arms and all replay reruns; no truncation.
- [x] Treatment mean spread -8.2, control -25.8, paired +17.6 (approximate paired 95% interval [-100.2,+135.4]); exploratory result inconclusive.
- [x] Treatment search time 4,652.9 ms/decision vs control 4,233.9 (+9.90%); failed frozen +/-5% gate. No confirm/guardrail; conditional seeds retired.
- [x] Audited timer source: posterior inference is already included in `rollout_elapsed_ms`; do not add `posterior_sampling_seconds_total` when computing elapsed time.
- [x] Archived output and replay traces; no production default changed.

See [EX-280 results](../ai-vault-scrabble/AI_Vault/experiments/EX-280_batched_normalized_posterior_results.md).

M-318 confirmed nondeterministic Macondo actions on identical snapshots: 4 distinct moves in 20 repeated opening calls. See [M-318 results](../ai-vault-scrabble/AI_Vault/experiments/M-318_macondo_reproducibility_results.md).

### Task M-318: Macondo opponent reproducibility diagnostic - complete

Hypothesis: replay divergence is partly caused by Macondo's process-global `frand` RNG, which the CGP helper does not seed. Source audit shows `macondo-cgp-bot` parses each snapshot with `cgp.ParseCGP` / `game.NewFromSnapshot`; neither receives a game seed, while `BestPlay` and related Macondo bot utilities consume `frand.Float64`. Test this with repeated identical public CGP snapshots against the same pinned Macondo binary, then identify the smallest safe deterministic seeding seam. This is a harness diagnostics study only: no opponent or evaluation behavior changes until the mechanism and parity implications are documented and separately approved by existing project gates. Replays remain diagnostic; all previous panel outcomes stay valid.

- [x] Document EX-279/280 compute timer semantics and correct double-counted inference in result records.
- [x] Complete source audit of helper snapshot reconstruction and Macondo random consumers.
- [x] Build one identical legal CGP snapshot and call SIMMING_BOT 20 times; four actions appeared, with all calls completing in 1.118-1.222 sec.
- [x] Repeat calls differed. Source audit found no current helper seed path; `SeedBag` cannot control the separate process-global `frand.Float64` calls.
- [ ] Survey a local dependency-fork or injected RNG seam and preregister an action-distribution parity diagnostic before changing helper behavior. Keep frozen panels unchanged until deterministic same-seed replay and opponent-distribution parity are demonstrated.


### Task M-319: Seedable Macondo RNG seam audit - complete

M-318 confirmed stochastic choices on repeated identical CGP snapshots. Audit the pinned Macondo v0.13.8 implementation for the smallest injection point that deterministically controls all policy randomness while preserving the opponent distribution. Inspect seeded `Game.SeedBag` / `Simmer.makeRNGs` and remaining direct `frand.Float64` consumers in bot move sampling, filters, and turnplayer utilities. Do not modify Macondo, its dependency, helper behavior, or benchmark semantics until an action-distribution parity preregistration exists.

- [x] M-318 preregistered and completed: 20 identical CGP calls, four distinct actions; raw artifact retained.
- [x] Mapped reachable sampling calls: global `frand.Float64` in final move selection and filters; Simmer and bag have seeded per-thread/game paths.
- [x] Prototyped optional alternate global RNG seed and Game.SeedBag injection, preserving default helper path; separate repeatability tests follow.
- [x] Preregistered M320 before prototype implementation and kept the pinned helper unchanged.


### Task M-320: Optional seeded Macondo helper feasibility - complete

- [x] Added an isolated MIT-licensed `frand` fork and alternate helper with opt-in `MACONDO_BOT_SEED`; original binary/default path untouched.
- [x] Go package test/build and invalid-seed validation passed.
- [x] One anchor seed repeated consistently; 100 distinct seeds produced eight actions.
- [x] Five-position baseline/seeded screen completed. Per-position TV distances `[0.11,0.12,0.05,0.07,0.00]`; no gross-shift trigger. Entropy interval overlapped the preregistered small-effect band, so parity remains inconclusive.
- [x] Archived and corrected the wall-bound implementation error; completed frozen blocks without rerunning saved positions.

See [M320 results](../ai-vault-scrabble/AI_Vault/experiments/M-320_seeded_macondo_helper_results.md).

### Task M-321: Multi-seed helper repeatability - complete

- [x] Preregistered before testing; 20 distinct seeds repeated five times on the same CGP.
- [x] Only 13/20 seeds were stable. Seven returned multiple moves; seed 1 reproduced the earlier mismatch. Alternate helper rejected for deterministic replay/CRN or strength evaluation.
- [x] Saved full outputs and timing; no defaults or opponent definitions changed.

See [M321 results](../ai-vault-scrabble/AI_Vault/experiments/M-321_seeded_macondo_repeatability_results.md).

### Task M-322: Macondo thread-scheduling reproducibility diagnostic - complete

Hypothesis: M321 instability is caused by parallel `Stop99` simulation reaching different stopping states under scheduling variation. The pinned source exposes `BotConfig.SimThreads`; test the same 20 seeds, five invocations each, with the alternate helper forced to one simulation thread. This is diagnostic only; the default multi-threaded strength policy remains unchanged.

- [x] Preregistered single-thread setup and repeatability criteria before code change.
- [x] Implemented opt-in `MACONDO_BOT_SIM_THREADS=1` on the alternate helper; absent setting preserves existing thread count.
- [x] Ran 100 calls under five minutes; agreement improved to 18/20 seeds from 13/20, but seeds 10 and 14 varied.
- [x] Thread scheduling contributes but is not the only cause. Residual calls took about 1.05-1.10s; preregistered M323 varies only the deadline on these two seeds.


See [M322 results](../ai-vault-scrabble/AI_Vault/experiments/M-322_single_thread_macondo_repeatability_results.md).

### Task M-323: Macondo adaptive-stop deadline diagnostic - complete

M322 seeds 10 and 14 remained variable under `SimThreads=1` at about 1.05 seconds per call. Test the same two seed/CGP pairs with 10 repeats each and a 45-second helper timeout (still one thread). If the actions stabilize, the original context deadline likely truncated adaptive search; if not, `Stop99`, other global state, or an uncovered RNG remains. This cannot qualify the alternate helper for strength evaluation.

- [x] Ran all 20 bounded calls and preserved moves, times, hashes.
- [x] Seed 14 stabilized; seed 10 still varied once. Longer time partly helps but does not eliminate variation. Stop the determinism branch; no helper changes reach the official opponent.


See [M323 results](../ai-vault-scrabble/AI_Vault/experiments/M-323_stopping_deadline_results.md).

### Task M-324: Low-cost observed-play posterior particle ablation - complete

All 8/16/32 particle budgets preserved ?????=3 held-out reply fit on the 218-reply reused cohort. None passed native timing: medians were 63.8/81.1/118.3 ms and p90s 548/1,080/1,034 ms; 8 worlds matched 15/20 root actions, 16 and 32 matched 16/20. No strength panel ran. See [M324 results](../ai-vault-scrabble/AI_Vault/experiments/M-324_low_cost_posterior_results.md).

### Task M-325: Native legal-move cost profile - complete

Legal plays evaluated per rack strongly predicted native likelihood latency (Spearman ????=.877, state bootstrap 95% CI [.612,.994]). See [M325 results](../ai-vault-scrabble/AI_Vault/experiments/M-325_legal_move_cost_profiling_results.md).

### Tasks M-326/M-327: Compact and restricted top-K likelihoods - complete

M326's action-conditioned denominator was mathematically invalid and is retained only as an evaluation failure. M327's coherent top-K restricted policy missed observed Macondo actions and lost 15.85????????25.44 nats/reply; the generator still scanned all legal plays and yielded no material speedup. See [M326](../ai-vault-scrabble/AI_Vault/experiments/M-326_compact-softmax-denominator_results.md) and [M327](../ai-vault-scrabble/AI_Vault/experiments/M-327_topk-restricted-opponent-policy_results.md).

### Tasks M-328/M-329: Exact streaming and compact deduplication - complete

Streaming exact softmax matched every probability, with 3.4% paired median speedup. A compact `u128` dedup key preserved parity and improved paired median by 9.8%, below the 15% gate. The dominant cost remains move traversal/scoring. See [M328](../ai-vault-scrabble/AI_Vault/experiments/M-328_streaming-exact-softmax_results.md) and [M329](../ai-vault-scrabble/AI_Vault/experiments/M-329_compact-move-deduplication_results.md).

### Task M-330: GADDAG likelihood move generation - feasibility rejected

The opt-in minimized GADDAG passed the small exact-action fixture after fixing single-tile cross-word traversal, but needs 4,663,380 KWG nodes, exceeding the existing 22-bit capacity of 4,194,304. M-315 parity and runtime gates remain unmeasured. Result: [`M-330_gaddag-likelihood-movegen_results.md`](../ai-vault-scrabble/AI_Vault/experiments/M-330_gaddag-likelihood-movegen_results.md). No defaults or promotion settings changed.

### Task M-331: isolated wide-pointer GADDAG - complete

The isolated 64-bit-node index passed all gates: full 196,601-word lexicon, 4,663,380 nodes, 2.14s build, 472.5 MiB process peak working set, exact full-action/score/word parity and likelihood parity on all 1,280 frozen rack worlds, 34.4% median native likelihood speedup, and improved p90. Existing `.kwg` API/defaults remain unchanged. See [M-331 result](../ai-vault-scrabble/AI_Vault/experiments/M-331_wide-gaddag_results.md).

### Task M-332: wide-GADDAG particle budget curve - complete

Neither fixed budget passed. 96 worlds raised mean ESS to 51.7 but agreed with the 64-world root choice on 15/20 states. 128 reached 17/20 and mean ESS 69.2, but p90 update time rose to 2.53s (max 6.80s). Both had higher paired full-update p50/p90 than 64. A preregistration metric mismatch compared full update times to M-331 native-only call times; the disposition remains rejection under both the frozen thresholds and the paired 64 reference. See [M-332 results](../ai-vault-scrabble/AI_Vault/experiments/M-332_wide-gaddag-particle-curve_results.md). No strength seeds used.

### Task M-333: adaptive posterior compute allocation - complete

The registered ESS-triggered 64-to-128 posterior passed its amended 40-state model-matched mechanism gates: 37/40 root agreement with fixed128, 17.5% lower update time, zero fallbacks and exact hard-cap parity. EX-282 then completed adaptive/fixed64/uniform panels on `20266254-20266258`; adaptive mean was -43.4 and missed the non-crushed gate, so no confirm. See [M-333 results](../ai-vault-scrabble/AI_Vault/experiments/M-333_adaptive_ess_posterior_results.md) and [EX-282 results](../ai-vault-scrabble/AI_Vault/experiments/EX-282_adaptive_posterior_results.md). Adaptive remains opt-in.

### Task M-334: root legal-move generation with wide GADDAG - complete

Direct benchmark on 20 fresh local states: exact full-action parity 20/20. Trie p50 20.838ms; GADDAG p50 19.271ms, paired median speedup 4.88%, below the preregistered 20% gate. Trie/GADDAG p90 71.042/44.630ms; peak working set 683.3MB. No route change. See M-334 result memo and raw JSON.

### Task M-335: native depth-2 stage timing - complete

On 20 fresh local states, median call time was 4,979.5ms; movegen 2.31ms, root ranking 9.61ms, and residual 4,967.7ms. Residual exceeded 80% on 20/20. Stage-timing sanity passed, but two states changed actions across same-RNG cap-limited repeats and pre-instrumentation overhead could not be compared, so the registered screen is incomplete and no implementation claim is made. See [M-335 results](../ai-vault-scrabble/AI_Vault/experiments/M-335_native_depth2_stage_timing_results.md).

### Task M-336: fixed-work action reproducibility - complete

On the same 20 states, configured `trials=8`, cap 60s, and two identical-RNG repeated calls: all actions matched and no cap hit; each state's aggregate completed work count matched across repeats. The preregistered exact-eight-total-trials gate was based on a wrong counter interpretation (`trials` is per candidate), so mark the gate as a measurement-definition failure. See [M-336 results](../ai-vault-scrabble/AI_Vault/experiments/M-336_fixed_work_reproducibility_results.md). No strength seeds used.

### Task M-337: residual trial-phase profiling - complete

Opt-in timing quality gates passed on 20/20 states, same-action parity with M-336 was 20/20, no cap hits, and median full-call overhead was 0.19%. Reply generation was 50.48% of trial-body time at the median; >=60% in only 4/20 and <30% in 4/20, so neither support nor falsification threshold passed. Keep search defaults unchanged; see [M-337 results](../ai-vault-scrabble/AI_Vault/experiments/M-337_residual_trial_profiling_results.md).

### Task M-338: split residual trial remainder - complete

M-338's initial cross-run overhead comparison failed its quality gate; M-339's same-process interleaved recheck passed. M-340 then localized 99.92% of post-reply work after reply selection. M-341 attributed 93.93% of that interval to own response generation on all 20 states. See the respective result memos; timers remain opt-in.

### Task M-342: exact response-state duplication probe - complete

20/20 paired states, action/work parity, no caps, +0.12% median probe overhead. Exact `(board, rack counts, cross masks)` duplicate frequency was 0% across 3,072 response calls; falsification criterion met. Exact per-decision response memoization is not a useful next mechanism on this workload. See [M-342 results](../ai-vault-scrabble/AI_Vault/experiments/M-342_response_duplicate_probe_results.md).

### Tasks M-343????????M-345: anchor bound discovery - complete

Three independent exhaustive audits covered 27,526 legal moves and 1,174 anchors across the same 20 positions. The naive maximum-tile bound, rack-aware interval bound, and word-boundary-constrained rack-aware bound each had zero violations but were nonselective: median prunable anchor fraction 0%; M-345 reached 5.8% on only one state. Do not repeat interval-only bound refinements. See the [M-343](../ai-vault-scrabble/AI_Vault/experiments/M-343_anchor_bound_admissibility_results.md), [M-344](../ai-vault-scrabble/AI_Vault/experiments/M-344_rack_aware_anchor_bound_results.md), and [M-345](../ai-vault-scrabble/AI_Vault/experiments/M-345_word_boundary_anchor_bound_results.md) result memos.

### Task M-346: GADDAG shadow-bound feasibility - complete, compute gate failed

The opt-in lane-grouped shadow-bound search preserved exact best-action identity and exact orientation-bound oracle parity on 20 development and 20 held-out positions. Median node reductions were 24.25% and 33.13%, but median total wall reductions were -7.22% and +0.17%, below the unchanged +10% gate. Per preregistration, reject this path for the current architecture/workload; no strength panel, production routing, or default change. Preserve v0 formula failure and all variants. Results: [M-346](../ai-vault-scrabble/AI_Vault/experiments/M-346_gaddag_shadow_bound_results.md); raw JSON and reproduction commands are in that memo.

### Task M-347: board-only response repetition audit - complete, cache rejected

The M-347 probe preserved action/trial parity on all 20 states with +0.08% paired median overhead. Board-only repeats were 1.47% median (5.68% maximum; only one state >=5%), while M-341's cross-mask cost was 2.74% median of post-reply time. An exact board-to-cross-mask cache is rejected for this workload. Results and preregistration: [M347](../ai-vault-scrabble/AI_Vault/experiments/M-347_board_only_response_reuse_results.md), [prereg](../ai-vault-scrabble/AI_Vault/experiments/M-347_board_only_response_reuse_preregistration.md).

### Task M-348: wide-GADDAG best-response generation - complete, speed gate failed

The direct wide-GADDAG full-list plus deterministic best reduction passed exact action/count parity on 100 development and 100 held-out board/rack cases. Median latency gains were 5.87% and 7.33%, below the preregistered 10% gate; p90 improved on both. Build time was 2.27s, process working set 469.8MB, peak 682.9MB. No production route or strength panel. See [M348 results](../ai-vault-scrabble/AI_Vault/experiments/M-348_wide_gaddag_best_response_results.md).

### Task M-349: best-only wide-GADDAG collector - complete, speed gate failed

The best-only collector updated the incumbent during GADDAG traversal and preserved exact dedup/count/tie behavior. It matched both trie and M-348 full-list GADDAG on all 200 cases. Median speedups were 3.29% development and 5.55% held-out, below 10%; p90 improved. Close the GADDAG response route; no integration or strength panel. See [M349 results](../ai-vault-scrabble/AI_Vault/experiments/M-349_gaddag_best_only_collector_results.md).

### Task M-350: reply-model counterexample audit - complete

On reused M-310 data, 218/218 replies completed over 20 games using 16 public-conditional rack worlds. Mean score regret was 10.09 (game-cluster 95% CI [8.57, 11.61]); static-equity regret was 8.91 ([7.69, 10.18]). Exact action agreement was 30.46% with max-score and 35.78% with max-static-equity. Descriptive mismatch only: this is not true-hidden-rack likelihood, independent confirmation, or strength evidence. See [M350 results](../ai-vault-scrabble/AI_Vault/experiments/M-350_max_reply_counterexample_audit_results.md); defaults remain unchanged.

### Task M-351: opponent-model consistency corpus audit - complete, no eligible archive

No disjoint archived cohort contains the next-turn Mitsake rack observations needed for the public-uncertainty construction. M-310 is already used by M-313/314/350; later EX-279????????282 logs lack acting rack identities; M-333????????335 contain no observed Macondo actions. M-301 test remains sealed. No fit or seeds were used. See [M351 results](../ai-vault-scrabble/AI_Vault/experiments/M-351_opponent_model_consistency_corpus_audit_results.md).

### Task M-352: fresh live reply-observation collection - complete

Replacement collection completed on `20266279-20266298`: 20/20 games, zero truncations, 3,941.4s total. Integrity passed: 456 rows, 225 Mitsake search turns, all unseen-multiset checks passed, zero privacy violations. Initial seed `20266259` failed from a stale extension and is consumed; retire `20266260-20266278`. See [M352 results](../ai-vault-scrabble/AI_Vault/experiments/M-352_fresh_reply_observation_collection_results.md).

### Task M-353: held-out score/equity reply mixture - complete, rejected

The training fit chose `lambda=0.95` for an equity/score softmax mixture. On the frozen five-game held-out set, it lost against the fixed equity-only baseline in all five games: -0.00719 nats/reply (game-cluster 95% CI [-0.01230, -0.00308]). Reject this fixed mixture; do not retune on its held-out rows. See [M353 results](../ai-vault-scrabble/AI_Vault/experiments/M-353_reply_policy_mixture_results.md) and preregistration.

### Task M-354: paired-world variance audit - closed, prior evidence sufficient

Closed after evidence review: EX-220 tested shared complete worlds and was crushed; EX-016 tested isolated CRN, with no positive paired strength result and a runtime-ceiling failure; EX-239/M-249's within-candidate antithetic variant showed slightly positive, not negative, outcome correlation and an ambiguous panel. These are distinct mechanisms, but another generic CRN/antithetic screen would repeat known failures. See [M354 route closure](../ai-vault-scrabble/AI_Vault/experiments/M-354_common_random_numbers_route_closure.md). No new code or seeds used.

### Task M-355: paradigm-divergence audit - complete

See M-355 through M-360 result memos. Board exposure predicted next-reply score on a fresh 20-game trace (Spearman .320, game-cluster CI [.211,.423]), and the adjusted relation replicated on the same independent cohort (partial Spearman .228, CI [.073,.372]); this is diagnostic association, not causality or strength evidence. The exact-oracle route found 4/5 exact agreement within the current six-tile threshold and 4/7 seven/eight-tile positions with 10????????15 points of exact regret. Exact solves at seven/eight tiles averaged 16????????23 seconds and reached 45 seconds, so broad threshold expansion is infeasible and EX-221 remains closed. M-361 will examine whether existing PEG1 bounded continuation estimates identify the exact endgame errors under explicit compute budgets. No defaults changed; next fresh strength seed is `20266319`.

### Task M-361: bounded endgame continuation audit - complete, compute gate failed

Inspect and benchmark the already implemented PEG1 bounded continuation/iterative-TT path against the corrected exact minimax oracle on the fixed pooled M-360 positions. The hypothesis is that selective continuation can recover useful move ranking before the exact solver's prohibitive seven/eight-tile cost. Preregister the mechanism, oracle perspective, resource limits, metrics, and falsification rules before execution. Do not expand the exact threshold, alter defaults, or use strength seeds. First establish whether an existing callable diagnostic seam suffices; if a new seam is needed, keep it opt-in and isolated. M-360's exact oracle is the reference; reuse is diagnostic and cannot count as independent strength confirmation.

Results: 97/97 candidate identities/legalities and 12/12 recomputed exact root values passed. At 250ms/action, 72/97 PEG1 actions returned depth 3 (74.2%), below the preregistered 90% gate. On the nine positions with enough completed values, selected exact regret averaged 0.56 versus 2.22 for immediate-score ranking; only three of four positive-regret positions supported the pairwise test. Twenty-four candidates had completed depth 2 but their values were discarded after depth 3 timed out. See [M-361 results](../ai-vault-scrabble/AI_Vault/experiments/M-361_bounded_endgame_continuation_results.md). No strength evidence or production change.

### Task M-362: last-completed PEG1 iteration salvage - complete, development signal

Preregister and test whether the bounded iterative-TT continuation can preserve its last fully completed depth-1/2/3 value when a deeper iteration times out. On the reused 12-position M-360 set, usable candidate values increased from 72/97 to 96/97 (99.0%) at the same per-action deadline; all 97 candidate identities and 12/12 exact root values passed. Mean selected exact regret was 0.42 over 12 positions versus 2.50 for immediate score; on the nine shared-evaluable positions the salvage and control selected identical moves. This is a development-only availability result, not independent strength evidence. The diagnostic flag is default false and agent routing/defaults remain unchanged. See [M-362 results](../ai-vault-scrabble/AI_Vault/experiments/M-362_last_completed_iteration_salvage_results.md).

### Task M-363: independent endgame salvage diagnostic - complete, incremental gate failed

Collected 40 fresh privacy-bounded M-357 baseline games on seeds `20266319-20266358`; the M-310 audit passed all 40 games, 485 search turns, and privacy checks. Eleven eligible empty-bag positions were retained (3 with seven combined rack tiles, 8 with eight). Ten exact roots completed; one hit the 60-second cap. Treatment usable-action completion was 81/81 (100%), compared with 66/81 (81.5%) for depth-3-only control. On nine paired positions, treatment-minus-control exact regret was 0.0 (game-cluster bootstrap 95% CI [0,0]); the preregistered >=2-point reduction and CI-below-zero gates failed. Salvage did make one zero-regret choice where control had no completed action. PEG1 continuation regret was substantially below immediate-score ranking (means 0.1 vs 7.0 for salvage over ten positions). This confirms availability, not an incremental move-quality or general-strength improvement. Do not route or promote the diagnostic. See [M-363 results](../ai-vault-scrabble/AI_Vault/experiments/M-363_independent_endgame_salvage_results.md), [raw data](../ai-vault-scrabble/AI_Vault/experiments/M-363_independent_endgame_salvage.json), and [preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-363_independent_endgame_salvage_confirmation_preregistration.md). The next research question is fixed shared-budget allocation across endgame candidates; keep exact threshold, champion, defaults, and EX-182 unchanged. Next fresh strength seed remains `20266359`.

### Task M-364: shared-root alpha-beta endgame search - complete, quality gate failed

On the 12 reused M-360 states, a restricted root alpha-beta search with shared alpha and TT matched salvage's selected action on all 12 and had equal mean regret (0.417; paired delta 0, bootstrap CI [0,0]), failing the preregistered >=2-point quality gate. All 12 completed root depth four, averaging 292ms versus salvage's 758ms within a matched 2,000/2,250ms ceiling; this is a development efficiency signal only. A focused Rust fixture verifies fixed-depth parity with independent candidate searches and the zero-time fallback. The preregistration contained an impossible wording clause asking fixed-depth estimates to equal exact full-game action values; the discrepancy is documented in the results memo, so the run is descriptive development evidence only. No defaults, threshold, champion, or seeds changed. See [M-364 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-364_shared_root_alpha_beta_preregistration.md), [results](../ai-vault-scrabble/AI_Vault/experiments/M-364_shared_root_alpha_beta_results.md), and [raw data](../ai-vault-scrabble/AI_Vault/experiments/M-364_shared_root_alpha_beta.json).

### Task M-365: shared-root depth extension - complete, development gate failed

On the M-360 development set, 11/12 positions completed beyond root depth four (9 reached six, 2 reached five), within budget. All 12 selected the identical action as M-364 depth four; mean regret delta was 0 and 95% development cluster CI [0,0], failing the preregistered improvement gate. This weakens the insufficient-depth explanation and supports testing candidate coverage on fresh positions. See [M-365 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-365_shared_root_depth_extension_preregistration.md), [results](../ai-vault-scrabble/AI_Vault/experiments/M-365_shared_root_depth_extension_results.md), and [raw data](../ai-vault-scrabble/AI_Vault/experiments/M-365_shared_root_depth_extension.json). No settings or seeds changed.

### Task M-366: full-legal shared-root observation - protocol failure

The 40-game block completed on seeds `20266359-20266398`, but the collection command used `macondo-hasty` instead of required M-357 `macondo-simming`. M-310 rejected every game for seat/agent mismatch; no positions were analyzed. Preserve the panel, trace and failed audit. Seeds are consumed with no retry/substitution. See [M-366 results](../ai-vault-scrabble/AI_Vault/experiments/M-366_full_legal_shared_root_results.md) and [preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-366_full_legal_shared_root_preregistration.md). M-367 has a fresh registered block and explicitly pins the correct opponent.

### Task M-367: corrected full-legal shared-root diagnostic - complete, quality gate failed

The fresh 40-game M-357 baseline block on seeds `20266399-20266438` passed M-310 (470/470 unseen checks; zero privacy violations). Twelve empty-bag states were eligible (five with seven combined rack tiles, seven with eight); two exact roots timed out, leaving 10 paired states. Full legal increased exact-best coverage to 100% among solved roots from 90% for top-eight, but treatment-minus-control mean regret was only `-0.2` (game-cluster 95% CI `[-0.6, 0.0]`), failing the >=2-point and CI-below-zero gates. Treatment completed depth one or deeper on 11/12, but generally reached less depth than control. Do not tune or rerun candidate coverage on these states. See [M-367 results](../ai-vault-scrabble/AI_Vault/experiments/M-367_full_legal_shared_root_results.md), preregistration and raw JSON.

### Task M-368: broad depth-one screen, narrow deepening - complete, quality gate failed

The fresh 40-game M-357 baseline block on seeds `20266439-20266478` completed and passed M-310 (479/479 unseen checks; zero privacy violations). Nine empty-bag states were eligible (four with seven combined rack tiles, five with eight); one exact root timed out, leaving eight paired positions. Full-list depth-one PEG screening followed by top-eight deepening completed depth four in every state and used 39.1% of the matched budget at p95. Full legal coverage contained the exact best on 8/8 solved roots versus 7/8 for the static top eight, but mean treatment-minus-control regret was `+0.25` (game-cluster 95% CI `[0.0, 0.75]`): the screen made one two-point error and did not improve the control's zero mean regret. The frozen gate failed. Do not tune on these states; no strength claim or production change. See [M-368 results](../ai-vault-scrabble/AI_Vault/experiments/M-368_broad_screen_deep_narrow_results.md), preregistration and raw JSON. Seeds are consumed; next unused strength seed is `20266479`.

### Task M-369: protected top-eight plus broad-screen shortlist - incomplete before collection

**Disposition:** Closed incomplete before collection. Zero games/seeds were consumed; block `20266479-20266518` is retired unused, next fresh strength seed `20266519`. This is not evidence for or against the algorithm. See [M-369 results](../ai-vault-scrabble/AI_Vault/experiments/M-369_protected_broad_screen_results.md).

M-368's broad legal screen increased exact-best coverage but its depth-one PEG ranking selected a rank-29 move with two-point regret once, while control regret stayed zero. M-369 registered fresh seeds `20266479-20266518`, but closed before collection because the remaining effort cap could not accommodate the comparable collection plus M-310 and analysis. Zero games/seeds were consumed. The seed block is retired unused; next fresh strength seed is `20266519`. The implementation and provenance gate were verified, but the algorithm hypothesis was not tested. This is not evidence for or against the algorithm. See [M-369 results](../ai-vault-scrabble/AI_Vault/experiments/M-369_protected_broad_screen_results.md).

### Task M-371: paired-action confidence-sequence synthetic audit - complete, bounded calibration passed

M-371 tested anytime empirical-Bernstein action elimination in a bounded potential-outcome model. The frozen audit covered nine combinations of tie/small/clear gaps and common-noise fractions, 1,000 replicates per cell, familywise alpha .05, and no Scrabble benchmark seeds. Theorem 4's stitched-bound implementation had zero false eliminations in 9,000 trials, every Wilson upper endpoint 0.383%; small gap .02 never stopped early. This is calibration in one iid generator, not a strength result. See [M-371 results](../ai-vault-scrabble/AI_Vault/experiments/M-371_paired_cs_results.md).

**Result:** Calibration passed in the registered bounded model: 0/9,000 false eliminations; each Wilson upper bound 0.383%. At gap .06, mean stopping effort fell from 995.6 to 706.4 worlds as common-noise fraction rose from 0 to .9. Gap .02 remained at the full budget. This is not Scrabble or comparator evidence; see [M-371 results](../ai-vault-scrabble/AI_Vault/experiments/M-371_paired_cs_results.md).

### Task M-372: paired versus independent confidence-sequence comparison - complete; synthetic efficiency signal

Across eight held-out bounded synthetic cells, paired CS had zero false-best eliminations. At gap .06 it used 5.1????????29.6% fewer evaluations than independent-arm CS, depending on common-noise structure, with zero observed regret for all methods. At gap .02 no method stopped early. This is an efficiency mechanism signal only, not Scrabble validation. See [M-372 results](../ai-vault-scrabble/AI_Vault/experiments/M-372_paired_vs_independent_cs_results.md).

### Task M-373: live paired-return covariance diagnostic - complete; empty-bag design infeasible

Collected 40 serial M-357 `macondo-simming` observation games on seeds `20266519-20266558`; M-310 passed all 40 games, balanced seats, four-hour cap, no retry. Run M-310 before selecting all empty-bag roots with 7/8 combined rack tiles. On each root, evaluate the same top-12 legal actions against 64 independently sampled public-conditional opponent racks using the existing native `legal_state` diagnostic. Report pair covariance, variance ratio `Var(X_i-X_j)/(Var(X_i)+Var(X_j))`, and empirical ranges; no adaptive elimination or strength claim. See [M-373 results](../ai-vault-scrabble/AI_Vault/experiments/M-373_paired_return_covariance_results.md) and [preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-373_live_paired_return_covariance_preregistration.md). Next fresh seed: `20266559`.


### Task M-374: bag-positive paired-return covariance - interrupted by explicit user pause

Collect 40 fresh serial M-357 `macondo-simming` observation games on seeds `20266559-20266598`, balanced seats, four-hour ceiling, no substitutions/retries. Run M-310 first. Select the earliest bag-positive root per game with bag count 1?20 and combined rack tiles 7/8. On each, evaluate top `min(12, legal_count)` candidates on 64 public-conditional opponent-rack/draw worlds; require at least eight distinct rack multisets and at least eight complete roots. Primary: median root fraction of positive-covariance/variance-saving pairs, with 10,000-root-bootstrap median interval (seed `3740001`). No strength or confidence-sequence claim. See [M-374 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-374_bag_positive_return_covariance_preregistration.md). Interrupted after 644 trace rows (game indices 0-27; seeds `20266559-20266586`). The 40-game cohort is incomplete; no M-310 or analyzer ran, so there is no result. The no-retry/no-substitution seed block `20266559-20266598` is retired. On resume, preregister a fresh cohort starting at `20266599`.


### Task M-375: bag-positive covariance diagnostic ? complete; eligibility infeasible

The 40-game cohort on `20266599-20266638` completed and passed M-310 (485 valid search turns and unseen-multiset checks; zero privacy violations). The frozen 7/8 combined-rack filter produced zero eligible roots; no candidate returns were evaluated. Public telemetry showed 107 full-rack bag-positive turns (combined rack size 14) across all 40 games, supporting M-376 eligibility. This is a design failure, not a covariance result. See [M-375 results](../ai-vault-scrabble/AI_Vault/experiments/M-375_bag_positive_return_covariance_results.md).


### Task M-376: full-rack bag-positive shared-world covariance ? complete; mechanism signal observed

The fresh cohort on seeds `20266639-20266678` completed and passed corrected M-310 (40/40 games; 470/470 unseen checks; zero privacy violations). Forty roots completed 64 worlds each. The preregistered median root pair variance-saving fraction was 1.00 (bootstrap 95% `[1.00,1.00]`); median per-root mean paired/independent variance ratio was 0.513. This is a return-variance mechanism signal only, not move-quality, compute, confidence-sequence, or strength evidence. The first audit used the wrong experiment-id filter (`M-376` instead of `M-376-observation`) and is preserved separately; corrected audit passed before candidate analysis. See [M-376 results](../ai-vault-scrabble/AI_Vault/experiments/M-376_bag_positive_return_covariance_results.md) and [preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-376_bag_positive_return_covariance_preregistration.md). M-377 reserves seeds `20266679-20266718`.

### Task M-377: paired sequential move identification ? complete; diagnostic signal observed

The fresh M-357 `macondo-simming` cohort on seeds `20266679-20266718` passed M-310 (40/40 games; 515/515 unseen checks; zero privacy violations). The four frozen methods each used 384 discovery evaluations/root, with 256 holdout worlds. Thirty-six of 40 roots completed; four hit the preregistered 240-second cap. Primary paired-sequential minus independent-uniform holdout-regret difference: ???????2.068 points (root bootstrap 95% CI [???????3.629, ???????0.635]), meeting the registered diagnostic threshold. Descriptive mean regret: paired sequential 0.765, independent sequential 1.241, paired uniform 1.529, independent uniform 2.833. This supports candidate selection under the frozen depth-2 evaluator only; it is not strength, online compute, stopping-guarantee, or promotion evidence. See [M-377 results](../ai-vault-scrabble/AI_Vault/experiments/M-377_paired_sequential_move_identification_results.md) and [preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-377_paired_sequential_move_identification_preregistration.md). Seeds consumed; next fresh seed `20266719`.

### Task M-378: online paired sequential transfer ? no-go; compute comparison invalid

Both five-game arms on seeds `20266719-20266723` completed and passed M-310. The observed paired mean spread difference was +5.0, but is not interpretable as strength: control searched an untruncated equity-score union while treatment truncated to 12 roots. Completed depth-2 trial counters differed 30.94% (7,784 vs 5,376), failing the registered 5% parity gate. The frozen analyzer also expected `search_candidates`/`search_trials`, while panel output uses `candidates`/`trials`. Do not run conditional confirm seeds `20266724-20266743`; retire them unused. Full details and input hashes are in [M-378 results](../ai-vault-scrabble/AI_Vault/experiments/M-378_online_paired_sequential_transfer_results.md) and `M-378_screen_pair_diagnostic.json`. No strength or promotion inference.

### Task M-379: corrected online allocation comparison ? screen no-go; telemetry lost

M-378 exposed a treatment/control root-set confound: `equity_score_union` can return up to 24 moves, while paired sequential truncates to 12 and uniform did not. M-379 is preregistered and source-frozen with a restricted `uniform_fixed12` control and paired sequential treatment, both on the same stable top-12 roots. Per-decision telemetry records root IDs, visits, requested/completed calls, fallback, cap, and time. Same-state tests confirm identical ordered roots and exactly 96 completed calls; visit schedules match `[8]?12` and `[2]?6+[6]?3+[14]+[26]?2`. Rust 74/74, focused Python 82 passed, release build passed, full Python quality floor 566 passed/1 skipped; analyzer synthetic screen/confirm smokes passed. No games collected. Run control then treatment on fresh seeds `20266744-20266748`, M-310 both arms, then the frozen M-379 analyzer. Confirm seeds `20266749-20266768` are conditional. Exploration only; leave champion, defaults, and EX-182 unchanged.

M-379 control completed five games on `20266744-20266748`; M-310 passed 54/54 checks, but `merge_external_scores` dropped `depth2_decision_budget_records` from all game detail rows. Treatment was withheld, and remaining screen/confirm seeds are retired. The cohort has no paired strength estimate. See [M-379 disposition](../ai-vault-scrabble/AI_Vault/experiments/M-379_fixed_root_equal_budget_results.md).

### Task M-380: fixed-root telemetry survival gate ? screen no-go

M-380's control and treatment completed on `20266769-20266773` within the screen cap. M-310 passed both (64/64 and 58/58 unseen checks; zero privacy violations); all 116 eligible decisions passed the exact 12-root/96-call/fallback/cap gates. Paired mean delta was ???????57.6, failing the frozen `> -40` continuation threshold. No confirm or strength inference; retire `20266774-20266793` unused. Full report: [M-380 results](../ai-vault-scrabble/AI_Vault/experiments/M-380_fixed_root_telemetry_survival_results.md). M-380 telemetry pipeline itself is verified.

### Task M-381: elapsed-compute-matched paired sequential screen

M-381 completed on `20266794-20266798`. M-310 passed both arms; 57/57 control records passed 96 calls, but one of 58 treatment decisions capped at 143/144 with one fallback. The registered compute formula double-counted root generation; source-level full-decision ratio was 1.346. Mean spread `-37.0` is not strength evidence. No valid matched-compute comparison; retire `20266799-20266818` unused. Full report: [M-381 screen results](../ai-vault-scrabble/AI_Vault/experiments/M-381_screen_results.md). No production defaults, champion, or EX-182 changes.

### Task M-382: isolate position-dependent elapsed compute

M-381 had one treatment decision capped at 143/144 calls. Its registered compute sum added full `_choose_impl` wall time to the entire PyO3 native-call duration, so the counters overlap; source-level full-decision ratio was 1.346. M-382 used 10 identical public states: valid paired96/uniform96 median full-decision ratio 1.031 (95% bootstrap [0.919,1.231]); paired144/uniform96 ratio 1.450 ([1.115,1.765]). Its `rollout_ms` duplicated full decision time and `root_gen_ms` was the entire PyO3 call; neither is a stage measurement. No M-381 confirmation; its confirm seeds remain retired.

### Task M-383: correct search-stage elapsed-time instrumentation

M-382 confirmed `rollout_elapsed_ms` is full `_choose_impl` wall time and legacy `root_gen_seconds` times the entire PyO3 depth-2 call. M-383 is complete: explicit Rust root-movegen, Python native-call, and outer `SearchAgent.choose` timers; non-overlapping residual aggregation; legacy fields unchanged. Gates passed (Rust 75; focused Python 81; full Python 582 passed, 1 skipped; fmt passed). No timing or strength data were collected. See [M-383 results](../ai-vault-scrabble/AI_Vault/experiments/M-383_nonoverlapping_search_timing_results.md) and implementation freeze.

### Task M-384: held-state nested search-cost diagnostic

M-384 completed on 10 M-310-passing public M-377 states, excluding M-381/M-382 sources. All root IDs matched, all calls completed, no caps. Paired96/uniform96 full-decision ratio was 0.952 [0.916,1.023]; paired144/uniform96 was 1.462 [1.365,1.514]. The increase came from native post-root work (ratio 1.514); root movegen remained near parity. Timing-only, no strength inference. See [M-384 results](../ai-vault-scrabble/AI_Vault/experiments/M-384_held_state_nested_timing_results.md), raw data, analysis and freeze. Next test the M-377 paired selection mechanism at 96 evaluations/root as an exploratory budget-curve diagnostic; do not repeat M-380's failed strength comparison unchanged.

### Task M-385: low-budget paired racing move identification

Completed on 40 selected M-377 roots: 39 complete, one frozen 240-second timeout. Four methods each used exactly 96 calls/root. Paired sequential minus independent uniform holdout regret was ???????3.249 points (root-bootstrap 95% CI [???????4.917, ???????1.713]), meeting the exploratory signal gate. Development reuse only; no strength inference. See [M-385 results](../ai-vault-scrabble/AI_Vault/experiments/M-385_low_budget_paired_racing_results.md), raw JSON, progress journal, analysis/hash manifest, preregistration and freeze.

### Task M-386: fresh-position confirmation of low-budget paired racing

Completed on 40 new games, seeds `20266819-20266858`; M-310 passed all 40 with 477 unseen checks and zero privacy violations. Forty fresh public roots completed without timeouts. Four methods each used exactly 96 calls/root and 256 separate holdout worlds. Paired sequential minus independent uniform regret was ???????3.196 (root-bootstrap 95% CI [???????4.957, ???????1.534]), passing the unchanged signal gate. This is move-identification evidence, not playing-strength evidence. See [M-386 results](../ai-vault-scrabble/AI_Vault/experiments/M-386_fresh_position_paired_racing_results.md), analysis/hash manifest, raw results, trace, audit and freeze.

### Task M-387: evaluator-transition robustness of paired racing

On the same M-386 public roots, compare the four equal-96-call allocation methods under both `legacy` (online M-380) and `legal_state` (M-386 diagnostic) transitions. Register the primary paired-sequential versus independent-uniform regret contrast under `legacy`, retaining the M-385/M-386 ???????2 point and upper-95% gate. Use independent per-transition discovery and holdout streams; treat paired-uniform, independent-sequential, and legal-state contrasts as descriptive. No game outcomes, hidden racks, or new seeds. This is a same-state mechanism diagnostic, not strength evidence. If the paired signal is absent under `legacy`, investigate evaluator and opponent-policy alignment before another competitive panel. Keep champion/default/EX-182 unchanged.


### Task M-395: watchdog-bounded fresh public-position collection

M-394 was invalid before M-310: the frozen collector stalled during game 2 at turn 24 with no trace growth for roughly ten minutes while an engine search consumed CPU. No panel, audit, roots, or evaluator results exist; retire seeds `20266899-20266938`. M-395 passed its one-game feasibility probe in 144.8s with 24 trace rows and confirmed process reaping. M-396 reserves seeds `20266940-20266979` under a 1,200s per-game watchdog, five-second process-tree kill/reap, and 14,400s whole-run cap. Freeze and verify the 40-game watchdog before collection. If any game times out, retire the full cohort and do not substitute seeds. M-396 collection and M-310 passed, but analysis was invalid before calls because the frozen cloned runner expected M-394 identity. M-397 completed 33/40 roots; seven timed out/reaped, zero errors. Protected minus narrow regret was +4.847 (bootstrap 95% [+2.141,+7.861]), adverse to the protected policy and failing its gate. This is reused-state diagnostic evidence only; no strength inference. M-398 is now preregistered: paired-evidence challenger displacement on M-396 development roots, with separate RNG streams and the same 96-call budget. Freeze implementation/tests and verify input hashes before root evaluation; a positive result requires independent fresh-root confirmation. Reassess M-357 runtime and keep the M-394 protected-incumbent algorithm hypothesis separate from collector feasibility.


### Task M-398: paired evidence before protected-incumbent displacement

M-398 completed on the audited M-396 public trace: 34/40 eligible roots completed; six hit the 120s cap and were reaped; zero errors. Gated minus static protected regret was ?1.405 (root-bootstrap 95% CI [?3.662,+0.657]), failing the preregistered ?2/upper-CI signal. No challenger passed the six-world gate; gated regret remained 2.616 worse than narrow12. This is reused-position diagnostic evidence only. Do not retune on the same roots. See [M-398 disposition](../ai-vault-scrabble/AI_Vault/experiments/M-398_paired_displacement_gate_results.md).

### Task M-399: more finalist evidence on a fresh cohort

Preregister a 40-game M-357 public-position cohort on fresh seeds `20266980-20267019`. Test whether concentrating the same 96 discovery calls on the protected incumbent and one screened challenger (12 paired finalist worlds each) improves the displacement decision versus unconditional final-mean selection. Compare against frozen narrow12 paired sequential allocation on the same independent 64-world holdout. M-310 must pass before root extraction; panel outcomes and hidden information are forbidden method inputs. Freeze collector/watchdog/tests/settings before collection and analysis code/input hashes before evaluator calls. Apply 120s/root and 7,200s total analysis limits, minimum 30 roots, no retries. No strength inference, default change or promotion.


### Task M-401: variable-cardinality protected displacement gate ???????? complete; signal criterion failed

The fresh M-357 cohort on seeds `20267060-20267099` passed M-310 (40/40; zero exclusions/privacy violations; 478 unseen checks). The frozen analysis used each actual candidate pool size N=20..48. Thirty-one roots completed, nine hit the 120-second cap, zero were ineligible, and zero had integrity errors. Gated-minus-static protected holdout regret was -1.239 (root-bootstrap 95% CI [-2.360,-0.326]); despite an interval below zero, the preregistered mean <= -2 criterion failed. Mean regret: narrow12 2.799, static protected 6.034, gated protected 4.795. The gate selected no challengers; static selected on 9/31 roots. Retire this protected scout/displacement gate family for now; no strength inference or threshold retuning. See [M-401 disposition](../ai-vault-scrabble/AI_Vault/experiments/M-401_fresh_two_finalist_results.md), raw JSON and analysis manifest.

### Next: paradigm-shift diagnosis before M-402

Use fresh seed pointer `20267100` only after preregistration. Inspect M-385/M-386 paired-racing results, the current search objective and narrow12 candidate support, M-401 root-level diagnostics, and primary external sources. Generate and preserve at least three competing causal hypotheses for why protected breadth loses to narrow12; select a mechanism that is materially different from another finalist gate or parameter retune. Register the smallest falsifiable fresh-position experiment and freeze it before evaluator calls. No default, champion, or EX-182 change.

### Task M-402: batched normalized rack posterior fresh screen ? preregistered

Test whether routing M-314's validated tau=3, 64-particle posterior through M-316's exact-output batched evaluator closes EX-279's 13.65% whole-decision compute gap. Fresh paired five-game screen: `20267100-20267104`; control and treatment must use same seed/seat schedule. Conditional 20-game confirm: `20267105-20267124`; conditional hasty guardrail: `20267125-20267129`. Do not run conditional blocks unless M-310, correctness/release, non-crushing, truncation and +/-5% whole-decision compute gates all pass. Before any panel, hash/freeze the exact scripts, panel arguments, extension and lexicon. No parameter tuning. See [M-402 preregistration](../ai-vault-scrabble/AI_Vault/experiments/M-402_batched_softmax_fresh_screen_preregistration.md) and [paradigm-shift/source notes](../ai-vault-scrabble/AI_Vault/experiments/M-402_paradigm_shift_notes.md). No default, champion, or EX-182 change.

### Task M-402: batched normalized rack posterior fresh screen ? no-go

Both fresh five-game arms on seeds `20267100-20267104` completed without truncation and passed M-310 (5/5 each; zero exclusions/privacy violations; 59 and 66 unseen checks). Treatment mean spread was -64.8, failing the frozen non-crushing gate (> -40). Weighted full-decision compute was 4,901ms treatment vs 5,780ms control (-15.2%), failing the +/-5% match. Paired treatment-control spread mean was -9.2 (95% t CI [-180.3,+161.9]), inconclusive. Do not run confirm/guardrail; retire `20267105-20267129`. This is not strength evidence and does not falsify M-314 likelihood or M-316 batch parity. See [M-402 results](../ai-vault-scrabble/AI_Vault/experiments/M-402_batched_softmax_fresh_screen_results.md) and manifest.

### Next: M-403 identical-state compute diagnosis

Before any new panel, use held public states and interleaved repetitions to isolate posterior incremental cost and whole-decision time variance under frozen control/treatment options. Use exact M-380/M-383 timing boundaries where applicable; count the posterior inside total decision time and keep the 6,000ms court intact. No threshold or algorithm tuning on M-402 games. Fresh seed pointer is `20267130`, reserve only after registration.


### Research continuation: M-415 and M303 paradigm-shift data feasibility

M-414 rejected independent challenger warm starts: independent-start KG minus common-start regret was +2.710 (game-cluster 95% [+1.281,+4.214]) across 30 fresh roots. M-415 completed on fresh seeds 20267155-20267164; M310 passed 10/10 and all 30 roots met exact budgets. TTP minus paired-sequential regret was +0.350 (game-cluster 95% [-1.579,+2.153]); gate failed and the interval is inconclusive. These are move-identification results, not strength evidence. M-274/EX-260 already records an adverse UCB-V treatment, so do not repeat a conventional LUCB/UCB allocator without a distinct mechanism.

M303 data audit reads only M-300 training/validation: 19/8 complete game groups, 204/90 reconstructable opponent spatial transitions, complete-game terminal labels, and zero in-pool action identity mismatches. Five validation and one training teacher actions were out of candidate pool. M-416 fit one frozen compact logistic head on training and checked validation once; model-minus-constant game-macro Brier +0.000026, game-cluster 95% [-0.000121,+0.000168]. Feasibility gate failed; no strength inference. Do not tune on these validation groups. M-417 is preregistered and source/runtime frozen: 90 fresh games, 60/15/15 split, 18 batches, 2h/batch and 8h total; estimated 5.15h collection. Seeds 20267165-20267254 reserved. Next run the frozen collector, then audit training/validation only; keep test sealed. M-301 remains sealed. Session 244 and M-417 artifacts preserve details. Next unreserved seed 20267255. Champion/default/EX-182 unchanged.

**M-434 continuation (2026-11-11):** M433 was feasibility-only: two of fifteen validation groups met its frozen public filter, below the required five; no move-level validation values were opened. M434 now preregisters 5 training + 90 validation games on seeds `20267285-20267379`, preserving the same filter and outcome gate. Its cloned collector/audit are frozen and all 20 source hashes verify. Next run the M434 `--all` collector, then its public-only audit. If fewer than five validation groups qualify, stop before opening any validation move outcomes. No default/champion/EX-182 change.

**M-434 disposition:** The frozen run exceeded its 3,600-second training batch cap (34,573.723s), completed one training game, started but did not finish a second, and began no validation batches. Per preregistration the full block 20267285-20267379 is retired. No algorithmic inference. M435's supervised fresh cohort is active.

**M-435 live checkpoint (2026-11-11 20:47 local):** Supervised session 88867 remains live. Training and validation batch 01 are complete; validation batch 02 is in progress. Continue the existing process; do not launch a duplicate. Once the aggregate collector completes, run only the public audit first, and keep validation move values closed unless at least five validation groups qualify.

**M-435 disposition (2026-11-11):** Five batch manifests completed (25 games, 299 rows); validation batch 05 has a partial trace without a manifest; aggregate manifest absent and collector/supervisor are no longer running. Retire 20267380-20267474; no audit or outcome analysis. M436 is a training-only eligibility pilot against Macondo-hasty, with unchanged public filter and hard per-batch/whole-run process-tree caps.

**M-436 disposition (2026-11-11):** The frozen 15-game Macondo-hasty pilot completed in 425.066s (179 rows). Public audit found 11 empty-bag/combined-rack<=6 rows but zero groups with candidate slate>=16. Integrity/privacy checks passed; no move values/actions or validation/test data were analyzed. Stop the Macondo-hasty source line under its preregistered rule. Next investigate a structurally different adversarial endgame position generator, measuring only training public stratum yield until feasible; do not scale up this source or inspect M431 outcomes. M431 remains opt-in/default-off.

**M-437 disposition (2026-11-12):** Invalid launch before implementation freeze. Calling the supervisor with `--help` started collection because it had no parser. The process tree was terminated; no audit or artifact content was inspected. Preserve the generated files unopened and retire seeds 20267490-20267494. Do not retry. The frontier source-policy comparison remains untested. Next: preregister M438 on fresh seeds beginning 20267495, correct CLI/preflight, freeze all inputs, and verify hashes before launch.

**M-438/M-439 disposition (2026-11-12):** M438 pilot showed frontier self-play at 4/5 qualifying groups vs 2/5 controls, but fresh M439 replication found 11/30 vs 9/30 and failed the 12/30 minimum and Holm-corrected paired tests (p=.754 for both controls). No strength inference or M431 analysis. Do not build the downstream endgame cohort from frontier policy. Next isolate a direct rack-mobility proxy on synthetic/authorized public training fixtures; only preregister fresh source collection if the proxy is both feasible and measurably linked to legal candidate-slate width. M431 remains opt-in/default-off.


**M-446/M-447 disposition (2026-11-12):** Mobility source confirmation passed on 30 fresh paired seeds (20/30 qualifying groups vs 4/30 greedy and 11/30 equity; Holm p=.000145/.03178). M447 completed five training and fifteen validation games under that policy; public audit found 11/15 validation groups and 22 high-branch rows. M448 is preregistered and unlocked. Run its frozen validation regret comparison only; training remains closed, M431 remains opt-in/default-off, and no champion/EX-182 change follows without the existing gate.


**M-448 disposition (2026-11-12):** The 22 fresh mobility-source validation states all completed baseline and M431 exact solves; actions matched, regret delta was zero, maximum latency 1.449s. Preregistered no-signal: slate width >=16 did not activate timeout. Do not retest this stratum unchanged or promote M431. M449 should discover stronger public exact-complexity descriptors or legally generated difficult endgames, retaining independent development/validation splits.

**M-449 disposition (2026-11-12):** On nine M447 training states from five games, summed native reply counts across legal root plays correlated with exact nodes at rho=.650 vs .353 for ranked slate width; rack size was similarly associated (.685). One-ply branching missed a 6.17s/229,303-node case. Exploratory only; do not set a threshold or claim timeout prediction. Next M450: preregister a fresh held-out public-state cohort and descriptor comparison, with M447 validation left closed and M431 still opt-in/default-off.

**M-450/M-451/M-452 disposition (2026-11-12):** M450 failed to replicate reply-sum complexity prediction (rho .460 vs slate .467 on 19 rows/13 games). M451 actor-score-first root ordering cut exact nodes on all nine development rows (geomean .427) with exact utility preserved; M452 independent positions failed the frozen speed gate (geomean .968, 6/13 groups improved). Keep mode 0 as production default. Next M453: investigate shallow/PV-informed *internal* ordering on fresh development positions, recording exact parity and cost before any held-out confirmation.


### Current continuation checkpoint (2026-11-12)

M453 through M460 investigated internal and root ordering. M458 K=8/16/32 reduced mean time but failed the worst-group ceiling (2.29x to 2.87x); M459 D2/D4 controlled the tail but increased mean runtime and nodes; M460 did not make the K=8 trigger safer. M456 failed its public eligibility gate and exact outcomes stayed unopened, while M457 was an implementation error before collection. Champion, production defaults, and EX-182 remain unchanged.

**Next action:** preregister M460 as a development diagnostic for selective two-ply root ordering. Test whether a small two-ply screen comparing the baseline-first action with a limited candidate prefix can reject harmful reordering before the broad prepass. Use M458 only as development data for mechanism diagnosis; require a fresh seed cohort for confirmation. Do not retune K/displacement thresholds on M458/M459.


**M460 continuation update (2026-11-12):** The gated K=8 screen failed (wall GM .925, node GM .761, worst group 3.163x) and did not reduce nodes versus ungated K=8. Next preregister M461: search the baseline-first action first, then use two-ply ordering among only the remaining actions. Use M458 positions for development diagnosis only and reserve fresh positions for independent confirmation.


### M465 disposition and continuation

M465's 60-game fresh validation cohort produced 94 exact positions across 45 groups. Legal/exact correctness passed, but the preregistered Holm group-sign gate failed (adjusted p=.250/.1875/.250). The positive completion counts were sparse (2???4 discordant groups per budget), so M464 remains unconfirmed. Do not proceed to Macondo screening or change defaults from this result. Report and erratum: `AI_Vault/experiments/M-465_bounded_pvs_validation_results.md` and `M-465_analysis_gate_erratum.md`.

**Next research question (M466):** Is the small bounded-PVS completion signal reproducible when one independent cohort supplies materially more discordant game groups? If pursued, freeze the same mode-0/mode-13 comparison, 100/300/1000ms budgets, per-game-group completion fraction, and Holm procedure before collection. Use fresh seeds, one confirmation attempt, and a predeclared information/compute cap. Do not select a single favorable deadline after M465. If the larger cohort remains inconclusive or shows harm, archive the signal and move to a different search-control mechanism. No promotion or strength claim absent a subsequent equal-budget Macondo panel and EX-182 court.

**M466 execution checkpoint:** M466 is preregistered/frozen for one 360-game fresh replication, seeds `20267765-20268124`, with 72 five-game batches. Freeze SHA-256 `9268167481874907b9794b3496b2aed73ca9c55fb412f02ff7eecf35c8dbc238`; supervisor `--preflight` passed. Start `mitsake/.venv/Scripts/python.exe mitsake/scripts/m466_generator_supervisor.py`. After complete, run `m466_public_audit.py`; only if >=200 groups pass, run analyzer `--preflight`, then analysis. Do not change modes, deadlines, endpoint, or Holm gates.


**Current research update (2026-11-12):** M466 replicated bounded PVS endgame completion gains on 533 positions/267 groups and passed its frozen tests; M467's authorized five-game screen then failed the 1,200 ms feasibility gate in early control telemetry (9/16 search decisions over, max 1,459.9 ms). Control was stopped before treatment; seeds 20268125-20268129 retired, no strength inference. Next isolate deadline enforcement and fixed-state overhead before preregistering any new Macondo screen. See the M467 result report and partial trace. No defaults/champion/EX-182 changes.


**Current research update (2026-11-12):** M468/M469 timing diagnostics found the native decision cap needs slack for native call granularity and one-time startup. M470 passed warmed 0-vs-300ms reserve feasibility on 32 states/four fresh trajectories (10/64 control overruns; 0/64 treatment, max 1,084ms). M471's five-game matched-budget macondo-simming screen is preregistered on seeds 20268136-20268140 with root order 0 vs 13, both arms warmed and using a 300ms reserve. Focused endgame/parity/panel tests passed (29). Screen remains exploratory; no defaults/champion/EX-182 change.


### M477 continuation checkpoint (2026-11-12)

M477 falsified raw salvage of deadline-truncated posterior prefixes. On frozen high-cost state 3, only 3-4/64 rack likelihoods completed and weighted-prefix TVD equaled unweighted-prefix TVD in 5/5 repetitions. Ordinary states 1 and 2 completed 64 and weighting improved TVD versus unweighted proposals, so the unresolved question is decision value rather than distribution distance. Preserve the timeout fallback and defaults.

**Next action (M478):** preregister a public-state diagnostic comparing root-action regret and move changes for uniform versus full posterior rack sampling under paired common rollout randomness and matched compute. Use a new held-out cohort for evaluation; M403/M477 states may only develop the measurement. Freeze candidate pool, trial/compute budget, and reference estimator before collection. Do not permit partial posteriors or make strength/promotion claims from this diagnostic.


### M478 disposition and continuation (2026-11-12)

M478 falsified the preregistered one-reply regret hypothesis on the reused five-state development cohort: all five state-median posterior regret deltas were 0.000, despite 5/25 posterior-induced move changes. This evaluator does not measure full depth-2 return, so do not generalize the rejection beyond the proxy. M478 artifacts and interrupted attempts are archived in the vault.

**Next action (M479):** test shared posterior rack worlds across candidate roots as a common-random-number variance-reduction mechanism. Preserve each candidate marginal, compare paired versus independent posterior sampling at identical 48-trial/6s budgets, and evaluate on the same frozen 256-rack references. Since CRN may increase variance, retain the mechanism only if paired root-action regret improves. Use M476 states for mechanism development only; no strength or promotion claim.

**M479-M481 disposition:** Common posterior rack worlds did not improve regret across the five reused states after the deadline-loop defect was repaired. M480 fixed a paired-loop cap bug (fallbacks 7,725 to 226; max overrun 5,386 to 193ms). M481 passed the compute-validity gate but only one of five state medians improved; mean state-median regret delta -0.209. Retire the broad CRN hypothesis and do not repeat this cohort. Next preregister a fresh-state diagnostic asking which public state descriptors predict posterior-sensitive action changes, with a held-out state split and a fixed one-reply reference; no adaptive policy until that relation replicates. No strength or promotion claim.


### M482 disposition and next research cycle (2026-11-12)

M482's corrected five-group screen failed the 8-world pilot prediction and runtime gates: LO game-out RMSE skill -0.122 (gate >=.20), Spearman .351 (>=.40), and median/p90 runtime 595/1,997ms (limits 250/500ms). Fifteen posterior-updated states were eligible; five opening states were excluded from CV by a frozen checksum-verified reanalysis. The original result remains preserved; the corrected result supersedes only its CV summary. No strength inference, no defaults/champion/EX-182 changes. See [M482 report](../ai-vault-scrabble/AI_Vault/experiments/M-482_decision_leverage_results.md) and Session 247.

**Next: M483 fresh-state posterior-sensitivity descriptors.** Preregister before reserving seeds or collecting: test whether cheap public-state features predict the sparse state-level event that posterior and uniform rack models select different actions and the independent reference leverage. Candidate features may include bag phase, legal candidate slate structure, and posterior ESS only if already computed; explicitly include its compute cost. Use game-grouped development/held-out evaluation and a predeclared sparse-target score, with no feature selection on confirmation groups. Start at fresh seed `20268183`; no M482 state reuse for threshold tuning. Keep all behavior opt-in/default-off and EX-182 as the only promotion court.


**M483 divergence checkpoint:** `AI_Vault/experiments/M-483_paradigm_divergence.md` records six independent approaches. Selected next: test whether a fixed, low-cost set of public descriptors predicts the sparse one-reply reference action-change event on fresh held-out games. M482 provides prevalence context only (1/15 reference action changes); do not tune on it. First source-audit baseline root-ranking telemetry and feature acquisition cost. Then reserve seeds beginning `20268183`, preregister grouped evaluation with a prevalence baseline, precision-recall/top-k metrics, and minimum positive counts in development and held-out groups. M415's Top-Two Probability allocator remains retired; no strength or production inference from this descriptor study.


**M483 disposition:** Full-depth-2 reference feasibility passed on one archived development state: 768 candidate/world values, all finite and M310 candidate IDs matched, 18.45s. No posterior-value/strength claim. M482 one-reply proxy is too mismatched to production depth-2 to justify proxy descriptor training. Next M484: preregister a fresh-state, paired posterior-vs-uniform root decision-regret screen using independent full-depth-2 reference worlds. Reserve seeds starting `20268183` before preregistration. See [M483 results](../ai-vault-scrabble/AI_Vault/experiments/M-483_depth2_reference_feasibility_results.md).


**M484 disposition (2026-11-12):** Primary full-depth-2 decision-regret screen gate failed: posterior-reference advantage -0.153 points/state; only 2/5 game groups positive; cluster bootstrap 95% [-2.069,+1.971]. 13/15 posterior updates completed; two uniformly fell back. All 15 states evaluated in 1,320.8s. Reference action sensitivity was 5/13, higher than M482's one-reply 1/15, but no mean advantage. The preregistered paired world-level MC uncertainty was not retained by the runner; report this deviation and do not infer a positive effect. No confirm/default/champion/EX-182 change. Next M485: conduct a documented paradigm-divergence/source audit for distinct search mechanisms after M478-M484, preserve disagreements and choose a fresh falsifiable mechanism before seed reservation. Next seed `20268188`.

**M500 disposition / next action (2026-11-12):** The frozen direct 200-game characterization completed on seeds 20268578-20268777 with 0 truncations. W/D/L 88/2/110; mean spread -7.73, t95 [-20.71,+5.25]; inconclusive. Seat means were +9.78 starting and -25.24 second. First inspect the runner's seed and initial tile assignment under seat reversal; only then preregister a fresh, blocked seat-swap diagnostic. Do not pool M500 or change official EX-182 defaults/champion. See `AI_Vault/experiments/M-500_macondo_tf_200game_characterization_results.md`.

**M501 execution correction:** The paired-seat code path passed syntax, CLI, freeze-hash, and synthetic duplicate-seed ordering checks, but the first launch set `GOMAXPROCS=1` instead of the helper's `MACONDO_BOT_SIM_THREADS=1`. Retired seeds 20268778-20268877 after five complete and one partial game; do not analyze or reuse. M502 preregistered on fresh 20268878-20268977 with the correct helper thread setting. Reverify the freeze/environment before collection. No default/champion/promotion change.

**M502 execution correction:** The launch did not set `MACONDO_CGP_BOT_EXE`, so the runner selected the default helper instead of the frozen cgo-1p2 helper; its 1.2s timeout override was ineffective. Retire seeds 20268878-20268977 after one complete and one partial game; preserve 32 rows, no analysis. M503 preregistered on fresh 20268978-20269077 with the helper path explicit. Verify executable SHA and environment before collection.

**M503 execution correction:** The first game failed because the custom helper inherited `%APPDATA%/macondo/config.yaml` with v0.13.8 data-path; launch omitted `MACONDO_DATA_PATH`. Retire seeds 20268978-20269077, preserve partial telemetry, no analysis. M504 preregistered on fresh 20269078-20269177 with explicit v0.13.9 data path, frozen helper, decision cap, and thread count. Verify resolved model path before starting.

**M504 disposition / M505 next:** Full 100-pair block completed on seeds 20269078-20269177, W/D/L 94/0/106. Paired seat-assignment delta +31.27, 95% CI [-0.70,+63.24] (inconclusive); pair-average -3.63, CI [-15.89,+8.64]. No pooling with M500. M505 preregisters 200 fresh pairs to clarify this opponent-specific signal; see `AI_Vault/experiments/M-505_seat_assignment_confirmation_preregistration.md`. No production/default/champion change.

**M505 next:** Independently replicate the seat-assignment contrast on seeds 20269178-20269377 (200 pairs, 400 games), four sequential segments. Preserve per-segment outputs; aggregate only after all pairs complete. Frozen lower 95% bound >0 criterion; no pooling with M500/M504. Keep official defaults/champion/EX-182 unchanged.

**M505 complete / M506 next:** 200 fresh pairs, 400 games, zero truncations. Joint seat-assignment effect +26.66 (paired t95 [+4.79,+48.53]) supported; pair-average -3.45 (CI [-11.93,+5.04]), so overall strength unresolved. Do not pool. M506 preregisters a fresh fixed-agent-rack seat swap to separate move order from rack assignment.

**M506 next experiment:** Separate first-move order from rack assignment by keeping each agent's opening rack fixed across a paired seat reversal. Seeds 20269378-20269577, 200 pairs, four segments; fingerprint both racks and bag before outcomes. Primary paired t95 lower bound >0; M505-M506 rack component secondary. Implement opt-in only, verify on consumed fixture, freeze before collection.


## Current research continuation (2026-11-13)

M506 is closed as an attrition-affected diagnostic, not a completed 200-pair confirmation: 199 paired seeds/398 terminal games, seed 20269518 retired after one incomplete game. Conditional held-rack start-minus-second +21.21 (t95 df198 [+3.05,+39.36]); descriptive rack-assignment component +5.45 (Welch CI includes zero); pair-average spread -11.32 (CI excludes zero against Mitsake). Do not promote or change defaults.

Next: source-audit the depth-2 response search for hidden-information leakage/strategy fusion, build a small deterministic information-set counterexample and exact reference, then preregister the smallest fresh-state mechanism test. Consider a separately preregistered opening-rack-quality ? move-order interaction if its descriptor is defined without observing outcomes. Keep the interrupted M506 seed retired and do not reuse any M506 seed.


### M507 next research action (2026-11-13)

Preregister a bounded multi-state diagnostic of `counter_search_expected`: compare its fixed eight-world expected-reply estimates with a larger fixed-world reference on public states, report response agreement, value error, runtime, and tail cost. Freeze state provenance and analysis before opening candidate outcomes. If native parity and the later approximation/runtime gate pass, then preregister a fresh-seed compute-matched exploratory Macondo screen. Keep the mode opt-in; no production default or champion change without authoritative promotion evidence.


### M508 current action (2026-11-13)

M507 native parity is now verified on the fixed CAT/CS/ART fixture. M508 preregistration and input freeze are complete. Run `mitsake/.venv/Scripts/python.exe mitsake/scripts/m508_eight_world_accuracy.py --output ai-vault-scrabble/AI_Vault/experiments/M-508_eight_world_accuracy_results.json` from the repository root after setting `PYTHONPATH` to `mitsake`; preserve the 300-second cap and all partial output. Use its registered regret/agreement/cost gates to select the next experiment.


### M509 execution

M508 is infeasible under its registered 300s cap: 9/16 states completed, and the next 512-world reference worker exceeded the remaining 203.390s. No full accuracy statistic was computed. M509 preregistration/freeze now isolate runtime scaling at that state across K=8..256 without recording move values. Verify freeze hashes and run under the 240s cap.


### M508 v3 run

M508 v2 stopped in the sampler at seed 5071004 ply18: seven-tile hypothetical rack leaves one tile, so 512 distinct permutations cannot exist. M509 was retired before evaluation for the same flaw. V3 uses with-replacement Monte Carlo world orders; the one-tile support check passes. Verify `M-508_implementation_freeze_v3.json`, then run to `M-508_v3_eight_world_accuracy_results.json` under the original 300s cap.


### Current research correction

M507's opponent-first refill order was wrong. The corrected native helper samples the root's post-play refill first and shares each rack realization across response candidates; fixed-world Python parity and source-order checks pass. M508 v3 is invalid because it evaluated the full acting rack and therefore no refill. Preserve all prior artifacts as superseded; prepare M508 v4 with a public root play, post-play rack, fresh local seeds, and the corrected native transition.


### M508 v4 execution

M508 v3's 0 error and 100% agreement are invalid because it evaluated the full acting rack and sampled no root refill. V4 applies the registered Greedy root play and uses its post-play rack/board, corrected root-first refill semantics, and fresh seeds 5071200-5071207. Freeze v4 inputs, then run under the unchanged 300s cap to a new output artifact.


### M507/M508 follow-up and M511 screen

M507's corrected root-first hidden refill and fixed-world native/Python parity are verified; M508 v4 passed its preregistered estimator accuracy/cost gate (16/16 states, 87.5% agreement, mean 0.038 regret points, median 35ms for eight worlds). M510 failed before a completed game because the helper inherited an incompatible ENABLE1 environment; its reserved seeds are retired. M511 repeats the preregistered paired five-game screen on fresh seeds 20269583-20269587 with explicit MACONDO_DEFAULT_LEXICON=NWL23. Run the frozen M511 supervisor, verify both arm artifacts and integrity, analyze treatment-minus-control paired spread without pooling, then archive results and select follow-up by its preregistered rule. All defaults/champion/EX-182 promotion criteria remain unchanged.


### M511 disposition and next mechanism experiment

M511 completed 5 paired games per arm against Macondo SIMMING_BOT on seeds 20269583-20269587. Treatment-minus-control mean was -55.8 (paired t95 df4 [-164.6,+53.0]), all five pairs negative; the preregistered gate blocks its 20-game confirm. At roughly equal 0.93s decision medians, expected-response search completed 1,433 full depth-2 trials versus 6,123 control. Preserve the opt-in implementation and analyze as a compute-cost failure mode, not a definitive algorithm rejection. Next preregister a fresh public-state accuracy/cost study of adaptive 2/4/8-world reply selection against a 512-world reference; keep any new adaptive mode experimental until it passes correctness, runtime, and later strength gates. No defaults/champion/EX-182 changes.


### M512: adaptive expected-response sampling diagnostic

Test a preregistered two-stage world allocator: evaluate 2 worlds, stop if the best reply has a 12-point mean-value lead; otherwise evaluate 4 and apply the same threshold; otherwise use 8. Compare fixed K=2/4/8 and adaptive selections against a fixed 512-world reference on 16 fresh public states (8 game clusters), preserving M507's root-first refill chronology. The runner and native dependencies are frozen. Execute mitsake/.venv/Scripts/python.exe mitsake/scripts/m512_adaptive_reply_world_accuracy.py under its 300s cap, preserve per-state artifacts, evaluate accuracy and projected cost under the registered gates, and only then consider implementing incremental native accumulation. This is not a strength panel.


### M512 v2 disposition

M512 v1 was invalid because regret was computed against the small-K pilot value; discard all v1 accuracy metrics. Corrected M512 v2 on fresh seeds 5071310-5071317 passed estimator accuracy (adaptive mean regret 0.163, 8-game cluster bootstrap 95% [0, 0.473], 87.5% agreement) but the 12-point adaptive gap selected K=8 for all 16 states and failed compute savings. Fixed K=4 secondary values were promising (0.180 mean regret, 87.5% agreement, 16.64ms vs K8's 38.18ms). Proceed with a separate fixed-four-world opt-in implementation, focused parity/legal/runtime checks, and preregistered fresh-seed compute-matched screen; don't implement the adaptive rule or alter defaults.


### M513: fixed-four-world competitive screen

M512 v2 shows the preregistered adaptive gap rule always selects eight worlds, but fixed K=4 has promising public-state accuracy/cost. Implemented opt-in counter_search_expected4; defaults stay unchanged. Release build and focused -k expected tests pass; the same test file has one unrelated existing failure in the legacy counter_search zero-cap case (trial telemetry reports 0 instead of 2), preserved and not weakened. Frozen M513 compares score control vs K4 treatment on seeds 20269588-20269592 against v0.13.9 SIMMING_BOT, equal 1.2s Mitsake / 3s Macondo contexts, 7,200s total cap. Execute mitsake/.venv/Scripts/python.exe mitsake/scripts/m513_four_world_response_screen.py, validate both arms and the preregistered paired result, then decide follow-up; no promotion/default change.


### M514/M515 fixed-four-world disposition

M514 completed its independent 20-pair exploration confirmation on seeds 20269593-20269612: paired K4-minus-score mean +42.5, t95 df19 [-18.7,+103.7], 12/20 positive. The positive direction remains uncertain; the preregistered lower-CI gate failed. Depth2 full trials were 8,733 treatment vs 26,945 control. M515 is a single preregistered independent replication on fresh seeds 20269613-20269632 with unchanged settings and no pooling. Analyze against its fixed positive-mean + CI-lower>0 rule; if it fails, stop repeating this candidate and investigate selective compute allocation. Defaults, champion, and official EX-182 court stay unchanged.


## Next research action after M515

- [ ] Preregister a fresh public-state diagnostic for selective information-set response computation. Keep inexpensive root exploration broad; allocate shared-world reply evaluation only to close or high-volatility decisions. Set regret/accuracy, throughput, deadline, seed provenance, and failure gates before collecting outcomes. Do not reuse M515 match states/seeds or repeat fixed K4 unchanged.
- [ ] Implement explicit deadline overrun audit/guard for the candidate and verify correctness/parity before any competitive panel.
- [ ] Keep `counter_search_expected4` opt-in; no default/champion/official EX-182 change.


M516 preregistration is complete: `ai-vault-scrabble/AI_Vault/experiments/M-516_paired-world-response-racing_preregistration.md`. Next implement the per-world diagnostic interface and paired racing procedure, validate candidate support/world parity, then freeze all files before evaluating seeds 5071320-5071327.


M516 public-state discovery gates passed. Integrated opt-in `counter_search_racing` into full search and verified focused parity/legal-selection tests plus release rebuild. Next preregister/freeze the fresh five-pair Macondo screen; zero decision overruns are an integrity requirement. Do not pool or change defaults.


M517 closed: invalid for paired inference after one 1,200ms treatment deadline overrun; nominal screen direction negative. Do not rerun unchanged. Next inspect existing root-level paired/racing research, preregister a fresh public-state diagnostic for selective response-aware compute across close root actions, then implement only after the mechanism and falsification gates are frozen.


## Open-ended research continuation (2026-11-13)

M519 is closed as a valid nonpositive exploratory screen; M520 is closed as an insensitive reduced fixture with no pre-run implementation freeze. No strength inference, pooling, promotion, or default change. Preserve all artifacts. Next experiment must be freshly preregistered and use a diverse position cohort or materially different algorithm family. M520 output: `ai-vault-scrabble/AI_Vault/experiments/M-520_root_action_oracle.json`; checkpoint: `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md`.


M521 outcome: correctness passed (41,760 native/Python value checks; 12/12 frozen source hashes matched), but only 6/12 fixtures had >=2 root moves, so sensitivity/eligibility failed. Zero reversals observed is not a registered null result. M522 may continue with a fresh PRNG stream and eligibility based only on legal root-move count; record all attempted fixtures.


M522 outcome: all 146,880 native/Python value checks and 12/12 frozen hashes passed; 30 fixtures accepted in 42 attempts. Sensitivity was 18/30 (<20 preregistered threshold), so no root-choice null inference despite zero reversals. Close this toy generator line unchanged. Next candidate M523: audit/validate Macondo helper per-decision clock enforcement before designing a fair matched-clock game screen.


M524 is closed invalid for paired inference. Retire seeds 20269648-20269667 without replacement: control had one Mitsake overrun; 1.2s Macondo treatment panicked at seed 20269655 during endgame after seven complete games. All frozen hashes matched. Next candidate M525: preregister a warmed equal-3s-clock Mitsake feasibility diagnostic before any Macondo strength panel.


## M530 disposition and M531 continuation (2026-11-13)

M530 prospective tau=6 rack calibration failed against uniform on fresh seeds 20269678-20269697. Integrity passed: 20/20 complete games, exact replay, 230 eligible states, zero Mitsake overruns/truncations, Macondo median 3,096.5ms. Game-equal Brier was 0.003325 for tau6 vs 0.003313 uniform; 5/20 game clusters favored tau6 and 95% cluster CI crossed zero. Close temperature-only recalibration; do not reuse seeds or claim strength. Initial analyzer terminal-field bug and source-only retry1 are retained and documented. Champion/default/EX-182 unchanged.

Next M531: audit pinned Macondo v0.13.9 source and local opponent inventory for `SIMMING_INFER_BOT` and `SIMMING_WITH_ML_EVAL_BOT`; inspect exact inference/simulation settings and run bounded fixed-position helper feasibility checks before reserving seeds. Then preregister a fresh matched-budget comparison against the strongest reproducibly runnable configuration. Fresh unreserved benchmark seed is 20269698. Separately retain policy-conditioned shallow-simulation likelihood as a high-upside hypothesis; require fresh confirmation and decision-value evidence, not another temperature sweep.


### Current loop checkpoint (2026-11-13, M532-M533)

- [x] M531 Macondo v0.13.9 bot/source audit: strongest opponent unresolved; inference default is not move-context bounded.
- [x] M532 deterministic inference-budget helper: parser/build checks passed; frozen 3s gate failed on all nine budgeted calls using CGO-disabled build.
- [x] Installed MSYS2 UCRT64 GCC and built isolated helper with CGO enabled; M533 repeated same fixture and failed all nine timing calls again. Frozen hashes pass; stale CGO reporter fields are documented.
- [ ] M534: preregister helper-internal BestPlay duration/context diagnostics, then implement and run on a fixed public state. Explain startup vs decision-time cost before any fresh strength panel.
- No competitive seeds consumed; next fresh seed remains 20269698. No strength claim/promotion.


### Current loop checkpoint (2026-11-13, M534-M535)

- [x] M534 internal timing: BestPlay median ~2.99-3.06s, context expired 9/9, inferred rack count 0/9; startup overhead only ~0.07s.
- [x] M535 later-state feasibility: 5 prior search plays, prior non-bingo five-tile choice; inferred rack count remained zero in 9/9; preregistered gate failed.
- [ ] M536: instrument pinned v0.13.9 PrepareFinder/Infer path for errors, InferElapsed, SimCount, posterior length; then decide whether a meaningful inference budget experiment exists.
- No strength result or seed use. Next fresh benchmark seed is 20269698.


- **M552 (2026-11-13):** Exact-rack one-reply proxy on nine opened states failed: inference treatment better in 2/9 (required 6/9), mean delta -17.67; parity 9/9. Diagnostic only. See `M-552_true_rack_reply_value_results.md`. Next: fresh-state decomposition of own-score sacrifice vs reply exposure.


- **M553 (2026-11-13):** Fresh ten-game cohort completed and replayed exactly (237 turns); nine states. Inference treatment failed one-reply proxy gate in 2/9 (required >=70%), mean -25.78; own-score -19.44, reply-score +6.33. No strength inference. Next: audit Mitsake belief-to-action integration and propose a distinct mechanism.


- **M554 (2026-11-13):** Reproduced the published NWL2023 pre-endgame signaling counterexample: 27/27 transcript scores, legal root/reply moves, equilibrium mix 2/3 and value -1/3 under a win/tie objective that ignores spread. Narrow source reproduction only. Next: audit bag-empty exact boundary and investigate a specialized low-bag information-set solver under Mitsake spread utility; generic EX-241 MCCFR remains rejected.


### M555 checkpoint (2026-11-13)

M555 passed the exact matrix-game solver gate: five analytic fixtures and 100 seeded rectangular games, maximum primal/dual gap 4.44e-15; independent support enumeration matched 46 small nondegenerate/equal-support cases. This validates only a normal-form LP primitive. EX-241 generic MCCFR, EX-242 ISMCTS, and EX-246 one-bag continuation remain rejected unchanged. Next M556: compile a tiny actual Scrabble signaling tree with legal moves, chance weights, perfect-recall information sets, and terminal score-spread payoffs; compare against independent legal-policy enumeration. Stop this solver line if source answer values must be imported or oracle parity fails. No competitive seeds consumed; champion/default/EX-182 unchanged.


### M558 checkpoint (2026-11-13)

M556 passed the legal chance/information-set prefix gate on 12 rack worlds: 27/27 transcript scores, 24/24 DITZ placements, 48 draws, 96 legal JELL transitions, 11/11 frozen hashes. M557 exact tail failed 0/8 at both 2s and 6s. M558 exhaustively compiled 96 branches and found 24 exact immediate go-out leaves: 12 final spreads 0 and 12 +54, in the critical rack-type/action pattern. The remaining 72 nonterminal values are unknown. No source payoff table, strength panel, seeds, or production changes. Next M559: test robust policy conclusions under conservative intervals for the unknown leaves; do not call them losses.

### M559 disposition / M560 route (2026-11-13)

- [x] M559 bounded common-completion run: all 96 branches mapped; 12 remaining rack tiles verified; 24 exact go-out spreads retained; 72 unresolved leaves assigned only registered hypothetical common completions within a conservative score envelope.
- [x] 4096x4 LPs passed feasibility and <=1e-7 duality gap; max gap 1.46e-11. All 12 rack worlds have [0,1] H11 equilibrium marginal intervals in all scenarios. Registered >=0.05 separation gate failed; policy remains unidentified. Frozen files 5/5 match.
- [x] Close this constructed-position line. No seeds, production/default/champion change, or EX-182 promotion evidence.
- [ ] **M560 current baseline gap audit:** reconcile active constraints, rung-13 promotion reference, current runtime defaults, champion record age, and most recent valid Macondo comparisons. Identify one broad, evidence-backed limitation and the smallest fresh diagnostic that could falsify it. Keep the new direction unimplemented until preregistration and frozen inputs are ready. No seed consumption for this read-only audit.

### M560 disposition / M561 route (2026-11-13)

- [x] Reconcile active constraints/spec, EX-182 court, runtime defaults, Macondo comparison evidence, and age/scope of champion registry.
- [x] Conclusion: rung 13 remains blocked; EX-182 is the formal promotion court. Do not claim a newly verified champion from the dated ENABLE registry.
- [x] Latest direct evidence remains inconclusive: EX-182 10-game confirm +15.3 [?58.7,+89.3]; M500 vs v0.13.9 transformer ?7.73 [?20.71,+5.25]; EX-277 vs simming failed compute match (?27.28% treatment compute).
- [x] **M561 reply score-regret diagnostic:** completed; see M561 disposition below. The fresh cohort supported material immediate-score mismatch; no strength claim.


- [x] M561 fresh Macondo reply score-regret diagnostic: minimum cohort met; transition replay validated; material mismatch rule supported; no strength claim.
- [ ] M562 independent fresh-cohort comparison of actual Macondo play percentile under static equity versus immediate score. Seeds 20269758-20269777 reserved; preserve EX-182 and no production/promotion change.


- [x] M562 6s rank cohort: Macondo timeout after six games; minimum unmet; no metrics.
- [x] M563 12s rank cohort: completed 20 games; static-equity rank gate inconclusive at the preregistered practical margin.
- [x] M564 exploratory grouped CV: leave-aware softmax likelihood signal; no independent confirmation.
- [ ] M565 prospective fixed softmax comparison on seeds 20269798-20269817, Macondo 12s; no refitting; action-likelihood diagnostic only.


- [x] M565 independent fixed softmax action-likelihood confirmation passed its registered threshold; action prediction only.
- [ ] M566 held-out hidden-rack composition test: current softmax posterior T3 vs calibrated T4 and uniform on seeds 20269818-20269837; reconstruct full games, select first eligible state/game, compare paired Brier under equal particle and time budgets.

### M566 disposition / M567 route (2026-11-13)

- [x] M566 completed 20/20 games and exact 517-row replay; 19 eligible states met minimum.
- [x] T4-T3 Brier -0.00009654; game bootstrap 95% CI [-0.00020887,-0.00001381], registered support gate passed. Uniform still better than T4 by 0.00004481.
- [x] No strength/default/champion/promotion inference.
- [ ] M567: preregister a fresh 20-game comparison of raw T4 posterior versus fixed 50:50 composition shrinkage toward uniform. Reserve seeds 20269838 onward; keep inference budget, state selector, and model frozen.


## M584 disposition / M585 route - 2026-11-13
- [x] M584: 10/10 fresh games, 0/122 1200ms overruns, max 959.686ms, 35/35 hashes; timing/integrity only.
- [x] M585: 40 games completed, but 1/483 decisions exceeded 1200ms; support analyzer correctly not run; seeds spent.
- [ ] Keep EX-182 champion, production defaults, and promotion gates unchanged.

- [x] M586: 10/10 games, 0/126 overruns (max 832.532ms), 88 movegen interruptions, 41/41 hashes; timing only.
- [ ] After M586, choose a fresh action-support replication only if the clock configuration passes; do not use M585 support metrics (none were produced).

- [x] M587: 40/40 clean; exact replay passed. E4+S4 coverage +0.04979, CI [+0.02896,+0.07276]; below registered +0.05 lower-bound gate; no strength claim.

- [x] M588: 467 exact-replayed plays; E4+S8 coverage gain +0.04052, 95% CI [+0.02618,+0.05484], passing registered +0.02 gate; no strength inference.

- [x] M589 corrected: native Rust branch added after M590 exposed missing support; 2 explicit native/Python focused tests pass. Initial M589 native claim was a false positive (test fixture used Python).

- [x] M590 invalid: treatment failed before a game on native pool dispatch; seeds 20270178-20270182 retired; control outcomes not analyzed.
- [x] M591: integrity-passed 5-pair screen; +38.4 paired mean, only 3/5 positive and same W/D/L; exploratory only.
- [x] M592: 20-pair confirm did not meet paired CI gate (+20.15; CI [-25.4,+63.0]); both arms 11-9; treatment had less work.
- [x] M593: candidate-aware 96-call E4+S8 mechanism passed (+21.16% completed trials vs fixed-8), no strength claim.
- [x] M594: passed integrity; primary adaptive-control CI crossed zero (+16.45 [-17.75,+49.50]); secondary adaptive-fixed also inconclusive. Adaptive absolute +50.90 [4.29,97.51] on nonofficial clock. No rung clear.
- [x] M595: exact EX-182 integrity pass; adaptive E4+S8 +58.4 (95% CI [+11.33,+105.47], 12?8) meets absolute rung gate. Union control also passes at +85.25 [+24.36,+146.14]. Paired mean -26.85 descriptive only; no comparative interval was preregistered. Rung 13 cleared for tested package; champion/default unchanged.
- [x] M596: 20-pair EX-182 integrity pass; paired adaptive-minus-union -40.30, t95 [-92.39,+11.79], inconclusive. No superiority evidence, no supported-loss claim, no champion/default change. M595 rung clear remains separate. Do not repeat unchanged.
- [x] M597: implementation, focused parity/accounting checks, release rebuild, full pytest (662 passed, 1 skipped), 31-file freeze, and three-arm panel complete. Integrity passed after documented analyzer correction; mechanism passed; no strength claim/default change.

### Task M-597: Balanced cap-fill E4+S8 mechanism screen

**Description:** Test whether balanced rounds over the unchanged E4+S8 roots can spend the existing rollout cap more effectively than the fixed 96-call budget. Five paired screen seeds 20270273?20270277 are reserved; no strength claim or default change follows.

**Acceptance criteria:**
- [x] Focused Python/Rust parity and actual-visit accounting pass; release extension rebuilt; full pytest: 662 passed, 1 skipped in 453.12s.
- [x] Freeze sources/configuration (31 files; verified) and run three arms under the preregistered 2-hour cap.
- [x] Apply frozen work-use/harmfulness gates and archive all raw outputs.


### Task M-598: Cap-fill E4+S8 relative confirmation

**Description:** Confirm cap-fill against current union on 20 fresh paired EX-182 seeds, with both relative adoption evidence and candidate absolute rung criteria frozen before launch.

**Acceptance criteria:**
- [x] Reserve seeds 20270278-20270297, preregister the paired t gate and absolute significant-win condition, and verify 39-file source/runtime/input freeze.
- [x] Run both 20-game arms sequentially within four hours; preserve exact raw outputs.
- [x] Integrity-audit, analyze only after all gates pass, and archive the decision without changing defaults.


### Task M-599: Cap-fill cross-opponent screen

**Description:** Screen whether the cap-fill package avoids an obvious loss against the distinct rung-12 `macondo-level5-prob` policy. Five paired games are descriptive only.

**Acceptance criteria:**
- [x] Reserve seeds 20270298-20270302, preregister harmfulness rule, and verify 46-file freeze.
- [x] Run both five-game arms within two hours; preserve raw panels.
- [x] Integrity-audit and report descriptive outcomes; do not claim strength or change defaults.


### Task M-600: Union-root balanced cap-fill mechanism screen

**Description:** Keep `equity_score_union` root coverage and order, and test balanced deadline-fill allocation under the same EX-182 cap. Mechanism/harmfulness screen only.

**Acceptance criteria:**
- [x] Reserve 20270303-20270307; preregister; verify focused Python/Rust parity and balanced actual-visit accounting.
- [x] Rebuild native extension; full pytest passed (665 passed, 1 skipped); freeze 53 files.
- [x] Run both arms; integrity passed; full trials/decision +244.5%, rollout time +24.6%, median root-visit range 1.
- [x] Archive descriptive outcomes (-18.4 paired mean, 3 positive/2 negative); no strength/default claim.


### Task M-601: Union-root cap-fill relative confirmation

**Description:** Independently test comparative spread on 20 fresh paired EX-182 seeds against Macondo SIMMING_BOT. Keep the feature opt-in; this is not automatic promotion.

**Acceptance criteria:**
- [x] Reserve 20270308-20270327; preregister the paired t95 df19 criterion; snapshot seed ledger; verify 67-file freeze and all hashes.
- [x] Run both 20-game arms sequentially within four hours; preserve raw panels.
- [x] Integrity-audit, analyze paired results, and archive the decision without changing defaults/champion.


### Task M-602: Full-support softmax reply-policy screen

**Description:** Test a full legal-play static-equity T4 softmax reply model against current max-score replies, motivated by independent Macondo action-likelihood evidence and documented top-K tail loss. Five-pair mechanism/harmfulness screen only.

**Acceptance criteria:**
- [x] Preregister on fresh seeds 20270328-20270332 before implementation/panel; preserve all legal-play support and explicit no-play behavior.
- [x] Implement opt-in Python/Rust reply sampler; verify distribution/parity, legal reply transitions, deterministic seeded behavior, and runtime.
- [x] Rebuild extension and run focused and full correctness suites (668 passed, 1 skipped); freeze implementation/helper/data hashes.
- [x] Run five pairs under exact EX-182 cap; integrity passed before outcomes. Harm stop triggered (5/5 losses, mean -46.4); retire exact policy, no strength/default claim.


### Task M-603: Diagnose reply-model harm and computation cost

**Description:** Use controlled legal reply sets and matched hypothetical racks to determine whether M602's harm came from static-equity T4 calibration, full-support choice, or the computation/endgame interaction. Do not launch a strength panel until a mechanism-level result supports a materially different candidate.

**Acceptance criteria:**
- [x] Preregister finite controlled fixtures, reply policies, measured costs, and falsification criteria; preserve M602 as negative evidence.
- [x] Measure full reply generation/evaluation cost and root-action ranking under max-score, full-support T4, and a lower-cost/calibrated alternative on the same hypothetical states; microbenchmark full collector vs streaming on 12 frozen states.
- [x] Record outcome, uncertainty/coverage, and next experiment in the AI Vault before any new paired strength panel; runtime gate missed, so no panel.

### Task M-604: Test hidden-rack-conditioned reply prediction

**Description:** Reassess whether the M565 observed-rack action-likelihood signal transfers to reply predictions when rack identity is hidden and integrated over the public-history posterior. Compare the fixed uniform-rack prior and a frozen history-conditioned posterior on held-out Macondo action records. This is an offline predictive mechanism test, not a strength panel.

**Acceptance criteria:**
- [x] Inspect M565/M566/M568/M569 data schemas and posterior code; preregister a game-level predictive log-likelihood comparison and leakage/integrity checks (M569 reuse is explicitly development-only).
- [x] Compute full-support predictive action likelihood by integrating over rack hypotheses, with fixed response temperature and explicit exchange/no-play handling; target action support was 42.1% in both mixtures.
- [x] Report paired game-cluster uncertainty and disposition before proposing a competitive panel; no default/champion change. Result inconclusive; no panel.

### Task M-605: Improve hidden-rack action support

**Description:** Diagnose why the 64-particle posterior and uniform mixtures each covered only 42.1% of target actions in M604. M605 compared normalized T4 particles with one-proposal resample-move T4 under the same 500 ms cap on a fresh cohort.

**Acceptance criteria:**
- [x] Preregister support, calibration, inference-cost, and held-out-data criteria; do not tune on M604 target labels.
- [x] Implement two-phase prediction/scoring with replay verification, particle diagnostics, and frozen predictions before target action scoring.
- [x] Complete the 40-game fresh cohort and run the registered support/runtime gates. Treatment support/runtime failed; likelihood remained unopened and no strength/default inference was made.

### Task M-606: Bound Macondo inference compute for fair opponent testing

**Status:** [x] Closed infeasible. The isolated v0.13.9 helper exposes budget, mini-sim, enumeration, tau, and timing controls. History-aware parity and nonempty inference passed, but tested settings did not fit the 3s decision context; unset-control move parity missed its strict gate. No compute-matched setting was selected and no strength panel ran. See M606 artifacts.

**Acceptance:** helper controls and bounded inference diagnostics verified; no default/champion change.

### Task M-607: Confirm a context-bound inference budget

**Status:** [x] Complete. Budget 3 failed its frozen gates (LiftBits positive 1/5; compute 3/5). Budget 2 was a development signal only (4/5 positive) and required fresh validation. See M607 preregistration/results.

### Task M-608: Fresh budget-2 rack-prediction confirmation

**Status:** [x] Closed invalid. Collection and label-blind prediction freezes passed, but exact Phase A/B replay failed (move 14/19, details 8/19) and compute feasibility was 15/19 vs 16 required. Do not infer rack-prediction benefit/harm or rescore opened labels. See M608 integrity amendment.

### Task M-609: Diagnose helper repeatability (development only)

**Status:** [x] Complete. Inference diagnostics and true-leave scores matched 3/3 calls on two fixed development fixtures. Move/search details varied in some labelled calls. The original move comparison was invalid due a field-path bug; see corrected audit.

### Task M-610: Repeatability on move-disagreement fixtures

**Status:** [x] Complete. On two M608 Phase A/B move-disagreement fixtures, inference diagnostics and true-leave scores matched 3/3 calls; some deadline-limited moves/search details varied. Corrected raw-row audit supersedes the original move counts. No predictive/strength inference.

### Task M-611: Fresh budget-2 predictive confirmation with inference-specific scoring gates

**Status:** [x] Complete. Retry1 integrity passed on 20 fresh groups; compute passed 17/20. Mean group LiftBits +0.0191, game-cluster 95% CI [-0.1556,+0.2001]; predictive gate inconclusive. No strength/default/champion claim. See M611 report.

### Task M-612: Quality-diverse root candidate generation

**Status:** [x] Complete; mechanism falsified. Corrected complete cohort covered all 237 uniquely replayed Macondo actions. Fixed 12-slot descriptor cells achieved 32.49% coverage vs E4+S8 53.59%; delta -21.57pp, 95% game-cluster CI [-27.05,-16.39]. Equity/regret and runtime gates passed, but the preregistered support gate failed. The initial 235-position output is preserved as invalid; see M612 corrected results and report. Do not retune on M565 or claim strength impact.

**Primary family:** Root candidate generation and action support; family streak is now 1. The next routed experiment family is search structure/endgame.

### Task M-613: Stream alpha-beta cutoffs through legal-move generation

**Status:** [x] Disposed. Rust correctness suite 86/86; streamed generation matched full move identity/order and the small-fixture oracle root value. C generated 2,070,622 actions vs B 3,190,706 (-35.10%), passing the action-count mechanism threshold. A/B/C completed 0/16 M557 roots each at 6s; C expanded more nodes than B (839,675 vs 748,782). The completed-branch timing condition is unavailable. No strength or default inference. See preregistration, implementation freeze, raw output, and results report.

**Primary family:** Search structure and endgame solving; current consecutive-family streak is 1.

**Hypothesis:** Current exact search pays to materialize and order all legal moves before it can apply alpha-beta cutoffs. A streaming GADDAG path should safely stop generating siblings once `alpha >= beta`, preserving exact values while reducing work.

**Procedure:** Compare A current full-list/history order, B full-list/GADDAG emission order, and C streaming GADDAG emission with cutoff-triggered termination. Use M557 retry1's eight open development states, two repeats/arm at 6s, plus frozen small exact fixtures. Correctness parity is mandatory. Mechanism gate is >=30% fewer unique generated actions vs B or >=2 additional exact branch-repetitions within budget; median elapsed time may not be >10% slower. No seeds or strength claims; defaults remain unchanged.

### Task M-614: Test fresh-state exact-search move ordering

**Status:** Disposed; frozen development gate failed. Held-out searches were not run or inspected.

**Primary family:** Search structure and endgame solving; streak is now 2. M614 is the second consecutive substantive experiment in this family.

**Result:** Rust suite passed 86/86. A/B completed 2/16 calls each; median nodes among 14 paired incomplete calls were 35,233 vs 33,971.5 (B/A 0.9642), median elapsed ratio 1.000003, and B recorded 631 legal TT-action promotions. The frozen advancement threshold failed. Retire the development states; do not tune on them or open held-out results. No strength/default/champion change.

**Artifacts:** `M-614_tt_action_ordering_results.md`, raw development rows and analysis, position/treatment freezes, preregistration, and `M-614_post_disposition_research_slate.md`.

### Task M-615: Test online Bayesian reply-policy type prediction

**Status:** Disposed; development failed the preregistered advancement point. Confirmation was not collected.

**Primary family:** Data, opponent characterization, or empirical behavioral models. This differs from M614's Search family and resets the consecutive-family streak if completed substantively.

**Result:** The frozen 20-game development set produced 245 uniquely replayed legal plays, with zero rack leaks. Adaptive mixture minus fixed T4 was +0.00979 nats/play, 95% game-cluster CI [-0.05568,+0.09683], below the +0.02 advancement point. Do not collect confirmation seeds, alter the archetypes, or tune on these games. Action prediction only; no strength inference.

**Artifacts:** `M-615_bayesian_reply_type_results.md`, development freeze, 20-game panel/turn stream, and scoring result.

**Next action:** Implement M616's immutable paired runner and analyzer; verify the existing empirical W/D/L objective path, then freeze sources, binary/helper/runtime, and seeds before launching either panel. No replacements, pooling, default/champion change, or strength claim.

### Task M-616: Compare empirical win utility with spread utility

**Status:** Disposed; integrity passed, paired numerical gate inconclusive, and a blinding protocol deviation makes the comparison exploratory only.

**Primary family:** Evaluation, utility, learned value or policy models; family streak is 1.

**Result:** The frozen 20-game paired EX-182 block completed with zero truncations and all integrity checks passing. B-A spread was -23.45 points (paired t 95% CI [-73.71,+26.81]); B had 14 wins and A 13, a descriptive secondary count. The frozen collector streamed A's per-game/aggregate outcomes before B finished, violating the preregistered no-inspection rule. Preserve the arithmetic as exploratory, do not tune or confirm on these seeds, and do not change objectives/default/champion.

**Artifacts:** `M-616_empirical_win_objective_preregistration.md`, `M-616_implementation_freeze.json`, `M-616_collection_manifest.json`, `M-616_objective_analysis.json`, `M-616_protocol_deviation_amendment.md`, `M-616_empirical_win_objective_results.md`, and both raw panels/turn streams.

**Next action:** Use the research diversity policy to compare three substantively different families and preregister M617 on fresh data/fixtures. The M616 seed block is spent; next fresh seed is 20270553. No objective/default/champion changes.

### Task M-617: Test information-set strategy fusion in a finite hidden-rack fixture

**Status:** Disposed; abstract mechanism confirmed; Scrabble relevance remains untested.

**Primary family:** Search structure / imperfect information. This differs from M616's Evaluation/utility family.

**Hypothesis:** In a multi-ply hidden-rack setting, evaluating future choices independently in each sampled full state can overstate a root action when those future states are indistinguishable to the acting player. A policy constrained to one action per information set should match the exact legal information-set value and may choose differently.

**Result:** Exact enumeration matched hand calculation: clairvoyant X=1; information-set X=1/2; SAFE=3/4. The legal information-set policy chooses SAFE while per-determinization clairvoyance chooses X. This confirms only the known mechanism in an abstract toy game; it does not establish a Mitsake defect or strength gain.

**Artifacts:** `M-617_strategy_fusion_fixture_preregistration.md`, `mitsake/scripts/m617_strategy_fusion_fixture.py`, and `M-617_strategy_fusion_fixture_results.md`.

**Next action:** Follow `M-617_post_disposition_research_slate.md`: preregister M618's legal Scrabble mapping/horizon audit. Enumerate public-information-consistent hidden opponent racks, validate every transition and terminal value independently, and compare information-set and per-determinization choices. Stop before engine changes if no legal divergence is found. No seed use, default/champion change, or unverified code transfer.

### Task M-618: Audit hidden-information fusion in a legal Scrabble endgame and depth-2 path

**Status:** Disposed; no hidden-rack ambiguity in the exact-endgame path; fixed-root depth-2 source audit found no root strategy fusion.

**Primary family:** Search structure / imperfect information; this continues the family streak to 2, so the next substantive experiment after M618 must use a different family.

**Result:** NWL23 self-play seed 61810001 reached exact eligibility at turn 24. Bag=0; unseen count=1 exactly equaled the opponent rack; the one legal public reconstruction matched board, racks, scores, and turn. Production exact search and the separate unpruned oracle both chose LITU at score difference -146. Source audit confirmed exact search rejects a nonempty bag and standard depth-2 fixes each root candidate across sampled racks; the future own counter uses its own rack and the publicly observed reply board. The M617 mechanism is not evidenced in these current paths. This does not cover hypothetical deeper full-state search with a nonempty bag.

**Artifacts:** M618 preregistration and oracle amendment, legal-state result JSON, exact and independent-oracle scripts/output, and `M-618_public_endgame_information_fixture_results.md`.

**Next action:** Follow `M-618_post_disposition_research_slate.md`. M619 is routed to adversarial legal-position discovery in the **Other** family; perform external source review and preregister frozen position generation/oracle and held-out checks before search. Search-structure streak is 2; no third consecutive Search-family experiment. No benchmark threshold/default/champion changes.

### Task M-619: Discover adversarial legal positions with independent reference values

**Status:** Disposed; generation feasibility gate failed, zero states captured.

**Primary family:** Other â€” adversarial position discovery/counterexample generation; family streak 1.

**Result:** The frozen NWL23 collector completed 48 fresh greedy self-play seeds in 118.603 seconds. Zero states met the registered bag-empty, combined-rack 7â€“10, and legal-play-count 1â€“12 criteria. No baseline actions or oracle values were evaluated; held-out outcomes stayed sealed. This diagnoses a poor sampling distribution/stratum intersection, not move quality. The M619 seed block is spent; do not rerun unchanged.

**Artifacts:** M619 preregistration and pre-collection repair amendment, external audit, source/runtime and cohort freezes, cohort/results JSON, report, decision, runner, and post-disposition slate.

**Next action:** M620 is selected in Compute allocation / metareasoning. Inspect the current root uncertainty estimator and its past calibration fixtures, externally review dependence-aware best-arm methods, then preregister a bounded calibration diagnostic before outcome generation. No production/default/champion or official gate changes.

### Task M-620: Calibrate the move-stability stopping rule under the null

**Status:** Disposed; corrected simulation did not show material false superiority under the tested laws. Result is exploratory due a post-run tie-breaking repair.

**Primary family:** Compute allocation / metareasoning; family streak 1.

**Result:** Under 100,000 source-schedule replicates per bounded IID null law, corrected false-clear rates were 0.800% (Rademacher; Wilson 95% [0.747%,0.857%]) and 0.217% (bounded skew; [0.190%,0.248%]); both upper bounds were below the 5% gate. The first run used wrong tie-breaking and is invalidated/preserved. The corrected same-seed rerun is exploratory, not independent confirmation. Rust unit checks passed 2/2; no strength inference or policy change.

**Artifacts:** M620 preregistration/amendment, external audit, original invalid and corrected freezes/results, Python runner, result report, decision, and post-disposition slate.

**Next action:** M621 is selected in Other: policy-portfolio/QD adversarial state generation, using fresh diagnostic seeds and distinct reachable-state generators to address M619's zero-eligible-state result. No EX-182/default/champion changes.

### Task M-621: Discover reachable endgame positions with a policy portfolio

**Status:** Disposed; state coverage passed, independent exact-reference feasibility failed.

**Primary family:** Other ? adversarial position discovery / quality-diversity state generation; family streak 1.

**Result:** The frozen four-policy NWL23 run completed 64 fresh seeds in 111.961 seconds and retained 8 development plus 8 held-out states across 4/6 descriptor cells per split. The read-only tile/public-reconstruction/legal-count/identity audit passed on all 16. Four development states with <=32 legal root plays were evaluated; all reached the 30,000-call unpruned-oracle cap. No exact values or regrets were produced; held-out action/oracle outcomes remain sealed. This is oracle-compute infeasibility, not move-quality evidence. M621 seeds are spent.

**Artifacts:** M621 preregistration/external audit, implementation/cohort freezes, cohort, integrity audit, development and sealed held-out JSON, report, decision, policy-portfolio runner, audit runner, and post-disposition slate.

**Next action:** M622 is selected in Search structure/endgame solving. Test a materially different bounded exact-reference/search method on the already-open M621 development states only, after freezing independent exact fixtures and a new runtime/call cap. Do not inspect M621 held-out move or oracle outcomes. No production/default/champion/EX-182 changes.

### Task M-622: Improve exact reference feasibility on open development states

**Status:** Disposed; correctness passed, preregistered throughput gate failed.

**Primary family:** Search structure / endgame solving. This follows M621's Other family and does not violate the diversity guardrail.

**Hypothesis direction:** A structurally different bounded exact-search/reference method may finish bag-empty 7â€“10 tile states that exceeded M621's 30,000-call unpruned reference cap, while preserving exact values on independently checked small fixtures.

**Data boundary:** Use only M621's already-open development states for mechanism feasibility. Do not inspect held-out M621 action/oracle outcomes. Do not treat development completions as move-strength evidence.

**Next action:** Audit native exact-search internals, existing M465/M613/M614 failures, and primary source methods before choosing the mechanism. Then preregister algorithm, independent fixtures, source/runtime freeze, bounded compute schedule, parity gate, and failure classification before running. No default/champion or official benchmark changes.

### M-622 disposition update

M622 is disposed: small exact Rust fixtures passed, but MTD(f) completed 4/8 calls versus baseline 6/8. The development feasibility gate failed and M621 held-out outcomes remain sealed. See the M622 result report and decision.

### Task M-623: Clean replication of empirical W/D/L move objective

**Status:** Disposed; integrity passed, relative gate inconclusive. **Primary family:** Evaluation/utility; streak 1.

**Result:** Fresh EX-182 20-pair run on seeds 20270553-20270572 passed output-isolation, frozen hashes, court parity, exact seed coverage, and terminal-game checks. Treatment-minus-control spread was +37.45, paired t95 df19 [-12.61,+87.51], so the registered advancement gate did not pass. W/D/L was 12-1-7 vs 9-0-11, descriptive. M616 remains exploratory and was not pooled. No default/champion/official benchmark change.

**Artifacts:** M623 slate/preregistration, 21-file freeze, output-isolated collector, panels/turns/logs, collection manifest, analyzer output, report, and decision.

**Next:** M624, selected in Compute allocation / metareasoning. Audit rollout dependence and primary methods for bounded dependent-data confidence; preregister source-matched null laws before simulation. No M623 outcomes or seeds in the calibration input.

### Task M-624: Stress-test move-stability under dependent returns

**Status:** Disposed; source-audited scope changed before preregistration, usefulness gate failed.

**Primary family:** Compute allocation / metareasoning, differing from M623's Evaluation family. M620 found low false-clear rates under two bounded IID nulls, but its correction made that result exploratory. Test bounded temporal and cross-arm dependence under a source-matched schedule. This is a synthetic calibration diagnostic only; no production allocator or strength claim.

### M624 scope correction and disposition

Source review found no documented temporal or common-random-number dependence in the current `move_stability` sampling path. Before preregistration, the selected question was changed to power and compute savings under bounded IID alternatives. The preregistered gate failed: only the largest gap passed; small-gap conditional wrong-stop exceeded 5%, while medium-gap savings missed the 48-sample target. See M624 source audit and results.

### Task M-625: Test look-adjusted bounded leader certification

**Status:** Disposed; analytic safety preflight passed, usefulness gate failed. **Primary family:** Compute allocation / metareasoning; streak 2.

**Result:** The simultaneous alpha=.025 Hoeffding treatment over 12 arms and 13 looks stopped zero times across 100,000 replicates at each of three fresh gaps. The current rule reproduced its mixed behavior. No integration or strength inference.

**Artifacts:** M625 source audit/preregistration, simulator/freeze, full method-by-gap JSON, result report, decision, and slate.

### Task M-626: Independent larger replication of empirical W/D/L objective

**Status:** Disposed; integrity passed; preregistered relative gate inconclusive. **Primary family:** Evaluation / utility; streak 1.

**Result:** On 100 fresh paired seeds, B-A spread was -8.46 with paired t99% df99 CI [-38.46,+21.54]. The +8/positive-lower-bound gate failed; the result does not exclude a positive effect. W/D/L was 73-0-27 vs 79-0-21, descriptive. No pooling with M616/M623 and no default/champion change. M626 followed the registered 12-second helper timeout; earlier runner copies used 24 seconds despite their preregistration saying 12.

**Artifacts:** M626 preregistration, source audit, freeze, collection manifest, panel/turn/log artifacts, analysis JSON/report, decision, and post-disposition slate.

### Task M-627: NWL23 cross-engine strength characterization against Quackle

**Status:** Disposed at feasibility; the strength panel was not started.

**Primary family as preregistered:** Data, opponent characterization, or empirical behavioral models. This run ended on protocol feasibility without testing a playing mechanism, so it does not advance the substantive-family streak; the streak remains Evaluation/utility = 1.

**Hypothesis:** The frozen M595 tested package settings, with their 1,200 ms rollout cap and a matched 2,000 ms total-decision deadline, have positive mean paired endgame-adjusted spread against Quackle's Toronto strategy at a 2-second cap, under NWL23 and seat-balanced games. This is an external-opponent transfer diagnostic, not a Macondo ladder result, champion claim, or unchanged M595 court run. The original 1-second wording was amended before adapter implementation or match data; see `M-627_clock_budget_amendment.md`.

**Design:** 20 fresh NWL23 seed pairs, 20270673-20270692, each played twice with seats swapped (40 complete games), one thread per engine, 14,400-second combined cap, no seed replacements. Quackle commit `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`. Quackle dictionary is generated temporarily from `mitsake/lexicons/nwl23.txt`; no bundled Quackle wordlist, code, or strategy data enters Mitsake. See M627 preregistration, clock amendment, and source audit.

**Feasibility evidence:** WSL build succeeded for Quackle's dictionary tools and test harness, with a temporary Qt5.12 compatibility edit to an external test source file. DAWG/GADDAG generation each reported all 212,868 words encodable and identical Quackle word-set hash; direct Quackle `Generator::isAcceptableWord` membership validation passed for every source word and rejected all three invalid controls. Scored complete smoke games passed independent Mitsake-move legality. After external endgame and pre-endgame dispatch propagation patches, all four fresh smoke games still exceeded the 2,100 ms tolerance at least once; maximum Quackle turn was 3,716.5 ms. The source audit identifies non-preemptible move generation and simulation chunks. See `M-627_clock_feasibility_results.md` and `M-627_quackle_source_audit.md`.

**Disposition:** The registered clock gate failed; stop before strength collection. Seeds 20270673-20270692 remain unused and are retired for this panel. All smoke seeds were outside the reserved block. Keep M621 held-out outcomes sealed. No default, champion, court, or threshold changes.

**Next action:** Preregister M629, the action-conditioned one-tile-leave posterior diagnostic selected from the fresh slate. Do not reuse M615 seeds or M628 held-out outcomes; no production or champion changes are authorized by these diagnostics.

### Task M-628: bounded shared-history search mechanism discovery

**Status:** Disposed at cohort sensitivity; implementation, development, and held-out collection completed.

**Primary family:** Search structure and endgame solving. The substantive-family streak was Evaluation/utility = 1; M628 changes family.

**Question:** In a legal NWL23 state with multiple possible opponent racks, can a multi-ply search reach two hidden states with the same complete observations for Mitsake but different worldwise best future actions, and does enforcing one action for that information set change exact bounded-tree value? The current depth-2 fixed-root path is not claimed to have this flaw; M618's audit remains authoritative for that path.

**Prior-work guard:** Do not reuse M520-M522 fixtures, the M507 synthetic payoff table, M621 held-out states, or the withdrawn M627 current-path strategy-fusion proposal. The new mechanism is a deeper shared-history action constraint on fresh reachable Scrabble states. M621 held-out values remain sealed.

**External mechanism references:** Cowling, Powley, and Whitehouse (2012) ISMCTS pools action statistics by information-set nodes; original results are from other games. OpenSpiel marks its IS-MCTS implementation lightly tested. Sheppard (IJCAI 2007) combines a rack prior with likelihood of the observed Scrabble move. See `M-627_post_disposition_research_slate.md` for the transfer and limits.

**Preregistration:** `ai-vault-scrabble/AI_Vault/experiments/M-628_shared_history_search_preregistration.md`. The development/held-out seeds are reserved in `docs/plan/benchmark-seeds.md`; no implementation or results exist yet.

**Disposition:** Held-out sensitivity was 3/20 eligible groups against the 10/20 minimum; three seeds timed out. Two eligible groups had divergent best actions with gaps 1.5 and 4.375; the third gap was zero. Integrity and independent matrix recomputation passed. Sensitivity failure makes the mechanism inconclusive; no strength inference. See `M-628_shared_history_search_results.md` and frozen JSON artifacts. Search family streak is 1. No M621 held-out access or product changes.

### Task M-629: action-conditioned hidden-rack posterior diagnostic

**Status:** Disposed at development feasibility; no confirmation collection.

**Primary family:** Belief state, rack inference, and hidden-information modeling. M628's Search-family streak was 1; M629 changes family.

**Hypothesis:** For fresh Macondo NWL23 plays using six of seven rack tiles, weighting each possible one-tile leave by the probability that the observed play would be selected under a frozen static-equity choice model improves held-out predictive log score for the true leave over the hypergeometric unseen-tile prior.

**Mechanism and limits:** Enumerate every possible leave tile from the exact unseen multiset after subtracting the observed play. For each candidate leave, reconstruct the candidate rack and compute the observed-play likelihood under a frozen `softmax(static_equity / 4)` over all legal plays. Normalize prior times likelihood. The only label is the actual one-tile leave captured after Macondo chooses; use it for offline scoring only. This extends M615's fixed T4 play likelihood to hidden-rack inference, but does not reuse M615 games, labels, or outcomes. Richards and Amir's 2007 Scrabble paper motivates this transfer; its TWL06/Quackle 0.91 result is not evidence for current NWL23/Macondo. See `experiments/M-628_post_disposition_research_slate.md`.

**Design routing:** Reserve fresh NWL23 seeds 20270733-20270752 for development and 20270753-20270772 conditionally for independent confirmation. Freeze the one-tile-leave eligibility rule, posterior and baseline, scorer, runtime, and split before collection. Development requires >=15 complete game groups and >=50 eligible six-tile plays; if unmet, do not open confirmation. Use game-cluster mean log-score gain, fixed 20,000-resample bootstrap, and a prespecified advancement threshold in the M629 preregistration. This is a belief-prediction diagnostic, not strength evidence.

**Preregistration:** `ai-vault-scrabble/AI_Vault/experiments/M-629_action_conditioned_rack_posterior_preregistration.md`. Seeds are reserved in `docs/plan/benchmark-seeds.md`. Development requires >=15 complete game groups and >=50 eligible six-tile plays; advancement requires >=+0.02 nats per play. Independent confirmation requires the game-cluster 95% lower endpoint >+0.02. This is a belief-prediction diagnostic, not strength evidence.

**Disposition:** Development collection completed with 20 games/513 turns and replay, rack-label, legality, and tile-integrity checks passed. Only 6 eligible six-tile plays occurred across 4 games, below the 50-play/15-game minimum. The six-play negative statistic is descriptive; no inference on the model. Do not collect confirmation seeds 20270753-20270772; retire them unused. Belief-state family streak is 1. No strength or production change. See `M-629_action_conditioned_rack_posterior_results.md`.

### Task M-630: score-margin-conditioned tail utility

**Status:** Implementation correctness passed; screen disposed as infeasible after the two-hour combined timeout. Arm A completed, Arm B remained partial; no outcomes opened and no strength inference. See `M-630_screen_feasibility_disposition.md`.

**Primary family:** Evaluation, utility, and learned value/policy models. M629's Belief-state family streak was 1; M630 changes family.

**Hypothesis:** Use empirical lower-quartile CVaR when public normalized score margin is at least +1, upper-quartile CVaR at most -1, and mean spread between those bands. The frozen public score-state normalization reuses EX-223's `sigma=max(12,18+8*sqrt(unseen))` and 8-point tempo adjustment; tail alpha=.25 and 16-sample eligibility reuse EX-253's definitions without retuning.

**Selection correction:** The initial M630 quality-diverse candidate choice was withdrawn before preregistration. M-278/EX-262 already implemented and tested feature-diverse root representatives; its confirm was inconclusive/no adoption (-42.60 treatment-control spread, approximate 95% CI [-109.6,+24.4]) and compute matching failed. Do not retune or relabel that mechanism. The fresh three-family reselection slate selects tail utility. See `M-630_reselection_after_EX262_audit.md` and the immutable `M-629_post_disposition_research_slate.md`.

**Prior-work audit:** EX-253's unconditional lower-tail CVaR confirm was ambiguous; EX-223's W/D/L objective confirm was ambiguous; EX-198's linear margin bias was falsified; M626 was inconclusive. M630's only claimed distinction is its frozen state-conditioned direction switch. See `M-630_tail_utility_prior_work_audit.md`; if implementation requires tuning from those outcomes, withdraw before collection.

**Preregistration:** `ai-vault-scrabble/AI_Vault/experiments/M-630_score_margin_tail_utility_preregistration.md`. Five paired screen seeds 20270773-20270777; 10 paired confirmation seeds 20270778-20270787 only if frozen screen gates pass. Same-seed pairing is a blocking device, not CRN. Exploration uses the 6,000ms court and cannot clear the official EX-182 rung. Do not use M626, M628, M629, EX-223, or EX-253 outcomes for tuning or pooling. Keep M621 held-out sealed.

**Seed reservation:** The ledger reserves screen seeds 20270773-20270777 and conditional confirmation seeds 20270778-20270787. No other use, replacement, or pooling.

**Correctness evidence:** Rust release tests 89/89; targeted M630 objective/state-band tests 13/13; dashboard, M630, and depth-2 compatibility tests pass. The full Python suite completed at 100% with one skip and no failures after rebuilding the release extension. The frozen 31-input screen started, but `MACONDO_CGP_BOT_TIMEOUT_SIM=1200` allowed the five-game control arm alone to consume most of the two-hour paired cap. The collector stopped during treatment, preserved artifacts, and did not run analysis. This is feasibility evidence only; scores and game outcomes remain unopened.

**Disposition:** Screen timed out; retire seeds 20270773-20270787 (20270773-20270777 launched, 20270778-20270787 unused). Do not inspect, retry, replace, or pool these outcomes. No strength, default, champion, or EX-182 inference. The helper timeout function uses seconds; M630's 1200-second setting differs from the recent 12-second court. See the feasibility disposition and M631 slate.

### Task M-631: corrected-runtime repeat of the score-margin tail-utility screen

**Status:** Screen gates passed; conditional confirmation failed before the first game due to an incompatible global Python/native-extension import. No strength inference. See `M-631_confirmation_runtime_failure.md`.

**Primary family:** Evaluation, utility, and learned value/policy. M630/M631 make the consecutive substantive family streak 2; after M631 disposition, the next hypothesis must use a different primary family. The same-family exception is documented in `M-631_reselection_after_M630_feasibility.md` and is based on the verified timeout-unit feasibility failure, not outcome data.

**Hypothesis/mechanism:** Repeat the unchanged M630 margin-conditioned lower/upper empirical CVaR objective against spread selection. Change only the helper timeout context to the recent 12 seconds and use fresh seed blocks. The M630 paired strength hypothesis remains unadjudicated.

**Design:** Five paired seeds 20270788-20270792, five games per arm, two-hour cap. Conditional confirmation seeds 20270793-20270802 are used only if the frozen screen gates pass. Every M630 seed is retired; no replacements, pooling, threshold changes, or outcome inspection.

**Preregistration:** `M-631_margin_tail_utility_feasibility_preregistration.md`. **Selection slate:** `M-631_reselection_after_M630_feasibility.md`.

**Screen disposition:** Five paired seeds completed under the 12-second helper context in 1,080.96 seconds. Integrity passed. Treatment-minus-control spread +17.6, paired t95 [-158.43,+193.63]; descriptive only. Tail activation was 28/28 clear states (100%); trial/time differences 0.87%/2.18%, passing compute match. All frozen continuation gates passed. See `M-631_screen_results.md`.

**Confirmation disposition:** The freeze selected the global Python launcher and user-site `scrabble_native`, missing `last_depth2_root_movegen_ms`. Arm A failed on the first search turn; Arm B never launched; no panel JSON was created and the empty turn stream was preserved. After rebuilding `mitsake/.venv` with `maturin develop --release`, the repository venv imports the required APIs. Retire all conditional seeds 20270793-20270802; do not rerun, replace, pool, or inspect outcomes. No default/champion/EX-182 change.

**Next action:** Follow the three-family slate `M-631_post_disposition_research_slate.md`; M632 is selected in Data/opponent characterization to test phase-conditioned T4 action likelihood on fresh game-grouped training/validation data. The source audit found persistent SMC, generic CRN, and exact-search drafts were previously covered and withdrew them before implementation. M632 is preregistered in `M-632_phase_conditioned_choice_preregistration.md`; fresh development seeds are now reserved. Freeze the repository venv executable with native API preflight before collection.

### Task M-632: phase-conditioned opponent choice policy

**Primary family:** Data, opponent characterization, empirical behavioral models. This changes family from M630/M631 Evaluation/utility streak 2; M632 starts a new family sequence.

**Hypothesis:** Macondo v0.13.9's probability of selecting a legal play from `softmax(static_equity / T)` varies with public bag-size phase. A small frozen temperature map selected only on training games will improve game-weighted held-out action log score over fixed T4, while maintaining frozen support/calibration criteria.

**Selection slate:** `M-631_post_disposition_research_slate.md`. **Preregistration:** `M-632_phase_conditioned_choice_preregistration.md`. M632 is prediction-only and cannot authorize a search default, strength claim, EX-182 advancement, or champion change. All M631 confirmation seeds 20270793-20270802 are retired. Development seeds 20270803-20270842 are reserved; confirmation seeds 20270843-20270862 are conditional only.

**Implementation status:** M632 freeze and collector scripts now require the exact repository virtualenv, verify native exports, hash the actual imported binary extension, and isolate panel output. The scorer verifies game/seed/terminal coverage, rack isolation, tile conservation, unique move replay, and game-group separation; training-only temperature selection is fixed to the preregistered grid. `py_compile` and deterministic scorer/runtime self-checks pass. No historical game outcomes were used for fitting.

**Development disposition:** The frozen 40-game block completed in 1,203.39s and integrity passed. Training selected T6 for bag>=10 and T4 for bag<10. On the disjoint 20-game validation split, phase-model minus fixed-T4 action log likelihood was +0.1495 nats/play (95% game-cluster bootstrap CI [+0.0137,+0.3067]); all support, mean, and lower-bound advancement gates passed. Top-K support is recorded as a descriptive secondary metric. See `M-632_development_results.md`; this is not strength evidence.

**Confirmation disposition:** The independent 20-game block completed in 580.14s. With the frozen T6/T4 map, held-out log-likelihood gain was +0.1895 nats/play (95% game-cluster CI [+0.0811,+0.3080]); high/low phase support was 173/55 plays across 20 games each. All confirmation gates passed. Top-K action coverage was 46.1%/58.8%/70.6% at K=4/8/16. See `M-632_confirmation_results.md`. This confirms action prediction only, not strategy or strength.

### Task M-633: transfer phase-conditioned opponent choices into depth-2 replies

**Status:** Complete; correctness passed and runtime feasibility failed. No seeds or strength panel.

**Classification:** Runtime/correctness infrastructure prerequisite; not a substantive-family count. M632's substantive Data/opponent-characterization streak remains 1.

**Hypothesis:** Sampling a reply from full-support static-equity softmax using M632's frozen public phase map (T6 for bag>=10, T4 below 10) will make Mitsake's depth-2 opponent response closer to confirmed Macondo action behavior and may improve strength against pinned Macondo at matched compute.

**Disposition:** Fixed stream forwards numeric `depth2_reply_tau`; opt-in phase mode uses T6 at projected public bag>=10 and T4 below 10. Python bridge tests, Rust phase-boundary tests, four frozen 100,000-draw full-support distribution conditions, and native integration smoke passed. Exact M603 12-position T4 replay reduced median runtime by 23.37% (ratio 0.76633), with all 12 fixtures faster; the frozen gate requires >=25% and >=8/12. Runtime gate failed. No M634 strength panel is allowed under this stream treatment. See `M-633_streaming_reply_bridge_correctness_results.md`, runtime freezes/results, and 11-check audit. No default/champion change.

**Selection evidence:** M632's fixed phase map was independently confirmed at +0.1895 nats/play, 95% game-cluster CI [+0.0811,+0.3080]. M602's fixed-T4 response policy was harmful on its small screen with compute mismatch; M603's streaming sampler narrowly missed its isolated runtime gate. These are explicit risks. Preserve both results; M633 is a new transfer test, not a reversal of M602.

**Preregistration:** `M-633_streaming_reply_bridge_correctness_preregistration.md`. **Source audit:** `M-633_stream_tau_bridge_source_audit.md`.

### Task M-634: phase-likelihood hidden-rack posterior prediction

**Status:** Complete; cohort infeasible; labels unopened. Seeds 20270863-20270882 retired.

M634 completed 20 fresh games but stopped label-blind at 14/20 low-phase eligible groups, below the 15-group minimum; high phase was 20/20. It performed no posterior calls and did not access rack labels for scoring. Public replay passed. No Brier estimate or hypothesis inference. Preserve the 37-input freeze, collection/panel/turns/log, label-blind selection artifact, 44-check feasibility audit, and results report. No replacement states or seeds.

### Task M-635: fresh phase-likelihood rack-posterior test

**Status:** Collection incomplete; seeds 20270883-20270922 retired; hypothesis unadjudicated.

M635 was the documented same-family exception selected after the three-family slate: M634 established only that the registered low-phase selector yields 14/20 groups, while M632's confirmed phase action model still leaves its rack-inference transfer untested. The frozen 40-game collection stopped at 425.78s during seed 20270897 after 14 complete games and 21 partial-game turn rows. Macondo v0.13.9 `SIMMING_BOT` hit its frozen 12-second context deadline and panicked in `endGameBest`; panel JSON was not produced. The predictor and scorer were not run. Retire all seeds 20270883-20270922; preserve raw partial artifacts; no retries, replacements, pooling, rack-posterior inference, or strength claim. See `M-635_phase_likelihood_rack_posterior_results.md`. The Belief-state streak remained 2 through M635; M636 changed to Compute-allocation.

See `M-635_research_diversity_slate.md`, `M-635_phase_likelihood_rack_posterior_preregistration.md`, and `M-635_phase_likelihood_rack_posterior_results.md`. No default/champion/EX-182 change.

### Task M-636: pilot-adaptive paired root-world sampling

**Status:** Complete; synthetic mechanism gates pass; no Scrabble strength inference.

**Primary family:** Compute allocation, sampling, and metareasoning. This changes from M635's Belief-state streak 2; the Compute family streak is now 1.

The three-family M636 slate selected a bounded common-random-number test. The initial runner block 6360001-6360009 was retired after a cell/metric key collision; no raw output or outcome summaries were analyzed. Under the documented correction amendment, a fresh frozen block 6360010-6360018 ran all nine covariance/gap cells (100,000 replicates each); integrity audit passed 9/9. Positive-covariance regret reduction was 54.39%-60.42%, with paired 99% intervals below zero in all three gaps. Zero/adverse safety gate passed. Exploratory adverse breakdown: treatment chose the runner-up more often but lower-ranked actions less often. See `M-636_paired_root_world_sampling_results.md` and raw/audit artifacts. No production/default/champion/EX-182 change.

### Task M-637: legal-state paired-world covariance and marginal audit

**Status:** Complete; cohort infeasible before value evaluation.

**Primary family:** Compute allocation, sampling, and metareasoning (streak 2). The M637 slate compared three distinct families and selected a fresh legal-state audit to satisfy M636's explicit transfer requirement. All 32 fixed local self-play games completed, but the preregistered 4-12 legal-play selector found zero states. It stopped before a root freeze, sampled racks, or native value calls. Preserve the 13-input implementation freeze, public-only empty cohort, and 5-check feasibility audit. Retire the entire local game seed block; do not relax the selector or replace states. The M636 actual-Scrabble transfer remains untested. No Macondo seeds, strength inference, or production change. Compute-allocation streak remains 2; next substantive family must differ.

See `M-637_post_M636_research_slate.md`, `M-637_legal_state_paired_world_covariance_preregistration.md`, and `M-637_legal_state_paired_world_covariance_results.md`. No M635 artifacts or seeds are inputs; no default/champion/EX-182 change.

### Task M-638: early high-phase action-likelihood rack posterior

**Status:** Complete; fresh seeds 20270923-20270962 spent and retired; predictive gate passed, with no strength claim.

**Primary family:** Belief state, rack inference, hidden-information modeling. M637 left Compute-allocation streak 2, so M638 changes family and begins a new Belief-state streak.

The M638 three-family slate selects the still-unadjudicated M632-to-rack-posterior transfer in the high-bag phase only. M632 confirmed T6 action prediction for bag>=10; M634 had 20/20 high-phase selector coverage but stopped on low-phase infeasibility. M635 never ran prediction/scoring and its helper panic occurred near the endgame. M638 uses a fresh fixed 40-game cohort, max 16 plies/game, first eligible high-phase state only, and requires >=30 game groups before any posterior calls. Compare unchanged T3 control with frozen M632 T6 using identical 64-particle proposals and 500ms caps. Freeze public predictions before opening rack labels; retain the 95% Brier, 75% compute, and uniform-calibration gates. Any helper timeout/panic retires all seeds. No M635 data/labels or strength inference.

- [x] Freeze 29 source/runtime/opponent inputs before collection; compile all four dedicated scripts and verify pinned opponent interface.
- [x] Collect 40/40 fresh Macondo games at 16 plies with no helper failure (760.01s); retire seed block after use.
- [x] Public replay passed all 640 turns; label-blind selector retained 39 states/39 game groups; T3/T6 prediction vectors frozen before labels.
- [x] Rack labels verified against replay; primary Brier difference -0.00023637, game-cluster 95% CI [-0.00034647,-0.00013222], update fractions .9487/.9231, uniform guardrail passed.
- [x] Disposition: high-phase predictive gate passed; no strength, default, champion, or EX-182 claim. Belief-family streak = 1; route M639 using fresh EX-182 data.

See `M-638_post_M637_research_slate.md` and `M-638_early_high_phase_rack_posterior_preregistration.md`. No default/champion/EX-182 change.

### Task M-639: phase-aware posterior in depth-2 search

**Status:** Collection incomplete at the frozen 7,200-second control-arm cap; full seed block retired. No strength inference. See `M-639_phase_aware_posterior_search_results.md`.

**Primary family:** Belief state, rack inference, and hidden-information modeling. M638/M639 make the consecutive substantive family streak 2. The M639 hypothesis remains unadjudicated because its frozen panel did not produce paired data.

The control arm produced eight complete games and one partial in 7,200.36 seconds under the frozen 1,200-second helper context. Treatment never started. Preserve the partial trace but do not score it, restart the panel, change the helper budget, or reuse/replace seeds 20270963-20270982. No default, champion, EX-182 baseline, or promotion status changed.

**Next route:** M639's three-family post-disposition slate selects M640 in Data/opponent characterization to test a held-out leave-value coefficient in Macondo action likelihood. M615's overlapping score/equity policy mixture was withdrawn before preregistration. M632 source audit confirms legal move scores and equities can be replayed, and NWL23 equity minus score yields the leave term. Freeze a fresh game split, gamma grid, coverage, and compute gates before implementation or collection. Fresh Macondo seed begins at 20270983. See `M-640_post_M639_research_slate.md`. No M640 seeds are reserved.

### Task M-640: leave-value coefficient for opponent action likelihood

**Status:** Complete; development predictive gate passed, independent confirmation inconclusive. Seeds 20270983-20271062 are spent and retired.

**Primary family:** Data, opponent characterization, empirical behavioral models. M640 changes family from Belief state/rack inference, whose streak is 2.

The M632 source audit confirmed that the scorer replays every legal move from the observed acting rack and stores move score and static equity; on NWL23's KLv2 path, equity minus score isolates leave value. M615's finite score/equity archetype mixture missed its registered advancement gate, so M640 tested a materially different continuous leave-value coefficient in `softmax((score + gamma * leave_value)/6)`, with T6 and gamma=1 as the fixed baseline.

**Disposition:** Development selected gamma=1.25 and passed validation (+0.04678 nats/play; 95% game-cluster CI [+0.00531,+0.09572]). Independent confirmation gave +0.02369 nats/play but its 95% interval [-0.01139,+0.06283] crossed zero. Registered status is `INCONCLUSIVE_OR_INFEASIBLE`: neither confirmed nor falsified. Integrity passed on 149 eligible plays from 20 held-out games; no rack-inference, strategy, or strength claim. No gamma integration or default/champion/EX-182 change. Seed blocks 20270983-20271042 and 20271043-20271062 are spent and retired; next fresh Macondo seed 20271063. See `M-640_development_results.md` and `M-640_confirmation_results.md`.

**Next route:** M640's primary family was Data/opponent characterization (streak 1). Select M641 from a documented slate spanning at least three distinct mechanism families; record family lineage before preregistration. The policy requires a different family after two same-family experiments. No M640 rerun, coefficient retune, seed replacement, or confirmation pooling.

Preregistration: `M-640_leave_value_choice_preregistration.md`. Seed ledger: `M-640_seed_reservation.md`.

### Task M-641: independent fixed leave-value replication

**Status:** Complete; fixed-gamma action-prediction replication passed. Seeds 20271063-20271142 are spent and retired.

**Primary family:** Data, opponent characterization, empirical behavioral models. M640/M641 make this consecutive-family streak 2; after M641 disposition, M642 must use another primary family.

M640's independent confirmation point estimate passed the +0.02 nats/play gate, but the 95% game-cluster CI crossed zero. The M641 three-family slate compares (A) fixed-coefficient independent replication, (B) real-root pilot-adaptive paired sampling, and (C) information-set search. Select A for its high information value and bounded cost. Freeze gamma=1.25, temperature 6, all M640 metric/integrity definitions, and unchanged predictive gates. Collect 80 new 16-ply Macondo v0.13.9 games on seeds 20271063-20271142; 12-second helper, 7,200-second cap, no interim inspection, no retune, no M640 data reuse, no replacement or pooling. Even a pass is action prediction only.

- [x] Record the three-family slate, external source notes, preregistration, and seed reservation.
- [x] Prepare dedicated collector, scorer, and runtime/source freeze scripts; `py_compile` passes.
- [x] Freeze 28 source/runtime inputs; collect 80/80 games in 1,437.28s; all games reached 16 plies.
- [x] Replay/integrity passed 1,280 turn rows, 587 eligible choices/80 games, zero rack leaks; fixed gamma=1.25 gain +0.02613 nats/play, 95% game-cluster CI [+0.00133,+0.05306].
- [x] Archive result; route M642 to Belief-state family under the post-disposition three-family slate.

See `M-641_post_M640_research_slate.md` and `M-641_leave_value_replication_preregistration.md`. No default/champion/EX-182 change.

### Task M-642: action-likelihood transfer to hidden-rack posterior

**Status:** Closed after integrity-valid M642 collection and scoring. The predictive gate failed and the result is inconclusive; no production or strength change.

**Primary family:** Belief state, rack inference, hidden-information modeling. This changes family from the completed Data streak of 2, as required by the diversity policy.

Test whether M641's independently replicated `softmax((score + 1.25 * leave_value)/6)` action likelihood improves held-out rack-composition prediction when multiplied by a public unseen-tile prior. The source audit found that the current updater implements only equity softmax in scalar, batched-native, and deadline-budgeted paths; prepare an opt-in treatment and parity/runtime feasibility check without changing defaults. Compare with gamma=1 under identical particle proposals and compute budgets; use fresh NWL23 Macondo games from seeds 20271143-20271222.

- [x] Preregister M642 and reserve 80 fresh seeds; freeze the rack selector, label opening, and Brier gates.
- [x] Audit scalar, batched-native, and deadline-aware likelihood paths.
- [x] Implement opt-in leave-weighted native likelihood, Python bridge, and updater parameter; keep default gamma=1.0.
- [x] Verify scalar/batch/budgeted parity, gamma=1 compatibility, unsupported actions, determinism, and 64-particle runtime.
- [x] Create and validate the implementation/source freeze before collection.
- [x] Collect the complete frozen 80-game block and validate the public replay.
- [x] Freeze 78 label-blind paired predictions before rack-label scoring.
- [x] Score once under the frozen Brier/bootstrap gates; preserve the prelabel manifest correction.
- [x] Archive the inconclusive result and route M643 from a three-family slate.

M641 games/outcomes cannot be reused. A predictive pass does not establish better moves or strength and does not authorize production integration.

M642 seeds 20271143-20271222 are spent and retired; next Macondo seed 20271223. Do not tune gamma or particle settings on M642 rack labels. See the result report, decision, correction note, and artifacts.

## M643: protected-core Pareto fringe for root action support

**Status:** Disposed incomplete due to the registered full-action oracle exceeding the 1,800-second budget. The hypothesis is unadjudicated; no engine/default/champion change.

**Primary family:** Root candidate generation and action support (streak 1). M642's Belief family ended at streak 1.

Test a 12-action candidate set that protects the top eight equity-ranked members of the current E4+S8 slate, then fills four slots from a continuous Pareto frontier over score, static equity/leave, and board exposure. Compare its best action under a frozen sampled-rack immediate-reply oracle with the current 12-action E4+S8 shortlist on fresh legal high-branching NWL23 positions. This changes M612's fixed-cell replacement rule: the current top-eight core is protected, and only the remaining four slots are replaced. Diagnostic only; fresh-state mechanism evidence does not establish match strength.

- [x] Compare Root candidate generation, Compute allocation, and Search structure families; select Root candidate generation.
- [x] Preregister the frontier, public state selector, rack-world oracle, simple-regret metric, local seeds, and falsification gates.
- [x] Implement public-only state generation, Pareto shortlist, and full-action one-reply oracle; focused selector tests pass.
- [x] Freeze sources and the 64-state cohort before oracle values; cohort minimum passed with 64 distinct games.
- [x] Execute under the hard cap; one state completed in 81.21s. The 64-state workload projects to 13,573.6s, so stop rather than weaken the oracle or subset states.
- [x] Preserve the single-state partial output without analyzing its values; archive as computationally infeasible, not a mechanism result.
- [x] Route M644 to exact reply-argmax parity and runtime feasibility audit before any fresh-seed candidate-support follow-up.

See `M-643_post_M642_research_slate.md`.

Do not rerun M643 state seeds or inspect its partial outcome values. Details and hashes are in `M-643_protected_core_pareto_fringe_results.md` and `M-643_partial_run_disposition.json`.

## M644: exact top-equity reply evaluator feasibility

**Status:** Closed; exact parity passed, speed gate failed. Infrastructure-only; substantive-family streak unchanged.

M644 completed on the frozen 12 fixtures. Full legal Python/Rust identity parity and native rank-one action/value parity passed 12/12, but median speedup was only 1.213x versus the 5x gate. The ranker materializes and sorts all legal moves. Archive: `M-644_exact_reply_argmax_results.md`; do not tune or repeat on its fixtures.

## M645: streaming exact best-equity reply feasibility

**Status:** Closed incomplete; combined exact parity failed on fixture 6 and the runner stopped. M643 remains unadjudicated.

- [x] Freeze 12 fresh fixtures and source/runtime hashes before evaluation.
- [x] Run once; five fixtures passed, sixth failed the combined identity/value gate; remaining fixtures not run.
- [x] Preserve partial timings and outcome state without retries; archive a possible, unconfirmed tie-order diagnosis.
- [x] Route M646 through a three-family slate; algebraic cancellation preserves the registered primary paired endpoint while eliminating the full-action reference.

See `M-645_streaming_exact_reply_results.md`. Do not rerun or replace seeds 64510001-64510012.

## M646: protected-core Pareto fringe with exact paired shortlist comparison

**Status:** Closed inconclusive; all 64 states evaluated, primary improvement gate failed. Root candidate support streak reached 2.

The common full-action optimum cancels exactly from treatment-minus-control regret. Evaluate only the unique union of both 12-action shortlists, at most 16 actions/state, using identical eight opponent-rack worlds. Primary endpoint and gates remain identical to M643. No absolute regret claim; no M643/M645 data or seeds reused.

- [x] Compare Root candidate support, Compute allocation, and Runtime batching; select paired shortlist exact comparison.
- [x] Preregister exact cancellation, fresh-state selector, paired worlds, bootstrap, gates, and compute bound.
- [x] Implement selector/oracle/analyzer and focused identity/core/cancellation tests; 5 tests pass.
- [x] Collect 64 fresh public states from 64 distinct games; freeze sources/cohort before rack-world values.
- [x] Run the paired shortlist oracle in 292.21s; 6,392 reply evaluations, 98.76% fewer than M643's full-action estimate.
- [x] Analyze once by game cluster: D=0 in all 64 states, 95% CI [0,0]; primary gate failed, comparative harm guardrails passed, interval spans zero so mechanism is inconclusive.
- [x] Archive the result and route next to a different family under the streak-2 guardrail.

See `M-646_paired_shortlist_results.md` and `M-646_decision.md`. Do not tune on M646 states or reuse its seeds.

## M647: sequential-halving allocation of opponent-rack worlds

**Status:** Closed before rack-world evaluation; public cohort passed, but the fixed 12-arm allocation was infeasible at the first state's eight-action E4+S8 pool. Compute-allocation streak is 1; mechanism untested.

Primary family: Compute allocation, sampling, and metareasoning. Compare uniform eight-world evaluation of each E4+S8 action with a 96-call sequential-halving schedule. Select moves before 32 independent held-out rack worlds, evaluate both selected moves on common held-out worlds, and bootstrap by game. No M643/M645/M646 outcomes or seeds may be used.

- [x] Compare Compute allocation, Belief state, and Search structure families; select sequential halving.
- [x] Preregister the fixed equal-call allocation, held-out metric, gates, seeds, and resource cap.
- [x] Collect 32 public states; the pre-value E4+S8 width audit stopped at state 1 (k=8), so no rack worlds were sampled.
- [x] Archive as fixed-width infeasible, retire all M647 seeds, and preserve the compute-allocation hypothesis as untested.
- [x] Preregister M648 with a width-conditional 8k equal-call schedule on fresh seeds.

## M648: width-conditional sequential-halving allocation

**Status:** Closed with evidence against the registered sequential-halving schedule. All 32 games completed; Compute-allocation family streak reached 2.

Keep the E4+S8 selector but support its realized width k=8-12. Uniform control and sequential-halving treatment each receive exactly 8k training action/world evaluations; select before independent held-out rack worlds and compare held-out utility. This is a protocol repair for M647's pre-value width failure, with fresh seeds and no M647 data reuse.

- [x] Implement allocation schedule for k=8-12; focused tests verified exact budgets for every width.
- [x] Collect/freeze 32 fresh states from 32 games and freeze per-state E4+S8 manifests before rack worlds.
- [x] Run equal-budget training and independent held-out evaluation in 181.36s; all widths passed integrity.
- [x] Analyze once: mean -0.1412 points, 95% CI [-0.3866,0]; preregistered evidence-against condition met.
- [x] Archive result and route away from Compute allocation after streak 2.

See `M-648_sequential_halving_results.md` and `M-648_decision.md`. Do not retune on M648 states or reuse its seeds.

## M649: phase-conditioned opponent reply policy

**Status:** Complete. The frozen screen passed integrity but was inconclusive; do not run the conditional confirmation.

Primary family: Opponent action/reply policy, changing family after Compute-allocation streak 2. The existing phase-conditioned softmax reply uses temperature 6 when the projected bag is >=10 and 4 otherwise; it does not use gamma=1.25. M632/M638/M641 are predictive evidence only. This fresh max-score comparison passed integrity but was inconclusive (-52.9 paired points; t95 [-189.6,+83.8]); the conditional confirmation did not pass. See M649 preregistration/results/decision. No temperature tuning or M649 outcome reuse.

- [x] Compare Opponent reply policy, Belief state, and Search structure in the three-family slate; select reply policy.
- [x] Audit the current EX-182 harness, constraints, and native mode dispatch; correct the slate's gamma=1.25 mismatch.
- [x] Preregister paired seeds, compute/time budgets, quality floors, continuation gate, and confirmation rules.
- [x] Implement/freeze the integrity analyzer; focused Python/native path checks pass and the 18-file input freeze verifies.
- [x] Run both frozen paired panels; integrity passed and primary analysis ran once after the complete panels.
- [x] Archive the inconclusive outcome, resource diagnostics, source freeze, and seed disposition; route the next hypothesis through a fresh diversity slate.

## M650: persistent joint rack/style belief

**Status:** Complete; exact component checks passed, predictive integration failed the registered runtime gate. No external Macondo seeds or rack labels were collected.

Primary family: Belief state, rack inference, and hidden-information modeling (streak 1). Maintain game-level posterior weights over fixed action-likelihood styles while propagating hidden-rack particles through known plays and unknown without-replacement refill draws. Marginalize the fixed finite style set exactly for each rack trajectory. This is structurally different from M642's one-action fixed-gamma posterior transfer. Use no M641/M642/M649 outcome labels for tuning and no M649 seeds.

- [x] Compare Search, Belief, and Compute families in the post-M649 slate; select joint rack/style belief.
- [x] Audit the existing persistent rack filter and preregister exact-state/transition and conditional predictive gates; no external seeds reserved.
- [x] Implement and test a standalone log-space finite-style marginalization primitive; preserve current defaults.
- [x] Run exact style-sequence and tiny without-replacement mass fixtures; all five pass and are archived.
- [x] Integrate the style posterior into persistent rack particles; the exact two-action joint fixture, resampling propagation, and native multi-style parity passed focused checks.
- [x] Run the frozen runtime pilots and close after the first valid state exceeded 1.2s/update in all three variants (4.164s, 11.913s, 12.240s). Do not reserve conditional Macondo cohort or integrate into SearchAgent.
- [x] Preserve the retired-seed reuse deviation; exclude the invalid 12.774s repeat. Keep source primitives as opt-in research stepping stones; defaults and champion unchanged.

## M651: persistent opponent-model uncertainty matrix diagnostic

**Status:** Complete; deterministic fixture gate passed. Archive retained as a diagnostic only.

Primary family: Opponent action/reply policy (family streak 1); secondary: Search/decision rule. Compare fixed-prior posterior-predictive action values against candidatewise worst-case values on hand-calculated finite payoff tables. This tests a difference in risk criterion only; neither is presumed superior, and no strength or Scrabble-state inference follows.

- [x] Compare three distinct candidate families; select the matrix diagnostic without using M649 outcomes to set its model support, prior, or thresholds.
- [x] Preregister disagreement/control matrices, exact expected outputs, resource cap, contamination policy, and falsification conditions.
- [x] Implement an isolated pure decision helper; do not connect it to SearchAgent or defaults.
- [x] Run the focused eight-test suite; both exact fixtures and input validation passed. Acknowledge that the initial test preceded the source hash freeze; preserve the deviation and perform a frozen-input rerun.
- [x] Freeze implementation/tests and rerun the focused suite; archive output, results, and decision. The pre-freeze initial run is documented as a sequencing deviation, not independent confirmation.

## M652: matched-budget court fairness audit and proposal

**Status:** Complete. Read-only audit, proposal, and historical-evidence correction archived; no panel preregistered or launched. The proposed 1.2s court is withdrawn as a next action because prior M523-M527/M572 work already covers it and identifies a known endgame failure.

Primary family: Runtime, correctness, and measurement infrastructure (audit-only; does not advance/reset the substantive family streak). The fresh three-family slate selected a forensic comparison of EX-182 and M649 compute accounting, with a proposal for a separately preregistered, equal per-decision compute court. Retain EX-182 unchanged as the historical promotion comparator. Do not modify its court, thresholds, seeds, or defaults, and do not launch a panel.

- [x] Read the active exploration policy and rung-13 court specification.
- [x] Audit M649 per-agent turn wall time, thread settings, helper watchdog versus internal deadline, and harness wall residual.
- [x] Record missing CPU-time evidence, source-level timeout behavior, risks, and concrete preflight gates for a future separate court.

## M653: game-level bounded search-credit bank

**Status:** Complete; ledger arithmetic and 14 focused tests passed. M649's 240 historical decision times were replayed for resource accounting only: 31 hypothetical zero-cap turns across 7/20 games, maximum zero-cap run 9; full decision wall exceeded the issued cap in 89/240. Because M649 uses another policy and does not isolate the existing cap-metered interval, bank feasibility is unresolved. No SearchAgent integration, strength inference, seed use, or default change. Primary family Compute, streak 1. See `M-653_game_level_search_credit_bank_results.md`.

**Next:** M654 resolved the cap-meter timing interval with local instrumentation; it did not validate a game-level budget bank on representative positions. M649 has no per-turn cap-meter values and must not be retroactively imputed. Choose the next substantive hypothesis from a fresh three-family slate before any new algorithm. Current Compute-family streak = 1. EX-182 and all promotion gates remain frozen; M653/M654 used no Macondo seeds.

## M654: depth-2 cap-meter timing diagnostic

**Status:** Complete; exact Rust cap-meter elapsed telemetry is exported through `SearchStats.to_dict()`. Release build and 8 focused tests passed; fixed-fixture moves/counters match the pre-change baseline at zero/high caps. Ten-run timing sample is diagnostic only. No game-level bank integration, Macondo panel, strength claim, or default change. Full result and deviations: `M-654_cap_meter_timing_diagnostic_results.md`.

**Next:** M655's fresh slate selects a prospective legal-root fixed-total-cap test of the game-level credit bank. No seed is reserved, no Macondo outcome is reused, and no EX-182 panel is authorized. The primary family will be Compute, so the next substantive experiment must use a different family.

## M655: game-level fixed-total-cap search-credit test

**Status:** Complete. First held-out run invalidly used Python fallback; preserve and supersede it. Corrected retry1 Rust run passed integrity but completed 1.303x full trials against the preregistered 1.5x threshold, and two of five sequence ledgers ended in small debt. The registered controller failed its resource mechanism gate. No playing-strength claim, Macondo seeds, EX-182 panel, default, or champion change. Compute-family streak = 2. See `M-655_game_level_credit_bank_results.md`.

## M656: corrected selection â€” square-token value model feasibility

**Status:** The original online reply-style posterior selection was superseded before preregistration after a prior-artifact audit found direct overlap with M615/M650. The exact low-bag alternative overlaps existing opt-in `depth2_peg1_preendgame` work and public MAGPIE PEG. The corrected three-family slate selected an independently implemented square-token transformer with outcome-conditioned spatial heads. Its synthetic T4 resource pilot passed all four frozen gates: 658.65 examples/s, 0.947x value-only throughput, 22.98ms batch-50 p95, 616.7MB peak memory; finite gradients and outputs; cleanup confirmed. One first attempt failed before metrics during result packaging and is preserved; a single correction-only rerun passed. This demonstrates resource feasibility only, not training quality or strength. No Macondo data/seeds, defaults, champion, EX-182, or ladder changes. See `M-656_transformer_feasibility_results.md`.

**Family status:** M656's synthetic feasibility work and M657's collection failure/repair are infrastructure-only; M655 Compute streak remains 2. M657 generated no games or labels and did not test the Evaluation/value-model hypothesis. The full M657 seed block 20271228-20273227 is retired. The next new hypothesis requires the diversity policy's documented three-family slate and must use fresh preregistration and seeds.

**Disposition:** Collection failed before autoplay because piped input was ignored by Macondo readline; exit code 0 was mistaken for success, and no data, labels, or model were produced. The runner was repaired and now rejects missing acknowledgment, game/seed mismatches, and empty turn logs. The full seed block is retired. See [`M-657_collection_runner_failure_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-657_collection_runner_failure_disposition.md). The substantive hypothesis remains untested; do not reuse its seeds or treat this as evidence about the model.

**Next:** M658 has been selected by the fresh three-family slate, but remains unregistered. Preregister an independently authored, streaming/packed-data, scale-aware learned evaluator study with a bounded corpus/compute feasibility gate and a direct opt-in strength path. Reserve no seeds until the data representation, memory budget, resumable T4 training schedule, strength evaluator and frozen compute court are specified. If these cannot support an adequately sized corpus in bounded jobs, return to a new three-family slate before collecting data. M417's 808 transitions and consumed evaluation splits remain ineligible. No model defaults/champion change; any strength claim requires a separate equal-compute held-out court.

## M657: game-grouped shared transformer and spatial auxiliary targets

**Status:** Formally disposed after an invalid collection attempt before any game began. No training, labels, or hypothesis evidence. Seeds 20271228-20273227 are retired. The collector defect and corrected implementation are documented in [`M-657_collection_runner_failure_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-657_collection_runner_failure_disposition.md).

**Next:** M658 was selected by the required three-family slate; preregister its scale-aware data/compute feasibility and direct opt-in strength path before any code or seed use. The M657 transformer hypothesis remains untested and its seed block cannot be reused.

## M658 candidate: scale-aware learned evaluator

**Selection status:** Selected from the three-family slate in [`M-658_post_M657_three_family_slate.md`](../ai-vault-scrabble/AI_Vault/experiments/M-658_post_M657_three_family_slate.md). Primary family Evaluation/value models; the substantive streak starts at 1 only when the mechanism is tested. Stage 0 was infrastructure-only; the substantive mechanism remains untested.

**Evidence:** External source reports direct strength improvement from spatial heads, and M656 established synthetic T4 training feasibility. The local M657 design is rejected as underpowered for strength (2,000 games), and its seed block is retired. No large training corpus is present. Estimated 20M-example training cost is ~304 T4-hours for six passes, three paired initializations and two arms at M656's measured rate; a full-row 20M feature matrix exceeds available disk/RAM without a packed or streamed pipeline.

**Status:** M658 Stage 0 corrected retry passed; both seed blocks 20273228-20283227 and 20283228-20293227 are retired. Corrected run: 10,000 games, exact ID/turn coverage, 586.693 games/s, 2,322.4268 raw bytes/game, 17.0447s, all frozen infrastructure gates pass. No outcomes were read; this does not advance the Evaluation family streak. See `M-658_stage0_retry1_data/pilot_result.json` and the result report.

**First attempt:** invalid before game start: Macondo's source combines a Windows `filepath.Join` with URL-path paired-log naming, so the absolute output directory produced an invalid `games-C:\...` name. The validator rejected the run; no games/outcomes were read and seeds 20273228-20283227 are retired. Amendment and fresh block are in [`M-658_preregistration_amendment_windows_output_path.md`](../ai-vault-scrabble/AI_Vault/experiments/M-658_preregistration_amendment_windows_output_path.md).

**M658 Stage 0B:** The frozen CPU inference feasibility sweep falsified the current 3.65M-parameter transformer for legal-candidate scoring: batch-64 p95 was 4.317s vs the preregistered 200ms gate. The 600s sweep ended incomplete at 616.28s because warm-up forwards were not cap-checked; the completed batch-64 gate remains valid evidence against this configuration. No game data or labels were read. See `M-658_cpu_inference_feasibility_results.md` and the frozen JSON; preserve the incomplete run.

## M659: factorized state/action value evaluator feasibility (complete; infrastructure only)

**Selection:** The post-M658 three-family slate selects Evaluation/value models, changing from full per-action transformer inference to one root-state encoding plus compact action-conditioned scoring. Family streak remains Compute 2 until a playing mechanism is actually tested. See [`M-659_post_M658_cpu_inference_three_family_slate.md`](../ai-vault-scrabble/AI_Vault/experiments/M-659_post_M658_cpu_inference_three_family_slate.md).

**Result:** Final corrected freeze v9 passes the CPU gate: 41 active positions across eight local NWL23 games; exact native/Python play parity; 160,951 parameters; 584,089,600-byte Windows peak working set; complete state-to-action p95/max 139.14/210.84ms; scalar outputs finite and deterministic. The v5 Python move-generation path failed latency and stage timing identified move generation as dominant; the existing Rust enumerator passes exact parity and the final latency gate. v3-v8 failed/incomplete diagnostics are retained and excluded. No model training, outcome reading, external seed reservation, strength result, or default/champion/EX-182 change. See `M-659_factorized_cpu_feasibility_results.md`.

**Next:** M660 preregisters a game-grouped factorized action-policy learning and held-out adequacy study before opening M658 pilot logs. M658's 10,000 pilot games may be training only; validation/test require fresh separate blocks. Freeze the streaming pipeline, complete-legal-action objective, sample policy, model adequacy gates, resumable training budget, held-out test and opt-in direct strength path before reserving seeds. Do not call action prediction a playing-strength gain; no default/champion/EX-182 change.

## M660: factorized complete-support action policy (registered; v14 pre-execution failure)

**Hypothesis:** A root-context encoder with a sparse action head trained by listwise cross-entropy over every legal action can predict HastyBot's selected move on fresh game groups better than uniform choice and the current GreedyAgent top action, while meeting M659's complete-path CPU budget. This is action-prediction adequacy only, not strategic strength.

**Data state:** M658's 10,000-game pilot remains training-only. Original validation 20293228-20293527 is retired because the correctness smoke touched one root/action. Fresh validation 20293828-20294127 was prospectively reserved and ID-only collection passed (300 games, 6,926 turns; no outcomes read). The prior test block 20293528-20293827 remains sealed. Freeze v13/input v14 were superseded after a hashed-source edit; corrected freeze v14/input archive v15 bind the replacement split and pass local hashes/CRC; no training or label scoring occurred.

**Execution update:** v14 was a pre-execution transport/handoff failure. The exact endpoint was IDLE after its local process exited; the notebook records upload only; official CLI and plugin session listings report no active assignments, and temporary recovery state was removed. No training, validation scoring, metrics, or checkpoint. M660 does not advance the family streak; Compute remains at streak 2. No GPU job is active.

**Next:** Training freeze v13/input v14 are superseded. Current input is freeze v14 and archive v15, whose hashes/CRC passed. Colab T4 assignment returned HTTP 503 before remote execution; both session listings show no active runtime. Wait for independently confirmed service recovery, then preregister a fresh no-data probe ID and verify remote entry plus artifact recovery. Do not retry during service unavailability or start training before that gate. Keep test seeds 20293528-20293827 sealed.

## M664: selected-action terminal W/D/L prediction (disposed; predictive gate failed)

**Family:** Evaluation, utility, learned value models (streak 1; selected after the M663 disposition slate). **Goal:** determine whether the M659 factorized state/action model predicts eventual outcome of an actually logged HASTY_BOT action better than a simple score/phase baseline on fresh game groups. Labels are realized trajectory outcomes, not counterfactual action values; prediction adequacy is not strength evidence.

**Pre-data audit and correction:** [`M-664_schema_label_feasibility_audit.md`](../ai-vault-scrabble/AI_Vault/experiments/M-664_schema_label_feasibility_audit.md) used only headers and pinned source; no M658 rows/outcomes read. Source inspection identified post-terminal score settlement, so the builder now validates both post-turn scores, summary turn counts, and runtime-extension hashes ([correction](../ai-vault-scrabble/AI_Vault/experiments/M-664_terminal_score_replay_amendment.md)). Focused implementation/protocol suite passes (28 tests). Full protocol: [`M-664_outcome_supervised_value_preregistration.md`](../ai-vault-scrabble/AI_Vault/experiments/M-664_outcome_supervised_value_preregistration.md).

**Frozen allocation:** M658 seeds 20283228-20293227 training-only; validation 20294128-20294427; sealed test 20294428-20294727. Seed rules and one-attempt policy are in [`benchmark-seeds.md`](../docs/plan/benchmark-seeds.md). M660's splits are excluded. Fresh collection is not authorized until collector/source hashes are frozen and ID-only checks are implemented.

**Validation failure and correction:** The frozen builder attempt stopped on Macondo `(exch â€¦)` notation. Retire the entire initial validation block `20294128-20294427`; do not use its logs, outcomes, or summaries. Exchange and parenthesized pass parsing plus rack/bag legality checks were added. Amendment [`M-664_validation_retry1_amendment.md`](../ai-vault-scrabble/AI_Vault/experiments/M-664_validation_retry1_amendment.md) reserves fresh validation `20294728-20295027` in a new directory. The original sealed test block `20294428-20294727` remained unchanged until its frozen one-shot test. Corrected training/validation/test replays passed. Sealed-test NLL gain was +0.014116 (95% CI [+0.002503,+0.025346]): positive signal but below the +0.02 point gate; overall predictive adequacy failed. Memory passed. See [`M-664_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-664_disposition.md). No M658 training or test data may be reopened for tuning.

**Disposition/next:** M664 missed its +0.02 NLL point gate; logged-action prediction is not strength evidence. M665's exact oracle was infeasible, with held-out values unopened. M666's one-shot paired strength panel reached the 7,200-second cap after the 40-game control completed and treatment remained incomplete. Its seed block is retired without outcome comparison or strength inference; see [`M-666_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-666_disposition.md). The M666 post-disposition three-family slate selects M667's online Bayesian action-model mixture.

## M665: threshold-8 exact endgame search (disposed; oracle compute infeasible)

**Primary family:** Search structure and endgame solving (streak 1). **Hypothesis:** expanding the current bag-empty exact solver eligibility from six to eight combined rack tiles can reduce exact move regret within the existing M595 decision budget, with a legal fallback on timeout.

**Frozen allocation:** 400 development seeds `20295028-20295427`; 600 held-out seeds `20295428-20296027`; Macondo v0.13.8 HASTY_BOT self-play, NWL23. Root audit found 173 development and 251 held-out primary game groups. Held-out exact/action values remain unopened.

**Disposition:** the stale-reference first analysis produced 173 invalid rows; the amended compact alpha-beta oracle did not complete one root in its development attempt. No regret or strategic conclusion. Do not rerun unchanged, open held-out values, replace seeds, or use these artifacts for promotion. See [`M-665_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-665_disposition.md).

## M666: threshold-8 compute-matched direct strength test (disposed; wall budget infeasible)

**Primary family:** Search structure/endgame solving (substantive streak 2). **Hypothesis:** threshold 8 improves paired spread against Macondo by >=8 points with paired 95% CI lower >0 under a shared 2,000ms decision deadline. This bounded diagnostic is not the official EX-182 court.

**Frozen allocation:** seeds 20296028-20296047; 40 seat-swapped games per arm (20 matched seed clusters); pinned Macondo v0.13.9 SIMMING_BOT / NWL23; 50ms reserve, cooperative movegen; one attempt, no replacements; 7,200-second combined cap. The corrected retry1 freeze and one-shot runner verify source/runtime hashes before execution.

**Disposition:** control completed 40/40 games in about 103 minutes; treatment ran only until the combined cap, leaving no complete comparison. Do not read control outcomes, resume, replace seeds, or analyze partial logs. This is an execution-feasibility result, not evidence for or against threshold eight. All 20296028-20296047 are retired. No default/champion/EX-182 change.

## M667: online Bayesian mixture of opponent action models (disposed; predictive gate failed)

**Primary family:** Data/opponent characterization (new family after Search streak 2). A within-game Bayesian mixture over fixed leave coefficients `{0.75,1.0,1.25,1.5,2.0}` may improve prequential Macondo action log score over fixed gamma 1.25. Update only from earlier choices in that game and reset at game boundaries.

**Evidence:** M632's phase action model independently replicated predictive gains; M640-M641 supported a fixed gamma=1.25 likelihood. M642's rack-posterior transfer was near zero, so M667 tests action-model uncertainty only; it will not claim rack inference or strategic strength. The external transfer sources, mechanisms, and assumptions are in the three-family slate.

**Result:** frozen 80-game collection completed in 1,462.91s. Both 40-game splits passed replay/integrity and support (292 development and 297 held-out eligible actions; 40 groups each; no rack leaks). Held-out gain was +0.01846 nats/action, but the game-cluster 95% CI [-0.00932,+0.04131] crossed zero, so the registered CI advancement gate failed. Treat the fixed grid/prior as not advanced; do not retune or reuse held-out data. No decision-value, strength, default, champion, or EX-182 inference. Retire seeds 20296048-20296127. Full record: [`M-667_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-667_disposition.md).

## M668: compact tile-multiset keys for exact search (disposed; full-solver speed gate failed)

**Primary family:** Runtime, correctness, and measurement infrastructure (streak 1); selected from the three-family M667 post-disposition slate. **Hypothesis:** exact fixed-size tile-count fields replace allocation-heavy sorted `Vec<String>` rack/bag keys and improve TT construction/probe speed without state collisions.

**Evidence:** M665's Python exact oracle did not finish a root; M666 threshold-8 treatment did not finish its panel. Local `endgame.rs` materializes sorted rack/bag strings per state-key probe. The isolated 16-snapshot Rust prototype passed identity/permutation checks. After correcting a timing-estimator implementation deviation, the preregistered median paired baseline/compact ratio was **2.0841** (70.87ms vs 33.90ms per 100k operations). The original ratio-of-marginal-medians output is invalid and preserved separately. All 18 focused Rust endgame tests passed with `PYTHONHOME` set to the Python base prefix.

**Disposition:** the full-solver compact-key comparison preserved exact score/action/node parity but measured median paired baseline/compact runtime ratio 1.0012, below the 1.10 gate. The synthetic key microbenchmark did not transfer to full solves on its fixtures. No solver-throughput or strength claim; production defaults and champion remain unchanged. See [`M-668_full_solver_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-668_full_solver_disposition.md).

**Next action:** audit/freeze M640 parser/scorer/runtime dependencies; add the full prequential label-timing fixture; then reserve seeds 20296048-20296127 and freeze the 40-development/40-held-out collector and analyzer before collection. No labels/data until hashes and one-attempt watchdog pass. A predictive pass still requires separate decision-value/strength work. No engine/default/champion change.

## M669: symbolic quality-diversity search for exact endgame action values (disposed; diagnostic gate passed)

**Primary family:** Evaluation, utility, and learned value models (substantive streak 1). MAP-Elites and single-objective genetic programming each evaluated 2,048 unique symbolic programs on the same 93 development positions; QD occupied all 9 registered behavior cells.

**Held-out result:** On 87 frozen local bag-empty positions with at most six combined rack tiles, QD mean exact root-action regret was 1.943 points versus static equity 4.885 (improvement 2.943; game-cluster 95% bootstrap CI [1.816,4.207]). The single-objective control was slightly better at 1.874; QD superiority over GP is not established. The preregistered diagnostic gate to a later strategic diagnostic passed, but this is not Macondo match strength or a production-engine result. See [`M-669_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-669_disposition.md) and its source/data freezes. No held-out reuse or tuning.

## M670: bounded exact-endgame timeout fallback (disposed; feasibility failed)

**Primary family:** Search structure and endgame solving (streak 1; this followed M669 Evaluation/streak 1). Preregistered development feasibility gate failed: both arms had no root incumbent on 34/87 positions, but only 11 exact root references completed within 60s (minimum 25). Held-out labels were not opened. Fallback comparative value remains untested; do not expand seeds or relax the rack/oracle limits. Test-only code remains opt-in; no engine default, champion, or EX-182 change. See [`M-670_disposition.md`](../ai-vault-scrabble/AI_Vault/experiments/M-670_disposition.md). The post-M670 three-family slate selects a fresh champion-relative E4+S8 test; preregister before any seed reservation or panel.

## M671: adaptive E4+S8 against production champion (disposed; launch protocol invalid)

**Primary family:** Root candidate generation/action support (family streak 1 after M670 Search). Compare the M595 E4+S8 settings as implemented in the current checkout against `champion-guarded-legacy-depth1` on fresh paired NWL23 seeds against Macondo, with a common 1,200ms maximum decision budget. This is an exploration/adoption diagnostic, not the formal EX-182 court, because its control differs from frozen `equity_score_union`. M596's union control does not settle champion-relative adoption. Current source hashes differ from M595/M596 and no source snapshot is available; inference is limited to the audited, frozen current implementation. The one-shot runner passed unsupported `--search-engine rust`; argparse exited before gameplay. No panel outcomes or strength evidence exist. Retire screen and conditional confirmation seeds 20296128-20296152; preserve console/run manifest; do not retry frozen M671. The analyzer could not load the absent panel JSON. See `M-671_disposition.md`. A protocol-repair exception preserves the unchanged hypothesis as M672 on fresh seeds; implementation/freeze must pass CLI validation first. Do not retune from M595/M596/M598/M599 outcomes. No default, champion, or EX-182 change without the existing promotion review. See [`M-670_post_disposition_three_family_slate.md`](../ai-vault-scrabble/AI_Vault/experiments/M-670_post_disposition_three_family_slate.md).


## M672: E4+S8 protocol-corrected continuation (disposed; inconclusive)

M671 failed before gameplay due an unsupported runner flag. Under the documented same-family protocol-repair exception, retain the exact playing hypothesis, configurations, budget, screen futility and confirmation criteria; remove only the invalid CLI argument in new M672-specific code. Fresh screen seeds 20296153-20296157 and conditional confirmation 20296158-20296177 are reserved. No M671 seeds/outcomes reused. The 55-file implementation/runtime freeze is complete (SHA-256 `e12b11cd4205712272512ea315806d52c61c3f853845405f79369b441fd319d3`). Two focused tests passed; all four panel command vectors parse against the actual CLI; source and seed verifications passed. Rust is selected by `SCRABBLE_ENGINE=rust`. Screen passed integrity (mean +57.8), but it is only a futility check and was not pooled. Confirmation passed integrity on 20 fresh pairs: mean -1.4; paired t95 df19 CI [-76.034,+73.234]. The +8/positive-lower-bound adoption gate failed; upper bound remains positive, so classify as inconclusive. Both arms had 14-0-6 W-D-L; mean search time was 712.884ms treatment vs 155.604ms control; zero deadline overruns. No strength-superiority or promotion claim. Retire all seeds 20296153-20296177; next fresh seed 20296178. Root candidate-support family streak=1; next prepare a fresh three-family slate. No default/champion/EX-182 change. See `M-672_disposition.md`.


## M673: ambiguity-aware minimax-regret reply selection (preregistered; Tier-1 passed)

**Primary family:** Opponent action/reply policy (streak 1 after Root candidate support). M673 tests minimax regret over frozen common rack worlds. Amendment 02 uses current native `{max_score, score_top3_uniform, equity_softmax_all}` mechanisms. Amendment 03's four-process root evaluation passed exact serial/parallel parity and 1.730x throughput; release build and 23 focused tests pass. The 3,756-call local NWL23 pilot projects 2.318h serial work; four-process parity and throughput passed. Source freeze `0ac34033a885ffcfc6556c2399bbc4e487b492504b00351f93de8dc6b9f4338d` covers 39 code/test/runtime/data files. No Macondo source games or outcomes collected. Fresh source seeds are reserved: HASTY 20296178-187, SIMMING 20296188-197, ELITE 20296198-207; next fresh seed 20296208. Next run the frozen collector once under its 45-minute cap; inspect only public-root integrity, then freeze the cohort and evaluate development first under the three-hour total cap. Held-out utilities remain unopened until the dev freeze. See `M-673_frozen-source-checkpoint.md`; no strength inference/default/champion/EX-182 change.

## Active mission continuation: M690 root best-arm identification

M688 public MCTS missed the local timing gate. M689 tested native top-K support/progressive widening: focused Tier1 retry passed 16/16 and 24 fresh support-parity checks passed, but the one-shot local runtime treatment missed the registered p95 and latency-ratio gates. Retire 6890001-6890040; no Macondo seeds or strength evidence. The M689 runtime artifact is qualified because its freeze omitted the loaded native extension binary; no rerun. M690 is selected from a three-family slate as Compute allocation: preregister a fixed-budget root best-arm identification experiment on fresh public states and common scenarios, with explicit independent/Monte Carlo reference and cost accounting. Do not reuse M689 roots. See `ai-vault-scrabble/AI_Vault/experiments/M-689_disposition.md`, the three-family slate, and `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-16-m689-disposition-m690-route.md`.

## M696 active task: cross-profile action-model transfer

**Status:** Preregistered and frozen; seeds reserved. Primary family: Data/opponent characterization (streak 1 after M695 Opponent family).

**Next action:** From `mitsake/`, run `.venv/Scripts/python.exe scripts/m696_collect.py` once under the frozen 3,600-second process-tree cap. If collection completes, verify the manifest, panel identities, terminal games, seat balance, seed map and file hashes before the one-shot `.venv/Scripts/python.exe scripts/m696_score.py`. If any integrity/runtime/coverage gate fails, retire all reserved seeds without replacement and record an infeasible/inconclusive disposition. No strength inference, temperature refit, production/default/champion or EX-182 change.

## M696 disposition / M697 route

M696 completed with equal-profile action-likelihood gain -0.1169 nats/play (95% stratified game-cluster CI [-0.1971,-0.0317]); HASTY -0.5023, SIMMING +0.2686. Integrity/coverage passed, but two blind scorer schema corrections after collection mean the result is protocol-deviation predictive evidence, not fully confirmatory and not strength evidence. Retire 20296418-20296457; next fresh Macondo seed 20296458. Do not reuse or tune on these traces. Family streaks: Data=1 after M695 Opponent=1. **Next action:** Create the M697 three-family slate with distinct mechanisms and compare evidence, expected information value, strength potential, cost and uncertainty; include online opponent-style uncertainty as one candidate without refitting M696. See `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-17-m696-disposition-m697-slate.md`.

## M697 disposition: profile-conditioned rack belief

M697's T4/T8 joint rack/style calibration hypothesis remains untested after four local collection attempts were retired (one quota overfill, three hard-latency failures). No private labels were supplied to a predictor or opened by a scorer. Do not tune/continue on M697 rows or relax its 2,000ms cap. Exact support contraction and multi-temperature native likelihoods remain reusable research components. See M697 disposition and amendments 01-08.

**M697 disposition / M698 route (2026-11-17):** Four attempts retired: one quota overfill and three first-development-update hard-cap failures (2,999.47/2,931.77/2,965.74ms). All eight seed-frame blocks are retired; private labels remain sealed; no scoring or calibration inference. Exact support contraction and the shared multi-temperature kernel passed deterministic parity, with the latter's 120-rack fixture ratio 0.537. The predictive hypothesis remains untested; stop M697 without threshold relaxation or same-data tuning. The three-family slate selects M698 Search: audit whether current pre-endgame determinization exhibits strategy fusion on fresh legal low-bag roots against exact observation-consistent values. Preregister and freeze before seeds; do not reuse M675/M697 data. See M697 disposition and post-disposition slate.

## M698 disposition: current depth-2 information-set audit

Development source seeds 6980201-6980206 produced six frozen public roots and both SearchAgent actions, but the first exact root did not complete inside 60 seconds. No exact values were persisted; stop before heldout and retire both source frames. The depth-2 strategy-fusion hypothesis remains untested. See `M-698_disposition.md`, amendments 01-03, and the post-disposition slate.

## M699 active: exact normalized-belief DAG transposition reuse

Preregistered Search-family solver experiment tests whether exact memoization by normalized hidden-world distributions and public information state preserves per-action values while reducing expansions on a fresh public cohort. Require 6 development / 8 heldout roots, exact parity, 250k/60s/2GiB per root; no M675/M697/M698 data. Source frames 6990201-6990500 and 6991001-6991300 are registered but unused. **Next:** implement canonical full-state belief keys and cache, synthetic collision/normalization tests, then validation and complete source/native freeze. Do not invoke seeds before all gates pass. No strength/default/champion/EX-182 claim. See `M-699_normalized_belief_dag_preregistration.md` and amendment 01.

## M700 active: compute-matched broad root action support

Primary family Root candidate generation/action support (family streak 1 after M698-M699 Search=2). Preregistration compares guarded Rust depth-1 6 equity candidates x4 depth-2 trials against existing equity4_score8 12-candidate ceiling x2 trials, nominal 24 candidate-trial evaluations, on fresh NWL23 Macondo HASTY/SIMMING seed-paired seat-swap panels. Seeds 20296458-20296497 are proposed and remain unreserved. Before reservation, audit native/Python candidate pool behavior, actual simulation-count parity and differential timeouts, validate one no-seed Tier 1 smoke/configuration, and freeze source/runtime/Macondo/NWL23 inputs. No heldout or promotion data. No default/champion/EX-182 change. Preregistration and slate: i-vault-scrabble/AI_Vault/experiments/M-700_compute_matched_broad_root_support_preregistration.md, M-699_post_disposition_three_family_slate.md.

## M700 disposition / M701 active

M700 was stopped before Macondo data after broad candidate support failed a fair compute match. Equal rollout calls did not match observed wall time; fixed-eight breadth was still 3.54x slower on warmed local roots, and the proposed 6x16 control exceeded the frozen 6s cap on a separate fixture. M700 competitive hypothesis is untested. No Macondo seeds were reserved or used; proposed 20296458-20296497 retired unused; next fresh seed remains 20296458. M701 Compute-allocation diagnostic preregisters per-action rollout-cost predictability on 20 fresh local roots 7010201-7010220, not yet used. **Next:** instrument serial native per-candidate trial elapsed time, verify exact value/legality/full-count parity, then freeze before any local seed use. No defaults/champion/EX-182 changes. See i-vault-scrabble/AI_Vault/experiments/M-700_disposition.md, M-700_local_compute_feasibility.json, and M-701_per_action_rollout-cost_predictability_preregistration.md.


**M701 checkpoint (2026-11-17):** Per-action native timing implementation passed focused Tier 1 (4/4) and `cargo check`; frozen before local data (SHA-256 `8f37ff32a85789aee95e0cb953c8909d55b08257a6cf1d5de27eb32d26c1ae94`). Local seeds 7010201-7010220 reserved and not yet invoked. **Next:** run the frozen Rust collector exactly once, then adjudicate using preregistered gates. No tuning on these roots; diagnostic only.


**M701 amendment 01:** First collection call consumed seed 7010201 through a root decision, then failed while formatting candidate IDs; no cost row was saved. Retire frame 7010201-0220. Encoder fix passed retry Tier 1 (6/6) and cargo check; retry freeze SHA-256 `cfebd52328dce6422e1d44efcfbe3a2dc512b47dedda4952771ac74a4f5f648a`. Fresh seeds 7010301-0320 reserved, unused. **Next:** run frozen collector once, then adjudicate without tuning/replacements.


**M702 active:** Context-specialized symbolic rankers versus a global GP ranker; preregistered, Tier 1 8/8, feature probe passed, frozen pre-data (SHA-256 `c5cb91c8a7b5ce7950d159433575b835d059896897e68d5b4a17aaa2f616df0a`). Fresh local frames 7020201-7020260 development / 7021001-7021060 heldout reserved, unused. **Next:** run frozen collector once with Rust; record eligibility/context floor. Do not label heldout until program freeze.


**M702 disposed:** Integrity passed (51/57 positions; 10 independent oracle checks; equal 4,145,152 program-action evaluations), but contextual GP failed advancement. Global regret 1.474, contextual 2.684; delta global-minus-contextual -1.211 (95% CI [-3.158,+0.193]); large context breached harm guard. Retire seeds 7020201-7020260 and 7021001-7021060; no heldout reuse. Next selected M703 partial pooling on fresh groups; Evaluation streak becomes 2, so route the following experiment to a different family.


**M703 active:** Fixed-weight partial pooling of symbolic action ranks versus global-only and hard-context controls, fresh exact endgames. Initial Tier 1 test-expectation failure preserved; retry1 passed 10/10 and source freeze SHA-256 `1874b57043e8aeea276295321ab0d7f152ebc257f68767f6bd4035567d637a32`. Reserved local frames 7030201-7030360 development and 7031001-7031160 heldout; unused. **Next:** run frozen cohort collector once; if any 50-total / 20-per-context split floor fails, dispose without expanding. No M702 heldout reuse. After this Evaluation streak=2, route next experiment to another family.


**M703 disposed:** Fixed 0.25 rank pooling did not meet its heldout gate (+0.149 points, 95% CI [0,+0.448]); integrity passed and no context harm guard failed. Retire local frames 7030201-7030360 and 7031001-7031160. Evaluation streak=2. **Next:** M704 profile-specific behavioral models, following prior M632 signal and M696 cross-profile divergence. Audit the frozen Macondo action-model/harness paths, preregister fresh balanced HASTY/SIMMING splits, and use no Macondo seeds until source/CLI/runtime freeze is verified. Next unused seed 20296458.

**M704 active:** Data/opponent-characterization family (streak 1). Profile-conditioned two-phase action-temperature maps vs equal-profile shared map. Tier1 original FAIL (expected count 6; actual 8 tests passed) is preserved and explained by correction amendment 01; retry1 passes 8/8 with compile, EX043 CLI, and native-export checks. Freeze SHA-256 `e88f0a619740fe0c0887149ed7076045b191b0fbd4c0927a75c287fcbd51ec4c`. Reserved and validated development HASTY 20296458-20296477 / SIMMING 20296478-20296497 and conditional confirmation HASTY 20296498-20296517 / SIMMING 20296518-20296537; none used yet. **Next:** run frozen M704 development collector one-shot, then scorer after integrity. Confirmation only if support and model-separation gates pass. Predictive signal only; no strength/default/champion/EX-182 change.

**M704 disposed:** Fresh confirmation gate passed: profile-specific minus shared action likelihood +0.37708 nats/eligible play, 95% stratified game bootstrap [+0.28984,+0.46470]. HASTY +0.71744; SIMMING +0.03672 (profile interval spans zero). All stages passed replay/integrity, 10/10 seat balance, and zero rack-leak checks. Retire seeds 20296458-20296537. Initial Tier1 count mismatch and freeze-schema refusal both preserved/amended; Tier1 retry2 9/9, final pre-collection freeze `50fffff9b89164b9e562bf2ffa4302f93d8c60b6acd6cc24a96c79dfd7848b45`. No strength inference. M704 post-disposition slate selects M705 Belief family: use frozen profile maps inside rack posterior on fresh complete games; compare rack Brier to shared T4/T4 and current T6/T3. **Next:** audit M638 implementation, implement M705 scorer/collector, run Tier1/freeze, then reserve seeds. First fresh seed 20296538; unreserved.

**M705 pre-data active:** Belief family streak 1. Preregistered profile-conditioned action-likelihood rack posterior with fresh complete games and three paired arms. Tier1 initial FAIL (fixture mixed rack sizes); retry1 passed. Retry4 then found indentation failure in freeze writer; retry5 passes 9/9, compile, CLI, native and no-collection checks. All failures/amendments preserved; final freeze `3df11868e28158e6acc34b6caaf34ee395efcfd5b1ad525c11e7fd4f515b7660`. Reserved HASTY 20296538-20296577 and SIMMING 20296578-20296617, validated and unused. **Next:** run frozen full-game collector once, then produce label-blind predictions and freeze before scoring. No strength inference.
