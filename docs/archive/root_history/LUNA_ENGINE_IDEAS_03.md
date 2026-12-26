# Mitsake research batch 3 — direct competitive policy improvement

## Starting point

Recent results strongly constrain the next investment. M1258 spent roughly 12 times more thinking time for the same 38–42 record against Macondo 1.0.8. M1272 found no demonstrated gain from score guarding. M1277's external neural evaluator changed five of eight roots but lost 2.818 depth-two reference points per decision; M1279's 1,024 terminal local continuations found no W/D transfer. M1281's improved prediction error yielded zero net match-point gain. M1284 common-rack sampling went 25–55 versus the champion's 35–45 in the paired Macondo panel. M1285 fixed-beta multifidelity correction was worse than pure depth two at equal measured cost. M1286 could not establish a general association between proxy root regret and losses. M1287 found rare late omissions, but M1289's six-root replacement rule failed. These are closed routes, with the limitations in their own records.

M1290 stopped after 40 of 50 public bag-empty positions when a recorded move produced a terminal state and the exact solver correctly rejected that state. M1291 already defines the terminal-safe recovery. Complete and audit that work under its own fixed rules. Preserve the existing cohort designation, seeds, censoring, and embargo. It is not an independent replication. Do not launch another copy of M1291.

The accumulated evidence calls for a shift toward directly improving a playable policy under real game outcomes. Select one route below, based on the latest state. These are prospective hypotheses, not claims of strength or permission to change any live protocol.

## 1. Localize the strength gap with phase-specific policy substitution

**Priority: first new investigation after the active exact-endgame work.** M1286 and M1262 examined proxy regret and found no convincing broad explanation of competitive losses. M1126 found a large descriptive bingo-production gap in losses, but the subsequent leave and bingo diagnostics did not isolate a useful intervention. A direct intervention on complete games can establish which decisions are worth a deeper investment.

**Mechanism:** Play a controlled diagnostic in which Mitsake uses its champion for most turns, but a specified stronger external policy makes the decisions in exactly one public game phase. Keep the opponent identical across arms. This estimates the effect of replacing a policy segment, including later rack, board, bag and score consequences. It is an experimental hybrid, and its wins cannot be attributed to the stand-alone Mitsake engine.

**Implementation:** Reuse the legal action adapters and audited seat-swapped game harness. Select an actually runnable pinned teacher (for example Macondo 1.0.8 or Quackle Toronto) and a fixed opponent. Give the teacher only the acting player's legal information, enforce its clock, validate its moves, and record each activation. Use native champion decisions on nonselected turns. Prefer one phase first based on independent loss traces, such as midgame with a substantial bag remaining. If affordable, add a second disjoint phase in a subsequent registered comparison.

**Cheap falsification:** A separate two-game smoke must demonstrate the intended phase switch, identical control routing, legal teacher actions, resource accounting and terminal outcomes. A small fresh seat-swapped exploratory panel then checks whether there is meaningful activation and an obvious terminal W/D benefit worth confirming. Predefine activation, harm and continuation rules. Do not spend a full panel on a teacher that rarely changes choices.

**Comparison:** Champion-only versus champion-plus-teacher phase on matched initial deals, both seats, same opponent and fair actor clocks. Report match-point delta and paired-cluster uncertainty, spread, charged game-total time, switch counts, action overlap on comparable public states, and phase-specific tile/score/leave trajectories. A full teacher control is useful if already operational and affordable. Include ordinary positions; phase eligibility must never depend on future game results.

**Decision:** If the substitution yields a credible benefit, inspect its actual teacher-vs-champion differences in development games to select an original executable mechanism. If no phase effect can be detected, treat precision and activation explicitly; do not add another arbitrary bingo term. This differs from M1106's four frozen fixed-action roots, M1262's first-turn audit, M1286's reference regret, and M621/M867/M869's state-discovery policy portfolios. Verify any previous whole-game phase intervention before launching.

## 2. Use the already implemented stronger packages as a competitive reference

**Evidence:** S4 records M595 and M598 absolute SIMMING rung-clear results. M1060's E4+S8 budget96 candidate beat the champion 9–1 in ten local games at much higher realized thinking time. Important contrary evidence: M1076 lost relative match points against v0.13.9 Level5, M599 cross-opponent transfer was inconclusive, and M1126 uniform depth two did not clear Quackle advancement gates. M1258 already rejected uniformly increasing the six-root depth-one budget.

**Mechanism:** Test one exact historical coupled package, if its configuration is still runnable and has never been fairly compared to the current champion against the current pinned Macondo Zig 1.0.8 opponent. The intended contrast is a strong alternative search architecture versus production, including the useful historical wider support/trial scheduling together. It is not a new width parameter sweep.

