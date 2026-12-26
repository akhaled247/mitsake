<!-- CONTEXT_HYGIENE 2026-12-26: SUPPORTING/HISTORICAL SNAPSHOT ONLY. Live authority is TASK.md + AGENTS.md + ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md + docs/research/SESSION_CHECKPOINT.md + docs/research/foundation/REMEDIATION_REGISTER.json. Stale LOOP/phase/active text below must not override current directives. -->

# Active mission: established-method integration and efficient SIMMING strength

> Live experiment route is root `TASK.md` and `ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md` (plus `AGENT_LOAD_RULES.md`). This file is a supporting operational snapshot; stale `LOOP|…` strings here do not override the current TASK. `BLOCKED_ON_RIGHTS_AND_HOST` and a stale `CLOSED` LOOP line block only the comparison that needs missing local Macondo/lexicon resources, not other valid work.

OWNER REASSERTION (2026-11-22): Stop the M869/M873 discovery route at a safe boundary; do not launch M874 or further discovery experiments. The 2026-11-19 integration-efficiency directive is restored as controlling. Preserve discovery artifacts as history. Resume pinned Macondo/Quackle/MAGPIE integration and the lower-total-thinking-time SIMMING objective. First reconcile live process/seed use, then continue from the source-to-Mitsake gap matrix. No research-family slate/rotation in this phase.






Owner redirect: 2026-11-19. Read [the integration efficiency mission](../docs/plan/mitsake-integration-efficiency-mission.md). This replaces M750 and older active routes.





LOOP|initiative=NWL23-MACONDO-ELITE|phase=ROOT_SUPPORT_COST_AUDIT|status=CLOSED|next=FRESH_FULL_GAME_MACONDO_CONFIRMATION_BLOCKED_ON_RIGHTS_AND_HOST





## Operational state





Objective: demonstrate reproducible strength superiority over pinned rung-13 Macondo SIMMING with lower per-game thinking time on identical hardware, then pass fresh confirmation and the existing promotion court. Current champion and production defaults remain unchanged. The source-to-Mitsake audit is in `docs/plan/mitsake-integration-efficiency-gap-matrix.md`.





## Completed evidence





- M752: opt-in 16-worker rollout override implemented and validated; focused tests passed; local four-root 4-vs-16 screen showed 2.02x median speedup and the same legal action on 4/4 roots. Defaults unchanged.


- M755: four fresh paired seat-swap clusters/eight games against pinned v0.13.9 SIMMING; 5?3 W/L, mean spread +35.1, 95% cluster t interval [-63.3,+133.5]. Valid whole-tree CPU and per-turn decision-wall capture; aggregate CPU ratio 0.038, decision-wall ratio 0.092. Exploratory, strength inconclusive.


- M756: 8 vs 32 uniform trials/candidate on two fresh paired clusters. Expanded-minus-baseline spread deltas +49.5 and -72.5 (mean -11.5); both arms 0?4 W/L. 32 trials cost 3.9x Mitsake CPU, with five cap hits and 147 fallback trials. No support for repeating uniform-32 unchanged.


- M757: equal-budget serial paired sequential halving vs serial uniform-8 on two fresh paired clusters. Treatment-minus-control spread deltas +24.5 and +41.5 (mean +33.0); both arms 1?3 W/L. Promising, underpowered, and serial-only. See disposition and raw artifacts.

