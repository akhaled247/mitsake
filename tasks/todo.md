# Active mission: established-method integration and efficient SIMMING strength

## 2026-11-26 ROOT_SUPPORT_COST_AUDIT closeout

The current root-work audit and best-supported local integration are complete. EX-283â€“286 root-support comparisons are closed with no allocator promotion. The KLV2 bridge cache and duplicate-ensure removal remain the supported implementation; the <=7 tile stack mapping remains a parity-verified allocation reduction, but the new five-replay same-process decision profile found no speedup (vector 12.7532s, stack 12.8077s median; four of five paired totals within about 2% of parity, stack slower in three). Focused NWL23/KLV2 release suite passed 18/18; extension restored without diagnostic feature. No match/process is active and no seed was used. Official seed 20297485 remains unreserved. **Next deliverable:** maintain the frozen implementation and promotion safeguards; resume local work only for a concrete source-backed correctness or integration gap. Official comparison remains gated on rights and reliable hosting. See `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md`.

Bounded follow-up source audit checked that next low-bag candidate against pinned Macondo v0.13.9. The unseen<=7/endgame and unseen==8/pre-endgame dispatch is explicit in `ai/bot/elite.go`; Mitsake already has the one-bag PEG1 mechanism behind EX-246 restrictions. Its registered screen was crushed and produced zero continuation worlds on the only eligible decision, so do not repeat it or convert the dispatch threshold into a production default. The gap matrix now marks this route screened/rejected. This audit used source only and no NWL23, match, or game seed. Continue only on a distinct supported source/correctness target; otherwise preserve state until rights/host gates permit a fresh, preregistered confirmation.

2026-11-26 KLV2 concurrency correctness: serialized the native KLV2 signature-check/load/install sequence with a Python lock after identifying duplicate native initialization risk on simultaneous first use. New asset-free eight-thread regression passed (one install); focused NWL23/KLV2 suite passed 19/19. Seven alternating 5,000-cache-hit trials measured 1.4751s locked vs 1.4861s no-op context (ratio 0.993), with no measurable cache-hit penalty. This hardens initialization correctness without altering search or defaults. See `ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md`.

Full-call-path follow-up found the native bridge repeated a lexicon-asset check before ensure. Removed that extra probe; focused suite now passes 20/20. A synthetic warm-cache bridge profile measured 1.788s for the previous two-probe synchronization vs 0.906s for the single-probe path (7 alternating Ã— 3,000 calls; ratio 0.507). This is local bridge overhead only, not full decision/game time. No defaults or search policy changed.

Python scoring follow-up removed the matching duplicate lookup from `evaluate.equity`: a single KLV2 leave result now determines both static leave value and the KLV2 exposure rule. The fallback path remains unchanged. Synthetic regression verifies expected equity and one stat; focused suite passes 22/22 and broader agent/decision-trace/KLV2 suite passes 33/33. The isolated 7Ã—3,000-call median was 1.817s old vs 0.930s new (ratio 0.512); no full-decision/game claim. Full detail in the 2026-11-26 audit checkpoint.

Decision-level follow-up: all 45 public M794 predecision states, synthetic racks. Python SearchAgent (3 paired replays): prior/current totals 53.708/52.472s, ratio 0.977; Rust bridge sync (9 paired replays): 2.694/2.664s, ratio 0.989 (paired ratio median 0.994). Both had exact action/work parity. Local KLV2 read in place. These are trajectory proxies, not full-game time or strength evidence. See checkpoint and profile JSONs.
OWNER REASSERTION (2026-11-22): Stop M869/M873 discovery; do not launch M874 or any further discovery experiment. The 2026-11-19 integration-efficiency directive controls. Discovery artifacts remain historical evidence. Continue pinned Macondo/Quackle/MAGPIE integration toward competitive strength with lower total thinking time. Research-family rotation is suspended.

LOOP|initiative=NWL23-MACONDO-ELITE|phase=LOCAL_INTEGRATION_CONTINUATION|status=ACTIVE|next=CONTINUE_LOCAL_ONLY_ON_CONCRETE_SUPPORTED_TARGET
OWNER UPDATE (2026-11-25): NASPA outreach is canceled and authorization withdrawn. The unsent draft has been deleted. Do not contact NASPA or wait for a rights response. Work with existing local assets within their current authorized scope. Do not transfer NWL23 to cloud or assume expanded rights. Defer long-match confirmation while this host is unreliable. Rerank closed routes against the source-to-engine gap matrix and continue local implementation/correctness/profiling where a concrete supported target exists. Do not resume open-ended discovery or change champion/defaults.
Process reconciliation found no live Scrabble/Macondo/Quackle experiment process. M871 reused retired labels and its output remains quarantined. M872/M873 used no game seeds; M873 stopped at Tier 1. M825's correction passed its frozen focused Rust regression 1/1. EX-283-286 root-support work is reconciled and closed, and all associated local labels are retired. The source-to-engine gap matrix records that tested root-width/halving variants do not support promotion. The next local action is to audit remaining matrix candidates against current code and completed dispositions, then implement only a concrete unclosed integration with existing local assets and focused correctness coverage. Full-match confirmation remains deferred due to host reliability. No champion/default change.
OWNER UPDATE (2026-11-25 continuation): ROOT_SUPPORT_COST_AUDIT and the remaining move-generation candidate audit are closed. EX-283â€“286 do not support a root allocator change: EX-283 stopped on expected-work mismatch, EX-284's wider support did not improve selected-action agreement at matched work/CPU, and EX-285/286 failed realized-work matching. The repository-root ignored Macondo v0.13.8 cache contains the local NWL23 KLV2 table; the earlier missing-asset statement incorrectly checked `mitsake/.tools` and has been corrected in the matrix/checkpoint. Added `MITSAKE_NWL23_KLV2_PATH`, cached repeated native KLV2 initialization by path/size/mtime plus native-loaded state, and removed a redundant path/stat lookup on every native cache hit. SearchAgent retains its pre-budget trie ensure for deadline accounting and passes `trie_ensured=True` to prevent the bridge duplicate. The focused release-extension suite passes 18/18, including same-path/same-size mtime invalidation. The local hot-path microbenchmark (prior two-lookup flow vs current; 1,000 ensures x 5 alternating trials) measured 877.8ms vs 461.0ms (ratio 0.525). Across 45 public predecision states from one M794 control trace, synthetic-rack trajectory timing was 3.491s forced reinitialization versus 2.870s cached reuse (ratio 0.822); all selected moves matched and 135 installs fell to zero. These are local timing proxies only, not actual game-total or strength proof. The trace reader uses predecision public fields only; no M821 positions or game seeds were used. Next deliverable: continue local-only from a concrete source-backed correctness, profiling, or integration target; keep official match confirmation deferred pending host and rights resolution. Do not transfer local assets, change defaults, or resume open-ended discovery.
OWNER UPDATE (2026-11-25 continuation): ROOT_SUPPORT_COST_AUDIT and the remaining move-generation candidate audit are closed. EX-283â€“286 do not support a root allocator change: EX-283 stopped on expected-work mismatch, EX-284's wider support did not improve selected-action agreement at matched work/CPU, and EX-285/286 failed realized-work matching. The repository-root ignored Macondo v0.13.8 cache contains the local NWL23 KLV2 table; the earlier missing-asset statement incorrectly checked `mitsake/.tools` and has been corrected in the matrix/checkpoint. Added `MITSAKE_NWL23_KLV2_PATH`, cached repeated native KLV2 initialization by path/size/mtime plus native-loaded state, removed a redundant path/stat lookup on every native cache hit, and replaced two per-leave temporary vectors with stack mapping for <=7-tile racks plus a long-rack fallback. SearchAgent retains its pre-budget trie ensure for deadline accounting and passes `trie_ensured=True` to prevent the bridge duplicate. The focused release-extension suite passes 18/18, including same-path/same-size mtime invalidation. The local hot-path microbenchmark (prior two-lookup flow vs current; 1,000 ensures x 5 alternating trials) measured 877.8ms vs 461.0ms (ratio 0.525). Across 45 public predecision states from one M794 control trace, synthetic-rack trajectory timing on the latest run was 2.843s forced reinitialization versus 2.365s cached reuse (ratio 0.832), with action parity; the previous run was 3.491s/2.870s (0.822), so the cross-run timing shift does not isolate the stack-allocation gain. A bounded Mutex-vs-RwLock screen found no parallel speed improvement; the exclusive lock was retained. These are local timing proxies only, not actual game-total or strength proof. The trace reader uses predecision public fields only; no M821 positions or game seeds were used. Next deliverable: continue local-only from a concrete source-backed correctness, profiling, or integration target; keep official match confirmation deferred pending host and rights resolution. Do not transfer local assets, change defaults, or resume open-ended discovery.