**Implementation:** Recover the configuration from M595/M1060's freezes and check actual current support for `equity4_score8_budget96` in `agents.py`, native dispatch and endgame behavior. Verify whether the historical build is reproducible. Label any current-source reconstruction as such. Use M1258/M1272/M1284 audit and clock code.

**Cheap test:** A small independent legal clock/activation smoke proves the package actually runs with its intended work and without unsafe fallback. Run a short, prospectively registered same-opponent paired game screen, only if the historical and current-opponent evidence supports the specific question. Match actor clocks/hardware, use fresh clusters, record complete W/D/L, spread, actual charged times, actual completed work and phase activation; allow a prespecified stop for harm where policy permits.

**Decision:** If a coherent package has a credible game advantage, preserve its configuration and confirm independently under the adoption policy before improving its latency. If the exact package has already failed on this opponent or a new valid screen rejects it, close this route. Do not open another search grid. This gives direction to the work even if the result is negative.

## 3. Optimize a small policy directly against game outcomes

**Evidence:** Several local proxy improvements did not transfer to competitive games. M1185 generated local native-top-k self-play at a short-run estimate of 30,756 games/hour, fast enough to consider modest development datasets despite falling short of its original throughput target.

**Fundamentally different mechanism:** Direct policy optimization with terminal match points as the development objective. Tune a small, interpretable policy whose parameters correspond to a measured weakness from idea 1 or another valid diagnostic. Use simultaneous perturbation or comparable paired stochastic optimization to search a coupled parameter vector. This avoids needing a perfectly calibrated D2 or neural teacher. It does not require millions of games, a large network, or new cloud infrastructure.

**Implementation:** Expose a compact original evaluator in Rust or existing opt-in configuration, using two to four meaningful terms selected before training (for example own vs opponent opportunity estimates and a leave component). Use full legal candidate rankings and current game transitions. If a cheaper policy is used during development, verify that its perturbations change decisions in the actual SearchAgent too. Include multiple fixed competitor policies to reduce overfitting.

**Cheap falsification:** Run an independently seeded symmetric perturbation pilot. Check active parameter changes, the percentage of actions affected, terminal W/D/L differences, variance of paired differences and wall time. If there is no usable response at an affordable sample size, stop. Otherwise freeze a small total training budget, perturbations, update rule and validation protocol. SPSA can estimate a noisy multi-parameter direction with two perturbed objective measurements, but the objective here is discrete and noisy; its practical suitability must be measured, not assumed.

**Comparison:** Fixed baseline versus learned policy on separate development-validation clusters under comparable resources. Save the best according to the predefined validation rule once and evaluate on untouched external confirmation seeds. Measure match points, spread, actual game-total time, robustness against several policies and action changes. Keep training, selection and final evaluation seeds distinct. No repeated peeks at confirmation data. M867/M869 generated rare states from policy populations, M1265 and M1071 fit shallow value targets; they did not establish direct terminal-outcome optimization for this particular policy.

**Decision:** Pursue only measured improvements over the frozen initial policy outside training. Formal external comparison and champion adoption remain separate. If the direct signal is too noisy, report the required cost and redirect.