- M758: parallel paired-allocation panel completed eight games with valid traces, initial-state matching, and CPU coverage, but failed equal-root/equal-work integrity. Dynamic `equity_score_union` control used 3,096/3,472 evaluations; treatment used 2,208/2,016 and failed closed outside exact 12-root decisions. Descriptive spread deltas +12.0/+76.5 are not allocator evidence. Seeds 20297196-97 retired; no strength inference.
- M759 completed equal-root/equal-work panel: paired-minus-uniform spread deltas +72 and -28 (mean +22), mixed two-cluster signal; integrity passed, no strength inference. Seeds 20297198-99 retired.
- M760: eight-cluster fixed-root panel passed integrity; mean spread delta +18.3, descriptive interval [-75.4,+112.0], signs 4/4. Paired CPU +8.6%, decision wall +5.3%; no strength/efficiency gain. Seeds retired.
- M761: 39/40 same-opening pairs passed equal-work integrity; paired/uniform geometric wall ratio 0.934, CPU 0.903. Opening-only diagnostic; no strength claim.
- M762: 119 phase-matched pairs passed integrity; paired/uniform wall ratios 1.017 opening, 1.050 ply 10, 1.075 ply 20; late CPU 1.157. Descriptive, sample-sensitive.
- M763: 24 late states passed repeated-order integrity; geometric wall ratio 1.030 and CPU 0.905, failing preregistered support. Single-call CPU clock coarse.
- M764: 23 late states, 368 calls per arm, integrity passed. Pooled paired/uniform wall ratio 1.102 and CPU 1.117; state geometric ratios 1.062/1.049. Wall cost in 16/23 states, CPU in 13/23, just below the strict consistency gate. Suggestive late average cost.





M753 and M754 are retired and excluded from these results. M753 had one cluster under its frozen one-shot-block rule. M754 captured Macondo helper CPU but undercounted Mitsake CPU. M755?M757 each have their own frozen artifacts; do not pool their game outcomes.





## Completed next steps

M765-M767 are complete; see their experiment dispositions. M768/M769 failed protocol and are retired. M770 stopped at helper CPU coverage failure below its required sample size; see M770 disposition. Do not repeat any retired seed block or aggregate M770 outcomes.

Seed ledger: official Macondo M755 20297188-20297191; M756 20297192-20297193; M757 20297194-20297195; M758 20297196-20297197 (invalid equal-work); M759 20297198-20297199 (integrity pass); M760 20297200-20297207 (integrity pass, retired); M768 20297208-20297239 (retired protocol failure); M769 20297240-20297271 (retired protocol failure); M770 20297272-20297303 (retired, helper CPU census failure). Local diagnostics M761 910000-910039; M762 920000-920039; M763 930000-930023; M764 940000-940023; M765 950000-950023 (retired after collector failure); M766 960000-960023 (retired, integrity pass); M767 970000-970023. M776 consumed 20297304-20297335; M780 consumed 20297392-20297419; M781 consumed/retired 20297420-20297427 (4/8 valid, no outcome analysis); M782 consumed 20297428-20297435 (8/8 valid; aggregate once; no budget selected); next fresh official seed 20297436. Retired blocks 20297336-20297391 and 20297420-20297427 remain unusable.

## M771-M776 dispositions and M777 route

M770 remains stopped below the minimum valid clusters; its outcomes were not analyzed and seeds 20297272-20297303 are retired. M771 found 450/450 fixture detection but produced no sub-10-ms lifetimes; poll CPU was 80.6% of direct handles. M772 fixture parity passed, but 303.25 CPU seconds breached its 30-second cap and the runner omitted enforcement; resource-invalid. M773 stopped at the first multi-thread output mismatch (same exit, different move/stdout); direct times valid. M774 then passed repeatability and traced/untraced parity for two synthetic single-thread openings. Its Python busy-loop used only 0.046875 CPU seconds over 10.019 seconds, so CPU watchdog and later timeout controls were not validated. No official seeds or strength results; champion/defaults unchanged.

M775 and M776 are complete. M776's 32-cluster confirmation passed telemetry integrity, failed the strength gate (-23.80 points/game, 95% CI [-49.59,+1.99], 23-0-41 W/D/L), and passed raw and telemetry-adjusted decision-wall efficiency (geometric ratios 0.03433/0.03435). Mitsake used only 0.01223 of Macondo's geometric process CPU. This is evidence against the measured M752 configuration at its observed budget, not a compute-matched strength comparison. Retire seeds 20297304-20297335; next seed 20297336. No promotion/default change.