The `docs/spec/RESEARCH-DIVERSITY-POLICY.md` remains useful historical policy, but its family rotation is suspended by the current integration directive. All existing correctness, provenance, seed, resource, and promotion constraints remain active.
KLV2 stack-lookup follow-up (2026-11-25): same-process release microbenchmark against the local NWL23 table measured 9.56 ms vector vs 2.24 ms stack over 50,000 lookups per trial, eight synthetic racks and nine alternating trials (4.28x). The table was read in place and stayed local. This is conversion-plus-lookup evidence, not full-decision time or strength evidence; see the integration matrix and local-integration checkpoint.
M869 stopped at INITIAL_ARCHIVE_EMPTY. M871 is closed INVALID_PROTOCOL_SEED_BINDING: its frozen runner reused retired 8711001-8711160 instead of amended 8712001-8712160; quarantine output and retire both ranges. M872's seedless guard passed 8/8. M873 Tier 1 arithmetic passed 12/12 but had no Scrabble transfer. The owner reassertion stops discovery at this boundary; these artifacts are retained as history. No strength or champion change.





## Operational state





Objective: demonstrate reproducible strength superiority over pinned rung-13 Macondo SIMMING with lower per-game thinking time on identical hardware, then pass fresh confirmation and the existing promotion court. Current champion and production defaults remain unchanged. The source-to-Mitsake audit is in `docs/plan/mitsake-integration-efficiency-gap-matrix.md`.





## Completed evidence





- M752: opt-in 16-worker rollout override implemented and validated; focused tests passed; local four-root 4-vs-16 screen showed 2.02x median speedup and the same legal action on 4/4 roots. Defaults unchanged.


- M755: four fresh paired seat-swap clusters/eight games against pinned v0.13.9 SIMMING; 5?3 W/L, mean spread +35.1, 95% cluster t interval [-63.3,+133.5]. Valid whole-tree CPU and per-turn decision-wall capture; aggregate CPU ratio 0.038, decision-wall ratio 0.092. Exploratory, strength inconclusive.


- M756: 8 vs 32 uniform trials/candidate on two fresh paired clusters. Expanded-minus-baseline spread deltas +49.5 and -72.5 (mean -11.5); both arms 0?4 W/L. 32 trials cost 3.9x Mitsake CPU, with five cap hits and 147 fallback trials. No support for repeating uniform-32 unchanged.


- M757: equal-budget serial paired sequential halving vs serial uniform-8 on two fresh paired clusters. Treatment-minus-control spread deltas +24.5 and +41.5 (mean +33.0); both arms 1?3 W/L. Promising, underpowered, and serial-only. See disposition and raw artifacts.

- M758: parallel paired-allocation panel completed eight games with valid traces, initial-state matching, and CPU coverage, but failed equal-root/equal-work integrity. Dynamic `equity_score_union` control used 3,096/3,472 evaluations; treatment used 2,208/2,016 and failed closed outside exact 12-root decisions. Descriptive spread deltas +12.0/+76.5 are not allocator evidence. Seeds 20297196-97 retired; no strength inference.
- M759 completed: equal-root/equal-work integrity passed on all four arm-seed cells. Paired-minus-uniform mean-spread deltas were +72 and -28 (descriptive mean +22); both arms W/L 1-3. Decision wall tied overall; two clusters are mixed and underpowered. No strength/efficiency claim, promotion, or default change. Seeds 20297198-99 retired.
- M760: eight-cluster fixed-root replication, integrity PASS; mean spread delta +18.3, descriptive 95% interval [-75.4,+112.0], four positive/four negative. Paired CPU +8.6%, decision wall +5.3%; no strength/efficiency gain. Seeds retired.



- M761: 39/40 same-opening pairs passed equal-root/equal-work integrity. Paired/uniform geometric wall ratio 0.934, CPU 0.903; faster in 24/39. Opening-only mechanism diagnostic; no strength claim.
- M762: 119 phase-matched pairs passed integrity; paired/uniform geometric wall ratios 1.017 opening, 1.050 ply 10, 1.075 ply 20; late CPU 1.157. Descriptive only; M761 opening result did not replicate.



- M763: 24/24 late states and repeated order blocks passed integrity. Paired cost was not consistent across states; state-level geometric ratios 1.030 wall and 0.905 CPU, failing the preregistered support rule. Per-call CPU clock was coarse.
- M764: 23 late states, 368 calls per arm, all integrity checks passed. Pooled paired/uniform wall ratio 1.102 and CPU 1.117; state geometric ratios 1.062/1.049. Wall cost in 16/23 states, CPU in 13/23, narrowly missing the strict 60% rule. Suggestive average late cost.

M753 and M754 are retired and excluded from these results. M753 had one cluster under its frozen one-shot-block rule. M754 captured Macondo helper CPU but undercounted Mitsake CPU. M755?M757 each have their own frozen artifacts; do not pool their game outcomes.





## Completed next steps

M765-M767 are complete; see their experiment dispositions. M768/M769 failed protocol and are retired. M770 stopped at helper CPU coverage failure below its required sample size; see M770 disposition. Do not repeat any retired seed block or aggregate M770 outcomes.

Seed ledger: official Macondo M755 20297188-20297191; M756 20297192-20297193; M757 20297194-20297195; M758 20297196-20297197 (invalid equal-work); M759 20297198-20297199 (integrity pass); M760 20297200-20297207 (integrity pass, retired); M768 20297208-20297239 (retired protocol failure); M769 20297240-20297271 (retired protocol failure); M770 20297272-20297303 (retired, helper CPU census failure). Local diagnostics M761 910000-910039; M762 920000-920039; M763 930000-930023; M764 940000-940023; M765 950000-950023 (retired after collector failure); M766 960000-960023 (retired, integrity pass); M767 970000-970023. M776 consumed 20297304-20297335; M780 consumed 20297392-20297419; M781 consumed/retired 20297420-20297427 (4/8 valid, no outcome analysis); M782 consumed 20297428-20297435 (8/8 valid, aggregate once, no budget selected); retired blocks 20297336-20297391 and 20297420-20297427 unavailable; next fresh official Macondo seed 20297436.

## M770 disposition

M767 persistent workers missed the practical efficiency gate. M768/M769 were retired for protocol failures. M770 stopped at its frozen Macondo helper CPU coverage gate: seed 20297298 had 23 traced calls but only 22 helper processes observed. The first 26 clusters passed integrity, below the required minimum of 28; five later seeds were not invoked. Retire the full seed block 20297272-20297303. Do not analyze its outcome data; no M770 strength result exists and champion/defaults remain unchanged.

## M777 stopped; M778 feasibility passed; M779 registered

M776 completed all 32/32 fresh clusters with valid direct helper telemetry and unchanged frozen sources. The one-shot aggregate found Mitsake mean spread -23.80 points/game (95% CI [-49.59,+1.99]), 23-0-41 W/D/L; strength gate failed. Raw and observer-adjusted decision-wall efficiency passed at geometric ratios 0.03433 and 0.03435. Process CPU geometric ratio was 0.01223 (about 40.64s Mitsake vs 3575.62s Macondo per cluster), showing equal worker counts were not compute matched. No strength superiority or promotion claim. Seeds 20297304-20297335 are consumed; next fresh official seed 20297336. See `AI_Vault/experiments/M-776_disposition.md` and `M-776_aggregate.json`.