**Primary research:** James Spall, [Multivariate stochastic approximation using a simultaneous perturbation gradient approximation](https://www.jhuapl.edu/spsa/pdf-spsa/spall_tac92.pdf).

## 4. Train on counterfactual advantages from the current policy's trajectories

**Evidence:** M1279's neural-teacher roots failed terminal transfer. M1281 improved MSE but barely changed root choices and delivered no W/D gain. M1106's two forced actions on four views yielded continuation-dependent differences. M714/M1071/M1265 attempted previous value or pairwise distillation routes. The existing shallow teacher labels are a weak basis for repeating that model.

**Mechanism:** Collect states from play by the current policy (and subsequently from its tentative improved policy), then estimate the actual terminal advantage of a small number of alternative legal root actions using paired independently sampled worlds. Learn relative action advantage directly from these interventions. Concentrate the first batch on a phase where a playable replacement demonstrates value. This combines on-policy data aggregation with original local terminal outcome supervision, rather than imitating the Macondo value network or regressing already-rejected D2 proxies.

**Implementation:** Reuse `m1106_full_game_fixed_action_rollouts.py` and the applicable audited M1279 terminal rollout components. Candidate actions can come from current native rankings and permitted black-box engine recommendations. All continuation policies must play from legal actor public views. Split by game/seed cluster before constructing training rows or pairs, including repeated views; keep the final independent set sealed. Use modest original features and either a linear pairwise preference model or a tiny MLP in Rust after offline feasibility. Query the teacher legally as an external engine where permitted. Do not copy competitor implementation or retain incompatible assets.

**Cheap test:** On a few fresh development clusters estimate paired terminal W/D differences for champion-vs-alternative roots under two different continuation policies. Measure sign agreement across independent worlds, the fraction of useful labels, game-generation time and action coverage. Cost and reliable repeatable labels are prerequisites for training. If this fails like M1071, reject without building another model. If the signal is strong, collect a small batch, freeze the learner and compare with the unmodified champion on fresh roots/games. Report actual choice changes, match points, spread, uncertainty and full feature + inference time. Use data generated by the changed policy only in subsequent training rounds, never as its confirmation.

**Research:** Bertsekas, [Differential Training of Rollout Policies](https://web.mit.edu/dimitrib/www/Diftrain.pdf) on estimating relative continuation values, and Ross, Gordon and Bagnell, [A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning](https://arxiv.org/abs/1011.0686) on training with learner-generated state distributions. Neither paper establishes Scrabble strength. The information boundaries and stochastic continuation semantics must be enforced.

## 5. Test a return distribution rather than a fixed win-probability curve

**Evidence:** M1213's fitted three-parameter probit surface had significantly worse held-out log loss and Brier score than the frozen baseline. The search already includes spread, empirical W/D objectives and risk variants; repeated changes to those fixed scalar functions have not established a robust gain. M1122/M1243 absolute value models also failed.

**Mechanism:** Estimate a conditional distribution of the remaining score differential from fresh terminal local trajectories, using phase, current margin, tiles remaining, public board/rack features and actor perspective. The empirical terminal W/D value is the probability mass on wins plus half of draw mass after adding the current score. A compact distribution model can learn skew, concentration and tails that a fixed probit or expected-spread objective misses. Use a simple conditional empirical CDF or small ordered quantile model before considering a neural architecture.

**Implementation:** Reuse legal self-play trajectory tools (M1185/M1122) and the existing native leaf-value interface only after verifying the precise state convention. Condition on public information available at the evaluation point; account for unknown draws with marginalization or legal sampled worlds at runtime. Train separately from all final action comparisons. Check monotone CDF/quantiles, terminal point masses, ties, perspective, and clipping on toy states.

**Cheap test:** Establish on fresh game clusters whether a compact distribution predicts held-out terminal margins and W/D mass better than the frozen existing win-probability baseline, including leading/trailing late phases and calibration. If the model cannot activate different legal root choices at realistic cost, stop. If it is predictive, use it to value independent sampled afterstates for fixed legal root candidates. Compare selected-action terminal W/D utility on fresh paired worlds with both spread and current W/D evaluation. Report complete runtime and uncertainty. Avoid tuning on M1213 or M1243 groups. A predictive-only gain is insufficient.

**Decision:** Only integrate when it improves decisions under held-out continuation and passes external evaluation. This is a distribution of terminal returns conditional on state, not another empirical D2 win-count or CVaR tuning.

**Primary research:** Bellemare, Dabney and Munos, [A Distributional Perspective on Reinforcement Learning](https://arxiv.org/abs/1707.06887), and Dabney et al., [Distributional Reinforcement Learning with Quantile Regression](https://arxiv.org/abs/1710.10044).

## 6. Bound the exact-endgame opportunity before optimizing the solver

**Priority:** conditional on M1291's registered result. M1267 had only seven paired exact proofs and zero demonstrated W/D category misses. M1221's earlier outcome-action route found no category improvement and failed practical wall limits. M1291 expands the current public-state audit and correctly settles already-terminal continuations.

**Mechanism:** If and only if M1291 meets its advancement gate, classify the demonstrated categories of misses (dispatch threshold, no-play/pass handling, unresolved root choice, or wall/dedup/order). On separate development positions, record certified score bounds per relevant legal root. A bound that proves a win/draw/loss can be sufficient for a decision even if exact maximum spread is still unknown. Seek the smallest cause-specific implementation that can produce a valid certificate or fix the confirmed dispatch defect. This needs a distinct mechanism versus EX-235 bound-aware transpositions, M1219–M1221 outcome-only solving, and the previously closed PVS/MTD(f)/streaming/threshold families.

**Cheap test:** Reproduce the root-category error on a minimal independent legal position, verify known-rack reconstruction solely from the bag-empty public inventory, and compare against an independent or longer-budget exact oracle on tractable development fixtures. For any new proof mechanism, check that bounds contain exact values, and that a certified action preserves the proven best category. Terminal settlement, timeouts, scoreless turns and blank racks need coverage. Count completed proof pairs, category flips, censored states and true end-to-end time under the same declared actor clock.

**Decision:** Fix a demonstrated cause and hold it out independently. If M1291's advancement gate fails, close this route as registered; censored cases do not establish strength or justify threshold retuning. Select a different family rather than forcing another solver experiment.

## 7. Remove expensive Python crossings from local self-play when they dominate

**Evidence:** M1185's four-process throughput probe produced 120 games and 2,891 post-move records in about 14 s. Its runner uses Python `Game`, public views, native top-K per move, and Python row construction. Existing Rust `GameSnapshot` and native `apply_play`, `apply_exchange`, `apply_pass` provide a potential native execution surface.

**Hypothesis:** A native self-play loop that runs complete games and emits compact records in batches could make training and paired action interventions inexpensive enough for ideas 3–5. This is a training and experimentation capacity improvement, and must justify itself via an actual downstream use.

**Implementation:** Profile existing self-play time into generation, transition, Python/Rust boundary, serialization and startup. If overhead is substantial, prototype an opt-in Rust batch function that reuses native rules and GADDAG. Freeze initial racks, exact bag and per-policy random choice streams for parity. Audit the actor-public information boundary even if the simulator internally knows the full world. Do not leak hidden data to training features. Preserve existing Python reference semantics for exchanges/pass/terminal adjustment. Check older M1102/M1122 and M1185 tools for existing native execution before adding another runner.

**Cheap test:** Use explicit legal deals and deterministic policy choices to replay short complete games against Python, including blanks, exchanges and scoreless termination. Then compare the same native top-K policies, game counts, worker count, initial deals and output record schema on a small warmed throughput run. Report games/sec, action/score/terminal parity, peak memory, CPU and file size. If move generation dominates and the proposed interface cannot save meaningful time, stop.

**Decision:** Retain the scoped engineering improvement after applicable correctness checks only if it materially reduces the cost of producing the specific training or counterfactual corpus. Build that corpus next and measure candidate improvement. A higher self-play speed is not itself a strength result.

## 8. Profile and, if material, remove serial KLV2 access in multiworker evaluation

**Evidence from current source:** `mitsake/scrabble_native/src/klv2.rs` stores its read-mostly table in a global `Mutex<Option<Klv2State>>`. `leave_value_macondo` acquires the mutex and performs the lookup while the guard is held. `evaluate.rs::leave_value` uses this path when the table is loaded. Native scoring and candidate generation may therefore serialize on a common table in a multiworker workload.

**Mechanism:** A stable read-only table snapshot per decision or self-play batch can avoid repeated exclusive access and permit concurrent lookups. The actual benefit is unknown. First inspect history (including any earlier KLV stack-lookup or lock work) and here-and-now call paths; many max-score rollout stages do not need KLV per legal play.

**Cheap test:** Profile real full-decision and training workloads under 1 and 4 workers using the loaded official KLV fixture. Measure lookup frequency, time/wait share and throughput. If insignificant or prior identical work was rejected, close. Otherwise implement a minimal Rust snapshot/read-sharing path with precise lifetime and invalidation when lexicon/table changes. Verify exact values including empty/missing leaves, blanks, load/clear, repeated lexicon changes and concurrency, plus identical move ordering/root identities, completed work, action and score parity. Match CPU/threads and frozen worlds; alternate timing orders and report end-to-end wall/CPU and uncertainty.

**Decision:** Keep only a correctly verified improvement. Use saved time for a measured stronger workload or idea 7. Avoid changing champion evaluation from a microbenchmark. This is distinct from table lookup allocation optimization or trial-inner cross-mask hoisting if those did not remove this exclusive-access path. Respect restricted local lexica and leave assets.

## Execution order and resource discipline

- Finish M1291 or any newer active registered work. Follow idea 6 only if its existing decision permits it.
- The first new high-information experiment is idea 1. If the teacher substitution is infeasible, or a valid existing phase intervention has already answered it, use idea 2 if it meets its independent-evidence conditions. A concrete positive phase signal makes ideas 3 or 4 substantially better motivated.
- Use ideas 7 and 8 as enabling engineering only where profiling shows they reduce the cost of a selected research program. Idea 5 is a distinct evaluator hypothesis with its own small falsification test.
- Use fresh development data, fixed eligible-state rules and prospective comparisons. Record actual activation, legal actions, unique roots, completed work, terminal status and actor clocks. Treat matches with different trajectories as paired by initial deal/seat, not as identical draws after divergence. State uncertainty at the seed-cluster level.
- M1288 exposed missing SciPy/Torch in the current venv. Verify exact environment readiness when a selected learner actually needs those packages, and use authorized local dependencies or simple alternatives. Resolve baseline failures according to the existing policy, without deleting/skipping tests. Run the actual runner and analysis path on excluded smoke fixtures before official seeds, including direct terminal transitions, failure exit propagation and clock reporting. Apply recovery only under prospective rules.
- Do useful engineering in bounded assignments. Preserve registered gates, fresh official seed lifecycle, legal/data restrictions, and scoped Git staging. Keep the current production champion until an authorized adoption result. Use direct external W/D game comparisons for strength claims and give credible findings rapid independent tests.
- This is a prioritized menu. Avoid another long series of small proxy experiments that changes no runnable engine behavior. Aim for one decisive result or a useful implementation per cycle. Use local scripts for deterministic monitoring and aggregation, and provide brief status only when evidence changes a decision.