M777 stopped before comparative evaluation because the parallel engine did not retain root returns for `empirical_win_prob`; seeds 20297336-20297363 are retired. M778 added restricted return recording and passed fixed-vector/native integration checks. M779 then passed its 177-entry source freeze and exact native-loader smoke, but its collector child exited code 2 before creating cluster artifacts. The frozen collector did not persist captured stderr/stdout, so cause is unknown. Retire 20297364-20297391, with no retry, panel, outcome, aggregate, or strength inference. Next build a diagnostic collector that always writes startup stderr/stdout and command/cwd/environment digests, and a seedless preflight that validates runner argv, required assets, seed reservation, and native module selection. Only then preregister a new strength panel with fresh seed 20297392. Keep M752/defaults unchanged. See M777-M779 dispositions and M779 startup checkpoint.

## M780-M782 closed; M783 source audit and preregistration next

M780 completed 28/28 valid clusters (112 games); aggregate was run exactly once. Paired delta +5.41, 95% CI [-18.67,+29.49] (inconclusive; +8 advancement gate failed). Absolute treatment strength gate failed: mean -20.64, CI [-43.87,+2.59], W/D/L 17-0-39. Wall ratios vs Macondo passed at 0.03199 raw / 0.03201 adjusted, but CPU ratio 0.01131 shows compute was not matched. No confirmation or promotion. Seeds 20297392-20297419 consumed. See M780 disposition and collection-closed checkpoint.

M781 stopped at the first integrity failure: 4/8 clusters passed; seed 20297424's budget32 arm hit its 900s watchdog and had no panel. Seeds 20297425-20297427 were not invoked; the full M781 block is retired. Four valid clusters are below the n>=7 gate; no aggregate or outcome analysis. Session 15414 exited 1. See M781 disposition and resource-stop checkpoint.

M782 then completed a fresh 8-vs-16 M752 trial-budget development screen: 8/8 valid clusters, 32 games, no cap hits/fallbacks. Paired 16-minus-8 mean spread gain +5.8125, t95 [-51.5870,+63.2120], below +8 and inconclusive. Absolute 16-trial mean -19.9375 (t95 [-68.3708,+28.4958], W/D/L 4-0-12); 8-trial mean -25.75 (t95 [-62.2406,+10.7406], W/D/L 7-0-9); neither met the absolute-strength gate. Wall ratios passed (0.02660 and 0.04293) but CPU was highly unequal. One-shot aggregate exists; do not rerun. Seeds 20297428-20297435 are consumed. Next fresh seed 20297436. M783 route: inspect pinned Macondo RangeFinder and Mitsake's current posterior code, then preregister a fresh full-rack posterior predictive diagnostic distinct from M739 and M629. No champion/default change. See `AI_Vault/experiments/M-782_disposition.md` and checkpoint `AI_Vault/session_checkpoints/2026-11-20-M782-budget-screen-closed.md`.

## M783 route audit; M784 reprioritization active

The proposed fresh RangeFinder predictive-only diagnostic was closed before preregistration because the pinned mechanism had already been tested on history-backed states in M539-M553, including an independent replication, compute sensitivity, run instability, and two tactical-value checks. The follow-up would repeat a known mechanism without addressing its unresolved decision-value and cost failures. No seeds/code were used; next seed remains 20297436. Re-rank current source-to-Mitsake integrations against the owner directive and archived results before choosing the next experiment. See `AI_Vault/experiments/M-783_rangefinder_route_audit.md`.

## M784 closed; M785 active

M784 reranked established integration paths using M782 and earlier pinned-source/experiment evidence. M785 preregisters cross-decision time transfer under a fixed game-level ceiling, with a cap-derived treatment horizon up to 128 trials. Opt-in implementation exists; a miniature-lexicon two-position pilot showed 512 completed treatment trials on the later four-root fixture versus 256 in fixed control, with no deadline overrun. Focused Python/native tests passed; Rust passed 96 tests with one existing long test filtered. Next complete the representative fixture and panel-diagnostics checks before source freeze and seed reservation. No production-default or champion change.


## M785 stopped; M786 replication active

M785 failed at startup before any competitive game: the config guard contradicted the registered cooperative movegen setting. No outcomes; retire 20297436-20297440. The guard fix passes focused regression coverage. M786 retains the same hypothesis, arms, and screen gates on fresh seeds 20297441-20297445. Finalize the M786 source freeze, run exact zero-game constructor and CLI preflight, and collect only if it passes. No promotion/default changes. See `ai-vault-scrabble/AI_Vault/experiments/M-785_integrity_disposition.md` and `M-786_game_time_bank_preregistration.md`.