M777 stopped at the first integrity failure after seed 20297336: the spread control completed, but the treatment was rejected before a panel because both Python and Rust require spread utility when parallel rollouts are enabled. Retire seeds 20297336-20297363; do not aggregate or inspect the single control's outcomes. This is an experiment-configuration failure and says nothing about the objective's strength. See `AI_Vault/experiments/M-777_disposition.md` and checkpoint `session_checkpoints/2026-11-20-M777-config-stop.md`.

M778 passed the seedless feasibility gate: parallel legacy-fixed search records completed raw returns and reuses the existing W/D/L selector; focused native/Python checks passed, and unsupported settings remain rejected. M779's corrected 177-hash freeze and native-loader smoke passed, but the collector dispatched 20297364 and the child exited 2 before artifact/panel creation. Its stderr was not persisted, leaving startup cause unknown. The registered first-failure rule retires 20297364-20297391; do not retry or aggregate. Next create a new collector that preserves startup stdout/stderr and exact command/environment provenance, plus a seedless preflight of argv/cwd/assets/reservation/native-module before a fresh strength panel. Next fresh official seed: 20297392. Champion/defaults unchanged. See M777-M779 dispositions and checkpoint `session_checkpoints/2026-11-20-M779-startup-stop.md`.

## M781 and M782 closed; M783 route audit closed; active: M784 integration-gap reprioritization

M780 is closed: 28/28 paired clusters valid, aggregate run once. Empirical W/D/L versus spread ranking had paired delta +5.41 (95% CI [-18.67,+29.49]); absolute treatment mean -20.64 (95% CI [-43.87,+2.59], 17-0-39). Strength gates failed; wall advantage vs Macondo remained large but CPU ratio 0.01131 means unequal compute. No confirmation or promotion. Seeds 20297392-20297419 are consumed; next fresh official seed 20297420. See `ai-vault-scrabble/AI_Vault/experiments/M-780_disposition.md` and checkpoint `.../2026-11-20-M780-collection-closed.md`.

M781 stopped at its first frozen integrity failure: seed 20297424's budget32 arm hit the 900s arm watchdog at 900.080s and had no panel; its budget8/16 arms passed, but its cluster is invalid. Seeds 20297420-20297423 passed; four valid clusters are below the registered minimum seven. No aggregate or outcome analysis; do not run the aggregator or reuse any M781 seed. Seeds 20297425-20297427 were uninvoked and are retired. Collector session 15414 exited 1; next fresh seed 20297428. See `ai-vault-scrabble/AI_Vault/experiments/M-781_disposition.md` and `.../session_checkpoints/2026-11-20-M781-resource-stop.md`.

M782 completed its fresh 8-vs-16 M752 screen with 8/8 valid clusters (32 games). The 16-minus-8 mean spread gain was +5.8125, t95 [-51.5870,+63.2120], below the +8 gate and inconclusive. Absolute 16-trial spread was -19.9375 (t95 [-68.3708,+28.4958], W/D/L 4-0-12); the 8-trial mean was -25.75 (t95 [-62.2406,+10.7406], W/D/L 7-0-9). Neither budget met absolute strength. Both decision-wall gates passed, but CPU was highly unequal. The aggregate was run once; do not rerun. M782 seeds 20297428-20297435 are consumed. See `ai-vault-scrabble/AI_Vault/experiments/M-782_disposition.md` and `.../session_checkpoints/2026-11-20-M782-budget-screen-closed.md`.

M783 route audit is closed before preregistration; M784 is active. Re-rank remaining established-method integration gaps against the current owner directive, implementation state, and archived evidence. No M783 seeds were reserved; next official seed remains 20297436.

## M783 route audit; active M784

M783 was closed before preregistration after source and archive review found that M539-M553 already exercised pinned Macondo RangeFinder predictive lift, compute sensitivity, repeat stability, and downstream tactical value. The proposed fresh predictive-only screen would not address its known cost/value failures. This is a route no-go, not a new inference falsification. No code or seed reservation; 20297436 remains unused. Next: re-rank remaining established-method integration gaps against the current owner directive, source matrix, implementation state, and archived results; select a materially distinct mechanism with a bounded correctness and competitive evaluation path. Champion/defaults unchanged. See `ai-vault-scrabble/AI_Vault/experiments/M-783_rangefinder_route_audit.md`.

## M784 closed; M785 preregistered and active

M784 audited prior evidence and implementation state; unchanged repeats were closed. M785's game-level time-bank transfer and 64-to-128 cap-derived trial horizon are implemented opt-in. Two distinct miniature-lexicon fixtures verified extra completed trials against fixed control; this is mechanism evidence, not strength. Focused Python/native tests passed; Rust passed 96 tests with one pre-existing long test filtered after setting `PYTHONHOME`. Still required: complete representative fixture and panel-diagnostics checks, source-freeze the implementation, then reserve fresh seeds. No strength data yet; 20297436 remains fresh. Champion/defaults unchanged. See `ai-vault-scrabble/AI_Vault/experiments/M-784_integration_gap_rerank.md` and `M-785_game_time_bank_preregistration.md`.


## M786 active next step

M785's first dispatched cluster failed before game play because an agent config guard rejected the preregistered cooperative movegen setting; no outcome analysis. Retire the full M785 block 20297436-20297440. The guard correction passed the focused regression. M786 is a fresh-seed replication on 20297441-20297445. Next finalize source freeze and pass explicit constructor/CLI preflight before collection.


## M787 active next step

M786 stopped at its first cluster's 900s arm watchdog in both arms, with incomplete panels and no outcome data. Retire 20297441-20297445. M787 uses fresh 20297446-20297450 and prospective 1800s/arm, 3700s/cluster limits, same 8h total bound and unchanged strength gates. Next freeze sources and run exact preflight, then collect only if it passes.


## M788 active next step

M787 collector integrity defect: expected bank fields are nested in `search_diagnostics`; treatment was stopped after control arm failed the checker. No outcome. Retire 20297446-20297450. M788's remaining steps: verify corrected parser against saved complete control panel, freeze sources/analysis, run exact preflight, then execute if clean. Fresh block 20297451-20297455.


## M789 active next step

M788 stopped on first-arm outer watchdog (1800s; incomplete panel). No outcome; retire 20297451-20297455. M789 frozen design uses fresh 20297456-20297460 and 2700s/arm, 5500s/cluster, 8h total. Next verify artifacts, source-freeze, exact preflight, then collect.


## M789 closed; M790 source audit active

M789 completed all five integrity-passed paired clusters (20297456-20297460). Paired bank-minus-fixed spread was +19.9 (95% cluster-t CI [-88.96,+128.76]); treatment absolute mean -27.7. The treatment used more resources: decision-wall ratio 1.161 [1.141,1.181] and process-CPU ratio 1.154 [1.132,1.175]. Its registered advancement gate failed; no confirmation or promotion. The frozen aggregator's `game_index` key did not match the actual `index` field. Keep the frozen script/hash intact; the recovery analyzer applied the same preregistered statistics after asserting seat-swap integrity. See M789 disposition/checkpoint. M790 next audits confidence-based stopping/elimination in pinned Macondo and current Mitsake loops, then preregisters only if the utility, correctness oracle, and bounded resource design are sound. No seeds reserved; next fresh seed 20297461.

## M792-M794 closed; M795 selected for preregistration

M793 passed late-depth serial/parallel parity, tile conservation, interruption/PRNG rollback and legal fallback. M794's 8/8-cluster, 32-game screen passed integrity but did not meet adaptive-depth development strength gates. No arm selected or confirmation authorized; seeds 20297461-20297468 consumed, next fresh 20297469. Next preregister a distinct six-ply continuation with parity/conservation/interruption/cap gates; no M795 seeds reserved. Champion/defaults unchanged. See M794 disposition and checkpoint.

M790 and M791 both failed the preregistered 15% work-saving gate for synthetic confidence stopping; do not tune/repeat. M792's serial seedless pilot passed schedule/feasibility sub-gates on 12 legal NWL23 states: all 6 eligible bag-count-2-to-7 positions completed depth four, with 0/12 >250ms overruns and one changed late move. Interrupted-rollout PRNG rollback and direct transition parity remain unverified; no strength claim or official seed use. M793 is preregistered for the parallel four-ply worker parity and seedless feasibility. Partial Rust changes compile, but both Python and native guards still reject the parallel adaptive route. Next add identical-world serial/parallel parity and forced-interruption fixtures. Champion/defaults unchanged; next fresh official seed remains 20297461, unreserved. See `AI_Vault/experiments/M-792_disposition.md` and `AI_Vault/experiments/M-793_implementation_checkpoint.md`.




## M794 closed; M795 resource stop; research goal paused

M794 completed 8/8 paired clusters and did not select adaptive depth four. M795 then passed six-ply correctness and seedless feasibility but stopped at its first competitive cluster when the adaptive arm hit the registered watchdog before a complete panel. Retire seeds 20297469-20297476; no outcome analysis or aggregate. The recorded watchdog/elapsed-time mismatch needs diagnosis before any further match run. Next fresh official seed: 20297477. Champion/defaults unchanged. See `experiments/M-794_disposition.md`, `experiments/M-795_disposition.md`, and checkpoint `session_checkpoints/2026-11-21-M795-resource-stop-paused.md`.


## M795 stopped; historical state superseded by M796

M795 six-ply fixed-world correctness and the 12-position seedless feasibility pilot passed; release build and all 110 depth-rollout tests passed. The 29-input source freeze and exact zero-game preflight passed. Fresh seeds 20297469-20297476 were reserved. Seed 20297469 control passed integrity, but its adaptive six-ply arm hit the registered watchdog before producing a complete panel. The first-failure rule retired the full block; no outcome analysis or aggregate was run. This is an operational/resource failure, not strategic falsification. The recorded adaptive and cluster elapsed times (9,898s / 10,121s) were subsequently diagnosed as Modern Standby after a lid event; see `experiments/M-795_watchdog_diagnosis.md`. Champion/defaults unchanged. See `experiments/M-795_disposition.md` and `session_checkpoints/2026-11-21-M795-resource-stop-paused.md`.

## M796 stopped; active continuation

M796's first integrity failure occurred in control arm seed 20297478 after Windows Modern Standby triggered by explicit Power Button events. Seed 20297477 is the only integrity-valid cluster; the full reservation 20297477-20297484 is retired. No outcomes were examined and no aggregate exists. The execution-state guard was accepted/restored and AC was online; it cannot override explicit power-button actions. Do not launch another match on this host until a suitable execution environment is established. Continue independent research; next fresh official seed is 20297485. Champion/defaults unchanged. See `AI_Vault/experiments/M-796_disposition.md` and `AI_Vault/session_checkpoints/2026-11-21-M796-power-button-stop.md`.

## M803 closed; current next action

M802's common-horizon round-robin completed a depth-one vector on 5/8 fresh positions, just below the 6/8 feasibility gate. M803 recombined exact multiplicity weighting with that scheduler; native parity passed, but treatment completed depth one on 4/8 (same as control) and had no registered mass lifts. Close PEG cross-world TT, duplicate grouping, and common-horizon packages for the tested 6s/four-finalist regime; preserve opt-in code as stepping stones, no promotion or strength inference. Next rerank the current integration-gap matrix and capability map against M800-M803, then preregister a different structural family. Retire all seeds 7970001-8030008; competitive host unresolved, next official seed 20297485 unreserved, champion/defaults unchanged. See M803 disposition/checkpoint.

## M808 historical status; superseded by M809

M804 stopped before search because of a rack-order diagnostic bug; M805's bounded exact solver proved full completion on 1/8 states under six seconds and its feasibility gate failed. M806 stopped on a native API tuple mismatch before treatment results were recorded. M807 then passed its local feasibility gate: common-horizon greedy-leaf bagless search completed depth six on 8/8 positions (7-14 combined rack tiles), with 146-4,645 ms total decision wall. It disagreed with default on 6/8, without an independent oracle, so this is not strength evidence. M808 integrated the route behind a strict default-off config guard; release extension build, six focused Python tests, and focused Rust parity/interruption test passed. No competitive panel or official seed was used. M808 initially omitted pass as a root action; M809 added and verified pass handling. Exchange is inapplicable: the engine requires at least seven bag tiles to exchange. M794 remains the latest valid competitive screen and missed advancement; M795/M796 have no strategic inference after Modern Standby. Resolve the execution host before a competitive panel; then preregister the fresh screen on official seed 20297485. Champion/defaults unchanged. See `AI_Vault/experiments/M-804_disposition.md` through `M-808_disposition.md` and checkpoint `AI_Vault/session_checkpoints/2026-11-22-M808-integration-closed.md`.

## M809 closed; active continuation

M809 resolved the M808 bagless root action-space omission: pass is encoded by the unique empty/non-horizontal key, validated/applied as a normal native action, retained through broad-screen pruning, and mapped back by the Python bridge. Rust shared-root versus independent-candidate parity/interruption passed with pass included; release extension build and seven focused Python tests passed, including native-selected pass and legal-play zero-depth fallback. This is correctness only; there is no strength evidence, no official seed or Macondo match, and exchange is inapplicable with an empty bag (the engine requires at least seven tiles to exchange). Candidate remains default-off. M794 is the latest valid competitive screen and missed advancement; M795/M796 have no strategic inference after Modern Standby. Resolve the host, then preregister a fresh equal-compute screen against pinned M794 using official seed 20297485, still unreserved. See M809 disposition/checkpoint.

## M810 closed; active continuation

M810 found and fixed a reachability gap: the M808/M809 candidate had no option in the authoritative EX-043 panel. `--search-bagless-horizon-endgame` now defaults off, flows from panel through `play_search_vs_macondo` and `_search_agent` into the existing strict SearchAgent guard, and is recorded in panel JSON. Six focused panel/match tests and seven M808/M809 tests passed. The panel integration used a mocked game function; zero Macondo calls, matches, and seed use. Defaults/champion unchanged.

Host reconnaissance: Colab auth/session diagnosis passed; a requested-T4 smoke observed one Tesla T4 assignment and confirmed cleanup. No project source or lexicon was uploaded. Before using Colab for competitive evaluation, establish the Linux build/helper telemetry path and confirm the project's NWL23 rights cover ephemeral cloud processing. Do not reserve or invoke official seed 20297485 until both gates pass. M794 remains the latest valid competitive result and missed advancement; M795/M796 have no strategic inference. See M810 disposition and checkpoint.

- [x] M811 follow-up: preregister an auditable source-only Macondo dependency build for the context-bound helper. Include an exact path/hash manifest; exclude data, models, lexicon, binaries, and fixtures; prohibit Go from downloading Macondo remotely. If source-only compilation needs excluded assets, stop and resolve data/cloud-use rights. Keep seed 20297485 unreserved until preflight and NWL23 rights gates pass. See M811 disposition and checkpoint.

- [x] M812/M813 continuation: source-only helper build and asset-free Linux/Windows CPU-lifecycle telemetry preflight complete. NWL23 cloud-processing rights remain a separate open item below; no lexicon transfer or game. See M812/M813 dispositions and checkpoints.