## M786 stopped; M787 replication active

M786 passed config preflight but both first-cluster arms reached the 900s arm watchdog before completing two games. No outcomes; retire 20297441-20297445. M787 retains the same treatment and criteria, using fresh 20297446-20297450 and 1800s arm / 3700s cluster watchdogs from observed helper throughput, with the total cap still eight hours. Freeze and pass exact preflight before collection.


## M787 stopped; M788 replication active

M787's control panel completed, but the collector read nested bank diagnostics at the wrong JSON level and falsely failed integrity; treatment stopped after that failure. No valid pair, retire 20297446-20297450. M788 fixes this path, stops immediately after an invalid arm, and measures actual Mitsake decision wall from per-game decision timing. Same experiment gates, fresh 20297451-20297455. Validate parser against preserved panel, freeze, preflight, then collect.


## M788 stopped; M789 replication active

M788's first arm hit its 1800s watchdog before finishing the panel; corrected stop logic prevented launching treatment. Retire 20297451-20297455, no outcomes. M789 keeps the same hypothesis/gates and corrected parser/decision-wall analysis; fresh 20297456-20297460, 2700s/arm, 5500s/cluster, 8h total. Freeze and exact preflight next.


## M794 current execution

The M793 adaptive parallel late-depth implementation passed correctness and seedless feasibility gates. M794 tests this treatment against frozen M752 depth two on eight reserved fresh clusters, with 16 workers per engine, seat swaps, integrity/resource checks, and preregistered strength/time gates. Freeze and exact-command zero-game preflight passed. Start `mitsake/scripts/m794_run_all.py --execute`; do not inspect outcomes until collection closes. Existing champion/defaults remain unchanged.

## M794 closed; M795 resource stop; research goal paused

M794 completed 8/8 paired clusters and did not select adaptive depth four. M795 then passed six-ply correctness and seedless feasibility but stopped at its first competitive cluster when the adaptive arm hit the registered watchdog before a complete panel. Retire seeds 20297469-20297476; no outcome analysis or aggregate. The recorded watchdog/elapsed-time mismatch needs diagnosis before any further match run. Next fresh official seed: 20297477. Champion/defaults unchanged. See `experiments/M-794_disposition.md`, `experiments/M-795_disposition.md`, and checkpoint `session_checkpoints/2026-11-21-M795-resource-stop-paused.md`.


## M795 stopped; historical state superseded by M796

M795 six-ply fixed-world correctness and the 12-position seedless feasibility pilot passed; release build and all 110 depth-rollout tests passed. The 29-input source freeze and exact zero-game preflight passed. Fresh seeds 20297469-20297476 were reserved. Seed 20297469 control passed integrity, but its adaptive six-ply arm hit the registered watchdog before producing a complete panel. The first-failure rule retired the full block; no outcome analysis or aggregate was run. This is an operational/resource failure, not strategic falsification. The recorded adaptive and cluster elapsed times (9,898s / 10,121s) were subsequently diagnosed as Modern Standby after a lid event; see `experiments/M-795_watchdog_diagnosis.md`. Champion/defaults unchanged. See `experiments/M-795_disposition.md` and `session_checkpoints/2026-11-21-M795-resource-stop-paused.md`.

## M796 stopped; active continuation

M796's first integrity failure occurred in control arm seed 20297478 after Windows Modern Standby triggered by explicit Power Button events. Seed 20297477 is the only integrity-valid cluster; the full reservation 20297477-20297484 is retired. No outcomes were examined and no aggregate exists. The execution-state guard was accepted/restored and AC was online; it cannot override explicit power-button actions. Do not launch another match on this host until a suitable execution environment is established. Continue independent research; next fresh official seed is 20297485. Champion/defaults unchanged. See `AI_Vault/experiments/M-796_disposition.md` and `AI_Vault/session_checkpoints/2026-11-21-M796-power-button-stop.md`.