- [x] M812 continuation: preregister an auditable source-only Macondo dependency build for the context-bound helper. Include an exact path/hash manifest; exclude data, models, lexicon, binaries, and fixtures; prohibit Go from downloading Macondo remotely. If source-only compilation needs excluded assets, stop and resolve data/cloud-use rights. Keep seed 20297485 unreserved until preflight and NWL23 rights gates pass. See M811 disposition and checkpoint.
- [x] M813: add portable POSIX helper CPU/lifecycle telemetry and validate Linux per-child accounting, concurrent isolation, watchdog/timeout cleanup, plus Windows regression.
- [x] M814: verify the source-only Macondo helper can reach its no-input guard through Linux POSIX telemetry on Colab without CGP or lexicon assets. Infrastructure only; full panel readiness remains open. See M814 disposition/checkpoint.
- [x] M815: audit local NWL23 provenance/license records and NASPA primary-source licensing guidance; found no project grant/scope record. Cloud use remains unresolved. See M815 rights audit.
- [x] M816: compare the M808/M809 bagless horizon route and default against local pinned Macondo SIMMING endgame decisions on eight fresh diagnostic positions. Alignment was 6/8 vs 4/8, but treatment used about 24.7x control decision wall and comparison worker counts differed. Diagnostic only; see M816 disposition/checkpoint.
- [x] M817: preregister and implement default-off parallel principal-variation root scouts; fixed-depth serial/parallel action/value parity and interruption checks passed. On M816 timing fixtures, action agreement was 8/8, median wall ratio 0.846 missed the <=0.75 gate, and geometric CPU ratio 0.547 passed its gate. Keep the route as an opt-in stepping stone; no strength inference. See M817 disposition/checkpoint/artifact manifest.
- [x] M818: independently compare serial versus four-worker bagless search on eight fresh local states. Action parity 8/8, but median wall ratio 0.993 failed the <=0.75 gate; geometric CPU ratio 1.022 showed no aggregate CPU reduction. Close this worker configuration as a runtime no-go; see disposition/checkpoint.
- [x] M819: audit Macondo reference action support on the frozen M816 states. Six of eight references were in the existing top-12 candidate set; the two unsupported references exactly matched the two M816 bagless disagreements and entered the width-24 union. Exploratory only. See disposition/artifacts.
- [x] M820: stopped before evaluation because the M808 SearchAgent guard rejects the preregistered 24-candidate treatment. No actions or Macondo calls occurred. Retire attempted local seeds 8200101-8200109 and captured states; no hypothesis inference. See M820 disposition/checkpoint.
- [x] M821: repaired the opt-in guard for candidate width24 (default12), passed release/native/Python correctness checks, then ran a fresh local action-reference diagnostic. Width24 matched 7/8 Macondo choices versus 6/8 at width12, with median depth six in both arms and zero fallback; geometric CPU ratio 1.256. Directional signal only, no strength claim. See M821 disposition/checkpoint.
- [x] M822: implemented and validated default-off conservation-aware greedy leaves; on eight fresh local states both arms matched pinned Macondo SIMMING 6/8, with identical root actions, equal median depth six, and zero fallbacks. The +1 agreement gate failed and treatment cost 1.468x geometric paired CPU. No strength inference or default change. See M822 disposition and `external_runs/M822/`.
- [ ] Resolve the existing NASPA/NWL23 license scope for ephemeral Colab processing. M815 found provenance and benchmark-alignment records but no agreement/receipt/correspondence in the repository; NASPA's public NWL2023 page directs free-software developers to contact NASPA for details but does not specify third-party cloud processing. Supply the existing license record or clarify its scope. Until resolved, keep licensed lexicon assets local; do not reserve or invoke 20297485. See `AI_Vault/experiments/M-815_nwl23_cloud_rights_audit.md`.

- [x] M823: native cross-set shortcut fixture passed, but the collector stopped before recording its first pair because it read a missing leaf-value field. Retired seed block 8230101-8230120; no outcome analysis. See M823 disposition.
- [x] M824: same-depth action/value parity 7/7 and one extra treatment depth, but geometric CPU ratio 0.9687 missed the <=0.90 gate. See M824 disposition.
- [x] M825: shared cross-mask treatment passed same-depth action/value parity 8/8, CPU ratio 0.8585, median depth 6/6, fallback 0/0. The post-freeze deadline-guard correction passed its separate focused Rust regression 1/1. Diagnostic only; no strength or production-default change. See M825 disposition and `M-825_deadline_guard_freeze.json`.
- [x] M826: capture feasibility shortfall after 100 fixed seeds / 103 eligible states yielded only five positive-stuck positions; no search or Macondo outcomes. Do not expand/reuse this cohort. See M826 disposition/checkpoint.
- [x] M827: preregistered cross-fitted multivariate rack-feature controls passed synthetic aligned/null/interaction gates; this only justified a fresh real-position mechanism diagnostic, not engine integration. See M-827 disposition and artifacts.
- [x] M828: on six fresh reachable NWL23 roots, cross-fitting worsened aggregate held-out centered contrast MSE by 8.42%; only 1/6 roots improved, so the frozen transfer gate failed. No strength inference/default change. See M-828 disposition and artifacts.
- [x] M829: Pareto-support source and tests froze, and six fresh roots were captured, but the runner stopped before rack-world sampling because its parity helper truncated the control support. No evaluator outcomes or strength inference; retire seed frame 8290101-8290200. See M-829 disposition.
- [x] M830: full-support parity preflight and 28 focused candidate-pool tests passed; corrected diagnostic completed on six fresh roots. Treatment selected the same action on all six, had zero held-out value gain, and incurred 3.40x median candidate-selection time. Close this exact Pareto support mechanism; no strength inference/default change. See M-830 disposition and manifest.
- [x] M831: exact blank-count stratification passed probability/sampler/determinism checks and showed a significant regret gain on aligned synthetic outcomes, but its 13.33% contrast-MSE reduction missed the 15% gate. Robustness passed; no real-root test authorized. See M-831 disposition.
- [x] M832: adaptive blank-stratum allocation passed its preregistered bounded synthetic gates: 31.01% best-v-runner contrast-MSE reduction, positive paired regret-gain interval, null/common-mode safeguards and bias limits passed. Synthetic only; fresh-root transfer diagnostic is authorized, but no strength claim/default change. See `AI_Vault/experiments/M-832_disposition.md` and manifest.
- [x] M833: M832 adaptive allocation failed its fresh-root transfer gate on the registered late-draw cohort (0.239% contrast-MSE reduction; 1/6 roots improved). Four roots had only one active blank stratum; none retained both blanks. Two harness stops were documented; all comparative outcomes came from the third frozen runner. No strength inference or default change. See `AI_Vault/experiments/M-833_disposition.md`.
- [x] M834: after two separately archived resource stops, a fresh eight-root opening diagnostic completed with all three blank strata active. Adaptive allocation's aggregate held-out contrast MSE was 0.668% worse than fixed, and only 3/8 roots improved; registered gate failed. No strength inference/default change. See `AI_Vault/experiments/M-834_disposition.md`.
- [x] M835: compared belief-state, opponent-policy, and endgame-search families. The exchange-conditioned exact posterior matched an independent physical-instance oracle across five miniature pools; Tier 1 only. See `M-835_disposition.md`.
- [x] M836: synthetic exchange-policy robustness run is protocol-invalid because the corrected pre-run freeze command failed while a chained command still ran. Preserve emitted values as exploratory only; no registered gate adjudication. See `M-836_disposition.md`.
- [x] M837: attempt 01 retired before values after a serialized action-identity check defect. Fresh attempt 02 passed integrity on six local roots, but lower-tail support selected identical moves 6/6 and achieved zero held-out value/regret gain. Close the exact overlay. See `M-837_disposition.md` and attempt-02 manifest.
- [x] M838: compared search, opponent-policy, and exchange-belief mechanisms; the ISMCTS strategy-fusion synthetic gates passed after an audited output-mapping correction. No Scrabble strength inference. See `M-838_disposition.md` and manifest.
- [x] M839: closed as a resource-cap enforcement failure before fixture/value collection; retire 8391001-8391010. See `M-839_disposition.md` and checkpoint.
- [x] M840: exact posterior/oracle passed; Brier improvement was 0.0435% against the 5% gate. Preserve the math, reject the predictive claim for this type pair, and do not tune/reuse M840 evidence. See results/disposition/manifest.
- [x] M841: parent-owned direct-child watchdog passed all eight frozen synthetic gates; see source freeze, results, disposition, and manifest.


## M841 closed; M842 is next

M841's watchdog passed all eight synthetic controls after the pre-freeze 1s startup-margin amendment. Direct-child logs and reap passed; no process-tree claim. M839's source frame remains retired. Next create a three-family slate for a fresh local feasibility experiment, with no strength claim and no production changes.


## M842 closed; M843 slate is next

The fresh fixture was acquired at seed 8421001, ply 34, but the 720-world exact audit exceeded the supervised 120s limit. The child was reaped; no state payload or values persisted. Retire 8421001-8421010; do not replay or increase the cap. This is not an algorithm result. Next select M843 from three distinct families.


## M843 protocol-invalid; M844 slate next

M843 exact VOI toy outputs matched the independent oracle, but the formal runner ran before source freeze. Preserve as exploratory only; no formal result or Scrabble claim. M842 remains a resource stop and its source frame is retired. Next select M844 via a three-family slate; do not repeat M843's cases as confirmation.


## M844 slate complete; preregistration and implementation next

Selected candidate A: board-conditioned Bayesian likelihood for observed legal Scrabble plays, using a score-based action policy with lapse and an exact physical-tile rack oracle. Compare against uniform legal-action and prior-only posteriors on a new local synthetic cohort. This follows M843's protocol-invalid exact toy; do not reuse M843 cases. No strength or production claim.


## M844 closed; M845 paradigm-shift slate next

M844 hit the 30s parent cap with no child output; the child was reaped and the statistical hypothesis remains unadjudicated. No Brier values. Do not repeat or extend the same registration. M845 must compare three distinct families and change the computational mechanism; instrument stage checkpoints before any new expensive operation.


## M845 slate complete; M846 Tier-1 preregistration next

M844 correction 01 found its observed-play posterior mechanism duplicated EX-222/M528/EX-230. Preserve its frozen code and resource-stop evidence, but do not rerun, tune, or cite it as an algorithm result. M845 compared three distinct mechanisms and selected a restricted main-diagonal canonical key for the exact-search transposition table. Before coding or data, preregister independent legality/value parity checks and the CPU/canonicalization falsifiers in `AI_Vault/experiments/M-845_research_slate.md`. No candidate implementation, fixture, seed, Macondo call, or strength inference has yet been made. Keep the full square symmetry group off limits unless separate evidence proves each mapping.


## M846 synthetic mechanism pass; M847 transfer preregistered

M846's frozen attempt 03 passed the synthetic legality/value checks and reduced nodes 32.09% on the two symmetric fixtures; the asymmetric fixture showed no node reduction. Attempt 01 failed at embedded Python startup; attempt 02 exposed a one-tile action-signature defect before any solver comparison. Amendments and artifacts are preserved. Because detailed preregistration followed implementation, mark M846 exploratory only; do not claim CPU speed or strength. M847 is now preregistered with 8 fresh reachable bagless roots and local seed reservation 8471001-8471032 (not invoked). Implement a separate opt-in native comparison API, complete focused correctness checks, capture/freeze the cohort, then run only under the 240s parent cap. Stop on any value/action mismatch. M794 remains the competitive baseline; defaults/champion unchanged.

## M847 closed; M848 selection slate next

M847 failed its local transfer gate: exact values/actions matched 8/8, but every reachable root was transpose-asymmetric and node counts were unchanged 8/8. CPU timing is unreliable at 15.625ms quantization. Do not rerun this cohort. Before new implementation/data, compare three substantive candidates from distinct families; Search is the two-family streak and cannot be next. Keep defaults/champion unchanged. M794 remains the latest valid competitive result.

## M848 slate complete; M849 preregistration next

Selected Evaluation family: exact late-game objective-disagreement diagnostic comparing terminal spread with win/loss utility on a small deterministic fixture, then fresh reachable low-bag states only after preregistration. No seeds/data reserved. Do not reuse M780 outcomes or M847 states; no production/default change. See `AI_Vault/experiments/M-848_research_slate.md`.

## M849 closed without objective evidence; M851 preregistration next

M849 had a zero-test selector attempt, embedded Python startup failure, then a 60s exhaustive-oracle timeout. Audit found its fixture came from M846, contrary to preregistration. Preserve all artifacts; do not rerun or use Tier 2. M850 selected sampled Scrabble information-set search across three families. Next preregister a fresh Scrabble-specific information-state key/legality fixture; no seeds/data yet. See `AI_Vault/experiments/M-849_results.md` and `M-850_research_slate.md`.

## M851 Tier-1 pass; M853 Scrabble transfer preregistration next

M851 verified the observable information key, hidden rack sampler, and shared UCB node on synthetic views; no full game search. M852 compared three families and selected sampled ISMCTS transfer on fresh local reachable states. Preregister real two-decision transitions, node-merge/legality audits, matched worlds/expansions, and held-out worlds before data. No official seeds/Macondo/cloud/default change. See `AI_Vault/experiments/M-851_results.md` and `M-852_research_slate.md`.

## M853 capture defect; correctness-repair continuation

M853 invoked all 32 local seeds but captured zero roots because `game.turn` is player ID (0/1), not ply. No rollout or inference; retire 8530101-8530132. A same-family repair needs an explicit diversity-policy exception, corrected ply predicate, and fresh local seeds. See `AI_Vault/experiments/M-853_results.md`.

## M854 protocol invalid; seed binding required

M854 captured eight roots using retired M853 seeds 8530101-8530108 because the worker retained a hard-coded seed range. Quarantine; do not inspect/reuse. The reserved 8540101-8540132 block was not invoked and is retired. Before any further capture, pass seed arguments from the frozen reservation and assert exact equality at worker startup. See `AI_Vault/experiments/M-854_results.md`.

## M855 merge gate failed; M856 three-family slate next

Fresh local 8-root x 16-world diagnostic passed integrity, but all 128 future own-decision information keys were unique; no cross-hidden-rack continuation merge, 0/8 roots vs 4/8 gate. Do not deepen or tune this cohort. Search streak is two; compare three different families before the next hypothesis. No strength/default/promotion claim. M794 remains latest competitive result. See `AI_Vault/experiments/M-855_results.md`.


## M856 slate complete; M857 Tier-1 preregistration next

Compared Evaluation, Belief, and root candidate-generation/QD mechanisms. Selected a fixed-tail CVaR-of-spread mechanism test: freeze a single tail fraction and finite outcome fixtures, implement against an independent exact discrete oracle, and include lead/trail counterexamples plus a common-shift null. This is seed-free correctness/mechanism work only. Do not reuse M780/M849 outcomes, sweep risk parameters, collect game data, or change defaults. See AI_Vault/experiments/M-856_three-family_slate.md.


## M857 preregistered; isolated implementation and source freeze next

M857 fixes tau=.25 and uses lower-tail CVaR while tied/ahead and upper-tail CVaR while behind. Implement a pure utility module and independent exact oracle/tests only; include all five frozen fixtures, freeze source hashes before execution, and run the finite batch once under 30s. No seeds, game data, Macondo, engine integration, or default changes. See AI_Vault/experiments/M-857_score_conditioned_tail_utility_preregistration.md.


## M857 Tier 1 passed; M858 transfer preregistration next

The fixed score-conditioned tail utility passed all 20 focused synthetic checks in 1.475s; frozen hashes remained intact. This is implementation/mechanism evidence only. Before fresh local position/world collection, preregister a transfer study with equal paired scenarios, fixed tau, independent held-out worlds, suitable continuation outcomes, and separate expected-spread/WDL metrics. Do not integrate or change defaults. See AI_Vault/experiments/M-857_results.md and checkpoint AI_Vault/session_checkpoints/2026-11-22-M857-tier1-cvar-pass.md.