## M803 closed; rerank structural routes next

M802 common-horizon round-robin passed exact parity/interruption checks and completed common depth one on 5/8 fresh states, below its 6/8 gate. M803 combined it with exact multiplicity grouping; parity passed, but treatment completed depth one on 4/8 (equal to control) and had no 25% mass lifts. Close the tested PEG efficiency packages at this budget, preserve opt-in code, and do not promote, tune, or rerun these seeds. Next rerank owner-directed integration gaps and current capabilities against M800-M803, then choose a different structural family with a falsifiable local oracle. Competitive host unresolved; official seed 20297485 unreserved; champion/defaults unchanged. See M803 disposition/checkpoint.

## M808 historical status; superseded by M809

M804 stopped before search because of a rack-order diagnostic bug; M805's bounded exact solver proved full completion on 1/8 states under six seconds and its feasibility gate failed. M806 stopped on a native API tuple mismatch before treatment results were recorded. M807 then passed its local feasibility gate: common-horizon greedy-leaf bagless search completed depth six on 8/8 positions (7-14 combined rack tiles), with 146-4,645 ms total decision wall. It disagreed with default on 6/8, without an independent oracle, so this is not strength evidence. M808 integrated the route behind a strict default-off config guard; release extension build, six focused Python tests, and focused Rust parity/interruption test passed. No competitive panel or official seed was used. M808 initially omitted pass as a root action; M809 added and verified pass handling. Exchange is inapplicable: the engine requires at least seven bag tiles to exchange. M794 remains the latest valid competitive screen and missed advancement; M795/M796 have no strategic inference after Modern Standby. Resolve the execution host before a competitive panel; then preregister the fresh screen on official seed 20297485. Champion/defaults unchanged. See `AI_Vault/experiments/M-804_disposition.md` through `M-808_disposition.md` and checkpoint `AI_Vault/session_checkpoints/2026-11-22-M808-integration-closed.md`.

## M809 closed; active continuation

M809 resolved the M808 bagless root action-space omission: pass is encoded by the unique empty/non-horizontal key, validated/applied as a normal native action, retained through broad-screen pruning, and mapped back by the Python bridge. Rust shared-root versus independent-candidate parity/interruption passed with pass included; release extension build and seven focused Python tests passed, including native-selected pass and legal-play zero-depth fallback. This is correctness only; there is no strength evidence, no official seed or Macondo match, and exchange is inapplicable with an empty bag (the engine requires at least seven tiles to exchange). Candidate remains default-off. M794 is the latest valid competitive screen and missed advancement; M795/M796 have no strategic inference after Modern Standby. Resolve the host, then preregister a fresh equal-compute screen against pinned M794 using official seed 20297485, still unreserved. See M809 disposition/checkpoint.

## M810 closed; active continuation

M810 found and fixed a reachability gap: the M808/M809 candidate had no option in the authoritative EX-043 panel. `--search-bagless-horizon-endgame` now defaults off, flows from panel through `play_search_vs_macondo` and `_search_agent` into the existing strict SearchAgent guard, and is recorded in panel JSON. Six focused panel/match tests and seven M808/M809 tests passed. The panel integration used a mocked game function; zero Macondo calls, matches, and seed use. Defaults/champion unchanged.

Host reconnaissance: Colab auth/session diagnosis passed; a requested-T4 smoke observed one Tesla T4 assignment and confirmed cleanup. No project source or lexicon was uploaded. Before using Colab for competitive evaluation, establish the Linux build/helper telemetry path and confirm the project's NWL23 rights cover ephemeral cloud processing. Do not reserve or invoke official seed 20297485 until both gates pass. M794 remains the latest valid competitive result and missed advancement; M795/M796 have no strategic inference. See M810 disposition and checkpoint.


M811 established T4 Python/Rust build viability and EX-043 option availability, but helper compilation failed against public Macondo because the helper requires context-bound diagnostic APIs. Go module resolution also fetched the excluded Macondo data tree; cleanup was confirmed. No NWL23 files, matches, or seeds were used. Next preregister a source-only Macondo package with a strict file hash allowlist and network-fetch prohibition, or resolve cloud-use rights. M794 remains latest valid competitive screen; seed 20297485 unreserved, champion/defaults unchanged.