## M857 selection correction; M858 slate next

M857's finite-CVaR arithmetic tests passed, but the selected mechanism duplicates existing margin_cvar25 and M630/M631. Do not integrate, transfer, or tune it. M631's screen was inconclusive and the confirmation failed before any game. Search streak remains two. Generate a new three-family slate and audit current code symbols plus experiment history for every candidate before selection. See AI_Vault/experiments/M-857_selection_correction01.md.


2026-11-22 update: EX-283 stopped before outcomes on its actual-root-work gate (ratio 1.09917); EX-284 completed a fresh 24-state local screen with root-work and CPU gates passing but action agreement 11/24 treatment vs 12/24 control (cluster 95% CI [-16.67,+8.33] points). Both local seed ranges are retired. No component promoted. Current route: re-rank established integrations; assess a materially different adaptive allocator for wider root support, with exact work/fallback accounting before any fresh reference screen. Preserve full-match restrictions M796/M815. See `ai-vault-scrabble/AI_Vault/experiments/EX-283_disposition.md`, `EX-284_disposition.md`, and checkpoint `session_checkpoints/2026-11-22-EX283-EX284-root-support-close.md`.

2026-11-22 update: EX-285's exact schedule/correctness passed, but under the shared 6s cap the wide adaptive arm completed 3,562/5,376 expected root slots, used 0.585x CPU, and agreed with Macondo on 10/20 vs 9/20 (95% cluster interval [0,+15] points). No advancement; labels retired. EX-286 is preregistered on fresh labels to test whether a 12s treatment cap completes the same width24x8 schedule at matched actual root work and CPU against 12x16/6s control. Begin only after the seedless preflight and synthetic fixture pass. See `EX-285_disposition.md` and `EX-286_wide_root_halving_completed_work_preregistration.md`.
## EX-286 closed; root-support route reranked

The local root-support series is closed: EX-284's uniform wider-support package failed its agreement advancement gate; EX-285/286 adaptive wider support failed realized-work gates. Macondo v0.13.9 source shows Stop99 pairs each sampled rack/world across active roots; Mitsake's existing paired-sampling option has prior negative/inconclusive adoption evidence and must not be repeated unchanged. Update the ranked integration backlog from `docs/plan/mitsake-integration-efficiency-gap-matrix.md`; do not tune on EX-283-286 positions. No production/default change. Full matches remain held for M796 host reliability and M815 rights resolution.
## Current ranked follow-up

Reranking is complete: late selective depth has the highest remaining strength upside (M794 was inconclusive; M795/M796 had no valid comparative result). Do not tune on those cohorts. The next competitive screen requires an execution environment that avoids the recorded suspend event and resolution of the NWL23 processing scope. Until both hold, limit work to asset-free implementation/correctness tasks with a source-backed target; no official seeds or cloud lexicon transfer.

## 2026-11-23 local diagnostic close
EX-250 corrected-cache microbenchmark failed its registered eligibility gate because the 12-word synthetic lexicon produced legal root moves in only 10/32 seeded starts; no strength or cache-speed inference. Do not reuse the cohort. Competitive evaluation is still blocked by M796/M815. Continue only asset-free source/correctness work. See ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-23-EX250-context-cache-diagnostic.md.


## 2026-11-23 EX-251 local diagnostic
Fresh eligible-opening synthetic diagnostic passed: 32 positions, 96 paired calls, exact selected-move/trial agreement, no cap hits, context reuse 32/32, geometric wall ratio 0.7835 (cluster 95% [0.7671,0.7991]). Narrow 12-word lexicon only; no strength/full-game inference. Cache stays opt-in. Full competitive evaluation still requires M796 host reliability and M815 rights resolution. Continue source/correctness work; checkpoint ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-23-EX251-cache-speed-result.md.

## 2026-11-24 EX-257 local integration diagnostic

EX-257 preserved exact max-score/count outputs and cache accounting, and focused Rust/Python-native checks passed. The complete synthetic reply-work gate failed (treatment/control geometric mean 1.0150 vs <=0.90). Eager pre-priming was removed from the opt-in search path; do not retune or repeat. EX-256's isolated context-construction gain does not transfer to this reply workload. Full strength work still awaits M796 host reliability and M815 rights scope. Re-rank only source-backed asset-free correctness tasks; do not fabricate another synthetic-only objective. See ai-vault-scrabble/AI_Vault/experiments/EX-257_incremental_context_reply_disposition.md and checkpoint ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-24-EX257-reply-context-close.md.

## 2026-11-26 ROOT_SUPPORT_COST_AUDIT follow-up
Paired Rust bridge telemetry on the same 45 public M794 states (synthetic racks, seed 0, 6 candidates x 4 trials, 9 repetitions) preserved action and work parity. Median summed wall was 2.4485s prior vs 2.4170s current (ratio 0.9872). Native-specific stage counters were zero, so this only supports a small bridge-path decision proxy. Keep existing single-ensure bridge synchronization, one-lookup Python equity, and synchronized lazy initialization; no champion/default or strength claim. No match/game seed was used. Next bounded deliverable: asset-free source audit and synthetic correctness/performance check of an established native search optimization with a nonzero stage counter. Official confirmation remains gated by processing rights and reliable hosting. See AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md.

## 2026-11-26 depth-2 reply-stage diagnostic
Fixed the bridge profile's missing depth-2 stage timing (the previous run was depth 1). On the same 45 public M794 states with synthetic racks, seed 0, 6x4 work, and 9 paired repetitions, the lazy movegen-context cache preserved all actions and completed work (9,504 depth-2 trials per arm, zero fallback). It logged 10,746 builds/8,262 reuses; total trajectory ratio was 0.9911, while individual-call median slightly favored control. Reply generation dominates at about 35ms of 53ms/decision. Keep the cache opt-in. Next bounded work is source audit only: compare pinned Macondo v0.13.9 SIMMING reply-generation calls with Mitsake max-score generation and identify one exactness-preserving shortcut before implementation. No M821 positions, game seeds, M874, official confirmation, or default changes. See `AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md` and `2026-11-26-rust-depth2-movegen-context-cache-all45-9rep-telemetry.json`.

## 2026-11-26 static-equity reply cache integration
Pinned Macondo v0.13.9 (`8a2a24b89445e52162b37ff850e2c1f944fca797`) SIMMING's static reply uses exhaustive generation then the top static-equity play. Mitsake's equivalent generator bypassed the existing opt-in board-context cache. Added immutable anchor/lane context reuse to that path; kept the flag off by default. Rust movegen-context suite: 13 passed, 2 ignored; release extension rebuilt. On the same 45 public M794 states (synthetic racks, decision seed 0, 6x4, 9 paired repetitions), every action matched, both arms completed 9,504 trials with no fallback, and treatment logged 10,755 builds / 8,253 reuses. Total trajectory ratio was 0.9929; only 27/45 position medians favored treatment. This is a small local timing signal, not strength evidence. No official seed or M821 outcomes used. Next bounded task: audit static-equity reply generation and per-board cross-mask construction for one exact optimization target. Details in `AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md`.

ROOT_SUPPORT_COST_AUDIT follow-up complete (2026-11-26): incremental cross-mask updates vs rebuild on 45 public M794 positions with synthetic racks, 12 candidates/8 trials, depth 2, 9 paired repetitions. Exact action/work parity held; 47,088 full depth-2 trials/arm, zero fallback. Median summed wall 14.6800s vs 14.2282s (ratio 0.9692), treatment faster on 39/45 positions; cross-mask stage 12.387ms vs 2.991ms/decision. Keep opt-in; no full-game/strength claim. EX-232 competitive result remains ambiguous. Artifact and limits are recorded in ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md. No M874/default/champion change; official confirmation waits on rights and reliable host.

Combined opt-in depth-2 profile (2026-11-26): preregistered and paired movegen-context caching plus incremental cross-mask updates against both disabled on the same 45 public M794 states with synthetic racks (seed 0, 12x8, 9 reps). Exact actions/work matched; 47,088 full depth-2 trials/arm and zero fallback. Median summed wall 14.2617s control vs 13.8035s treatment (ratio 0.9679), treatment faster on 30/45 positions. Treatment logged 44,217 context builds, 49,959 reuses, 3,456,810 mask updates; cross-mask stage 12.112ms vs 3.011ms. Confirms combined opt-in path, not extra context-cache benefit, game-total time, or strength. Keep defaults/champion unchanged. Preregistration and artifact: ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-26-rust-depth2-combined-caches-preregistration.md and 2026-11-26-rust-depth2-combined-caches-all45-9rep.json.

Incremental cross-mask correctness extension (2026-11-26): added a deterministic 40-placement native occupancy-sequence test; after each insertion it compares all incrementally maintained masks with full pack_cross_masks recomputation. cargo test --lib incremental_cross_masks_match_full_recompute passed 2/2, including the existing crossing/blank fixture. Miniature in-test trie only; no external lexicon/game data. No production behavior/default changed. Details in ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md.

Depth-2 cross-mask consumer parity (2026-11-26): added an asset-free native two-ply depth2_trial_value comparison using a miniature trie and fixed opponent rack. Rebuild and incremental modes both completed with identical trial value; treatment recorded nonzero mask updates. cargo test --lib incremental_cross_mask passed 3/3 across this consumer and the two board maintenance cases. Full format check of dirty search.rs still reports earlier formatting differences outside the new test; the new test compiled and passed. No production/default behavior changed. See the 2026-11-26 root-support audit checkpoint.

Amendment to depth-2 consumer parity: the fixed-world trial now compares three modes: full rebuild, incremental masks only, and incremental masks plus movegen-context caching. Values/completion are identical; counters assert both mechanisms actually execute in combined mode. The same filter passed 3/3 after this extension. See native test incremental_cross_mask_trial_tests in mitsake/scrabble_native/src/search.rs.

Bounded stack-buffer cross-mask optimization (2026-11-26): replaced per-square prefix/suffix Vec allocations with `[u8; BOARD_SIZE]` arrays (15-cell bound). Focused mask and depth-2 consumer tests passed 3/3; release extension rebuilt. The preregistered paired 45-state profile held exact action/work parity (47,088 full trials/arm, zero fallback). Before/after separate-binary cross-mask stage medians were descriptively 12.387/2.991ms versus 10.964/2.747ms; summed totals were 14.680/14.228s versus 13.972/13.593s. Treat before/after as descriptive, not causal. Keep bounded allocation change; no strength/default claim. Artifacts and scope in ai-vault-scrabble/AI_Vault/session_checkpoints/2026-11-26-root-support-cost-audit-close.md.

Stack-buffer boundary test added: central vacancy with 14 occupied neighbors (seven before/seven after), horizontal and vertical. `cargo test --lib cross_mask` passed 5/5, including the boundary fixture, incremental occupancy sequence, depth-2 parity, and one existing M825 test. No perf code changed after preregistration/profile.

Candidate-root cross-mask incrementalization (2026-11-26): with the existing opt-in set, depth-2 now reuses one parent mask pack and updates per candidate using exact placements; defaults unchanged. Asset-free multiple-candidate mask parity includes blank and pass; depth-2 value parity still holds. `cargo test --lib incremental_cross_mask` passed 4/4; release rebuilt. Fresh paired profile exact actions/work held (47,088 full trials/arm, no fallback); 14.7944s control vs14.6972s treatment median trajectory wall, ratio0.9934, 33/45 positions faster. Stage including root prep: 12.5625ms vs3.3414ms; 3,725,190 updates in treatment. Small local effect only, no strength/game-total claim. See root-mask stage preregistration/artifact in the checkpoint.

2026-11-28 deadline-aware root ranking integration: cached `equity_score_union` now computes equity once and updates equity-top and score-top support during one bounded scan. Five alternating 500ms/125ms-reserve pairs on the prior dense synthetic profile reduced median ranking time 218.9ms to 96.5ms and increased completed full depth-2 trials from 0 to median 87; median decision wall stayed ~392ms, zero overruns, legal moves in both arms. This is synthetic work-allocation evidence only; no strength or game-total time claim. Native deadline 8/8, focused Python 2/2, release rebuilt. Next preregister fresh asset-free positions/seeds for one-pass action-quality check. No M821/M874 or official match used.

2026-11-28 one-pass held-out result: on 3 fresh synthetic boards × 5 paired seeds (15), cached one-pass selected the exhaustive synthetic equity top 15/15 vs 0/15 control; mean paired equity gain +6.12, median +6.0. It completed median 89/91/88 full depth-2 trials by board; control completed zero. Root sets matched; all 30 actions legal and no cap overruns; decision wall similar (~395–397ms). Synthetic static-equity/work evidence only, not game strength or total-game thinking time. No promotion/default change. See `2026-11-28-heldout-onepass-*`; official match remains gated by rights and host.

2026-11-28 reduced-budget one-pass comparison: 3 fresh synthetic boards × 5 pairs; old comparator 500ms/125ms reserve vs cached one-pass 400ms/100ms. One-pass selected exhaustive synthetic static-equity top in 15/15 vs 0/15 control; mean paired equity +6.67. Mean decision wall 321.5ms vs 395.7ms (18.8% lower), and treatment completed median 86/68/45 full trials by fixture vs zero control. Same complete roots, all actions legal, zero overruns. This is synthetic per-decision evidence only, not total-game time or strength. No defaults/champion changed. See `2026-11-28-reduced-budget-onepass-*`.

## ROOT_SUPPORT_COST_AUDIT close (2026-11-28)

Selected integration: cached one-pass `equity_score_union` root support ranking. Toy-lexicon game-time-bank check passed four Mitsake decisions (caps 600/800/800/800ms; 286.42ms spent; no overrun; all eight moves accepted), ending at its explicit turn guard. Synthetic clock integration only; no strength/full-game claim. Next: prepare fresh preregistered full-game total-thinking-time confirmation vs pinned Macondo v0.13.9 SIMMING. Official execution remains blocked on NWL23 rights scope and reliable long-match hosting. No champion/default change, M874, or open-ended discovery. See AI_Vault/session_checkpoints/2026-11-28-root-support-time-bank-integration.md.

Natural-completion toy game-time-bank follow-up (2026-11-28): synthetic toy game completed by six_zeros in 19 turns; Mitsake decided 10 times, spent 335.80ms of 2,400ms, and had zero bank/cap overruns. Integration evidence only. Official Macondo seed 20297485 remains unreserved and gated by host reliability and rights. Continue asset-free local work; no promotion/default change.

Cached root ranker parity follow-up (2026-11-28): new native regression covered 35 tie/boundary cases against the legacy comparator; root-ranking deadline tests passed 3/3 in release mode. Integration retained, no default/champion change. Competitive gate unchanged.

2026-11-28 task routing: `ROOT_SUPPORT_COST_AUDIT` is closed. The cached one-pass union ranker is integrated, fresh fixed-budget root evidence and tie-boundary correctness are recorded, and natural toy-game clock accounting completes. Next competitive milestone remains fresh preregistered full-game total-thinking-time and strength confirmation against pinned Macondo v0.13.9 SIMMING. Do not prepare or launch the official seed until NWL23 processing rights and stable long-match hosting clear. Continue only a distinct, concrete local/seedless source-backed correctness or integration task in the interim; no M821 reuse, M874, champion/default change, or open-ended discovery.

2026-11-28 correctness continuation: fixed the zero-candidate SearchAgent/native panic found at `ranked[0]`; invalid support widths now fail clearly at constructor and both native APIs. Cached zero-width root ranking also exits without scanning. Python agent tests passed 6/6; native root-ranking tests passed 4/4. No restricted asset or benchmark seed used.