M812 passed the Linux source-build gate for the context-bound helper using 211 hash-verified Macondo Go source files and no Macondo data/model/lexicon assets. Go 1.27.2 resolved the local source replacement and compiled on T4; cleanup confirmed. M811's separate implicit data fetch is recorded as a protocol failure. Next resolve NWL23 cloud-use rights and finish asset-free runtime/telemetry preflight before any seed or game.


M813 passed synthetic POSIX and Windows helper telemetry gates: wait4 child CPU matched /usr/bin/time, concurrent child limits were isolated, watchdog/timeout cleanup and output hashes passed, and the Windows path remained functional. No Macondo game, lexicon, match, or seed. The next gate is existing NASPA/NWL23 license scope for ephemeral Colab processing; continue asset-free runtime checks while unresolved.


2026-11-22 update: EX-283 stopped before outcomes on its actual-root-work gate (ratio 1.09917); EX-284 completed a fresh 24-state local screen with root-work and CPU gates passing but action agreement 11/24 treatment vs 12/24 control (cluster 95% CI [-16.67,+8.33] points). Both local seed ranges are retired. No component promoted. Current route: re-rank established integrations; assess a materially different adaptive allocator for wider root support, with exact work/fallback accounting before any fresh reference screen. Preserve full-match restrictions M796/M815. See `ai-vault-scrabble/AI_Vault/experiments/EX-283_disposition.md`, `EX-284_disposition.md`, and checkpoint `session_checkpoints/2026-11-22-EX283-EX284-root-support-close.md`.

2026-11-22 update: EX-285's exact schedule/correctness passed, but under the shared 6s cap the wide adaptive arm completed 3,562/5,376 expected root slots, used 0.585x CPU, and agreed with Macondo on 10/20 vs 9/20 (95% cluster interval [0,+15] points). No advancement; labels retired. EX-286 is preregistered on fresh labels to test whether a 12s treatment cap completes the same width24x8 schedule at matched actual root work and CPU against 12x16/6s control. Begin only after the seedless preflight and synthetic fixture pass. See `EX-285_disposition.md` and `EX-286_wide_root_halving_completed_work_preregistration.md`.
## 2026-11-22 route update after EX-286

EX-283/284/285/286 close the current support-width and adaptive-halving comparisons; outcomes and limitations are recorded in the integration gap matrix and EX dispositions. Do not reuse their positions or labels. Current next action is to rerank established Macondo/Quackle/MAGPIE integration gaps rather than continue the same root allocator variants. Full competitive comparison remains held until the M796 suspend failure is mitigated and M815 NWL23 processing scope is resolved. No official seeds are authorized by this note.

## 2026-11-23 EX-256 source/runtime update

EX-256 found an asset-free opportunity to update movegen anchor/lane contexts after placements by delta instead of full reconstruction. Mechanism and move-output parity passed; context-only ratio 0.1150. This is not an end-to-end or strength result. Next integrate only behind an opt-in depth-2 switch and test complete synthetic decisions; keep competitive host/rights restrictions and champion/defaults unchanged. See i-vault-scrabble/AI_Vault/experiments/EX-256_incremental_movegen_context_disposition.md.

## 2026-11-24 EX-257 integration disposition

The serial depth-2 eager child-context pre-prime preserved max-score/count output and cache accounting, but failed its registered complete synthetic reply-work speed gate: treatment/control geometric mean 1.0150 versus <=0.90. Remove eager pre-priming from search; retain EX-256 delta derivation only in test code. Do not rerun or tune this mechanism. The source-to-engine gap matrix and recent dispositions identify no further asset-free candidate with an unclosed, evidence-supported task. The next strength-bearing action remains a fresh late selective-depth comparison, contingent on resolving both the M796 suspend failure with a suitable host and M815 NWL23 processing rights. The NASPA draft is ready but unsent without an email connector. Keep champion/defaults/official seed ledger unchanged. See EX-257 disposition and the 2026-11-24 close checkpoint.
