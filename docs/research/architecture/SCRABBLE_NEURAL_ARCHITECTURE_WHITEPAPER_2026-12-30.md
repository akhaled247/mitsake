# Mitsake Neural Reset Whitepaper: Low-End Learned Evaluation First (Revision 2.1)

**Date:** 2026-12-30  
**Revision:** 2.1 — review-response patch for the THOROUGH review of Revision 2  
**Status:** Proposal only; **no `neural-reset` branch, engine reset, or M1–M5 work is authorized yet**.  
**Scope:** Reset architecture, paper viability, compute/power accounting, and staged gates for Scrabble.

## 0. Changes from Revision 2

This revision preserves the Option H-first pivot but fixes the review's remaining blockers before
any branch work:

1. **Evaluation compute is budgeted:** head-to-head duplicate pairs for internal comparisons
   (2 games/cluster instead of 4-game anchor panels), explicit core-hour/wall-hour tables,
   faster dev clocks, predeclared sequential/alpha-spending options, and variance-efficient
   continuous spread screening with MP confirmation explicitly sized.
2. **KLV2 is treated as an experimental factor, not silently banned:** M-1 confirms current
   baseline KLV2 use (verified in code: `evaluate.leave_value`/`klv2_leave` on NWL23). Two
   labeled tracks: (a) fair local ablation where both baseline and Option H use identical KLV2
   access, and (b) clean-room track with no KLV2 on a legally cleared open lexicon (repo has
   ENABLE1 + attribution; license review pending).
3. **Phase 1 locks one model order:** ridge/bilinear linear evaluator first (cache-resident,
   ≤200 KB), compact int16 NNUE second only if the linear model plateaus; no dense MLP/CNN at
   leaves without evidence. Call site is fixed: M2 primary is **root action scoring Q(s,a)**
   over generated legal candidates with feature-extraction time included.
4. **Statistics are corrected:** "Known wall" becomes "Inconclusive (historical panels
   underpowered; M-1 pending)"; `~9.3` MDE is corrected to **percentage points of win rate**;
   M-1 must report all 18 trials with multiplicity/winner's-curse analysis.
5. **Phase 2 algorithmic defects are fixed:** rack-conditioned backward/proposal particle
   sampling (no bingo particle death), per-particle bag history on exchanges, explicit
   SO-IS-MCTS chance-node widening/draw abstraction, and in-process cancellation threads (no
   inference-process IPC on the latency path).
6. **Phase 1 completeness:** pre-endgame features, pass/exchange encoding, quantization plan,
   checkpoint/rollback, thread pinning, timeout fallback, action-value vs state-value cleanup,
   and distributional-to-search backup rules are moved into Phase 1 itself.

**Verified repository facts used below**
- Current machine is CPU-only: AMD Ryzen 7 PRO 8840HS (8 physical cores / 16 logical threads),
  28 GB RAM, Radeon 780M iGPU, `torch 2.14.0+cpu`, CUDA unavailable. iGPU ROCm/Vulkan is out of
  scope; this APU is mid-tier, not a low-end claim target.
- Existing Rust modules include `movegen.rs`, `gaddag.rs`, `endgame.rs`, `fast_endgame.rs`,
  `bag_empty_id_exact.rs`, `search.rs`, `ismcts.rs`, `mccfr.rs`, `board.rs`, `evaluate.rs`,
  `rules.rs`, etc. `ismcts.rs`/`mccfr.rs` are referenced by `lib.rs` and at least one opt-in
  test; their production maturity/parity is **unverified** and is an M-1/M0 item.
- Current Protocol P panel design: candidate and control arms each play Macondo Zig v1.0.8 +
  NWL23 at 5 s/250 ms, 2 seat-swapped games per arm per seed (160 clusters = 320 games/arm,
  640 total). This is an anchor design, not head-to-head; internal comparisons should use
  head-to-head 2 games/cluster.
- Provisional 18 Tier-2 failure summaries: 9 parse MP deltas (mean +0.0069, median +0.0125,
  6 positive/3 negative) and 12 parse spread deltas (mean −0.87, median +1.56, 7 positive/5
  negative); older summaries lack metrics and must be extracted from raw panel JSONs in M-1.
  The top MP point estimate (+0.0578) is near the expected maximum from 18 null trials at
  SE≈0.033 (+0.059), so it cannot be treated as evidence of a real edge without M-1
  multiplicity analysis.

## 1. Executive Summary

**Recommendation:** open **only M-1 (diagnostic/legal/licensing/baseline audit)** and M0
(reuse/verify the Rust core and measure baseline throughput). Do **not** open the M1–M5 neural
branch until M-1 fixes the KLV2/model/statistics questions.

If M-1 supports a reset:

- **Phase 1 (Option H)** is the only implementation path initially: a cache-resident
  ridge/bilinear Q(s,a) evaluator over public features inside the existing fast Rust classical
  search/simulation. A compact int16 NNUE is the second model only if ridge plateaus.
- **Phase 2 (Option G)** is conditional: only after Phase 1 beats the classical baseline in a
  powered head-to-head panel and ablations show an evaluation/search ceiling. It uses
  SO-IS-MCTS with fixed particle/proposal belief updates, exact endgame ordering only, and a
  compact neural model justified by measured CPU budgets.

**Paper viability:** a positive Phase 1 gives a credible systems/low-end-CPU empirical paper;
Phase 2 raises novelty substantially if it produces full-game gains; otherwise the honest
output is a negative-results/methods paper, not a strength claim.

## 2. Scrabble as a CS Problem

| Property | Implication |
|---|---|
| Two-player zero-sum imperfect information | Hidden opponent rack and bag order; exact posterior intractable (~10^9 labeled initial racks); use particle beliefs and public-information policy. |
| Stochastic chance | Belief-weighted worlds, variance-reduced training targets, and explicit bag/exchange dynamics. |
| Huge branching factor | Fast Rust move generation plus candidate scoring/ranking; never raw-move softmax. |
| Hard rules | Lexicon/board/cross-word/hooks/blanks/exchange/pass/challenge/6-scoreless-turn/seat-swap rules are deterministic constraints. |
| Long horizon/high variance | Distributional/quantile value and calibration; avoid single-sample scalar overfitting. |
| Phases | Opening/midgame, **pre-endgame** (bag≤7; rack tracking/tile blocking/out-in-two), bag-empty exact endgame. |
| Low-end CPU target | Cache-resident tiny models, Rust inference, fixed threads/power profile; no GPU at play time. |
| Restricted assets | NWL23/KLV2 local-only; ENABLE1 present with attribution but license clearance pending. |

Prior-work correction: **Brian Sheppard** created Maven (Scrabble); **Matt Ginsberg** created
GIB (Bridge). A focused Scrabble/word-game AI literature check remains required before any
novelty claim.

## 3. Architecture Choices and Paper Viability

| Option | Strength outlook | Feasibility (CPU-only) | Paper viability |
|---|---|---|---|
| A. Classical search/heuristics (current direction) | **Inconclusive**: historical 160-cluster panels are underpowered; 18 Tier-2 failures not yet diagnosed | High (existing code) | Low/medium: negative-results or methods only |
| B. Pure supervised CNN/DNN move predictor | Weak without search | Low–medium | Low |
| C. Perfect-info AlphaZero/MuZero clone | Wrong POMDP/chance model | Medium | Low |
| D. Vanilla RL (PPO/DQN) on raw moves | Sample-inefficient | Very low | Low–medium |
| E. Pure CFR/NFSP/ReBeL | Right theory, expensive | Low initially | High risk/high novelty follow-up |
| F. LLM/token policy | Slow, expensive, weak legality/geometry | Low | Low |
| **H. Cache-resident tiny learned evaluator inside fast classical search** | Best first test; isolates evaluation gain; ceiling unknown | **High** on current CPU | Medium–high if Pareto/ablations land; mandatory baseline |
| G. Belief-aware SO-IS-MCTS + compact neural ranker/value/opponent model | Higher ceiling after H plateau | Medium, conditional | High conditional; high engineering risk |
| G′. 5–20M board CNN at every leaf | Unproven; fails CPU latency/throughput | Low | Not recommended |

**Decision:** H first; G/G′ only after H passes M3 and ablations. No 5–20M leaf CNN is approved.

## 4. M-1 Prerequisite Audit (M-1 may proceed immediately; 3–5 days)

No branch work before M-1 produces:
1. **Failure post-mortem of all 18 Tier-2 failures** from raw panel JSONs/artifacts: per-panel
   MP/spread, SD, MDE, sign/magnitude, clock/audit anomalies, and multiple-testing/winner's
   curse analysis. Do not classify the outcome as a "wall" or "real hidden edge" before this.
2. **Baseline inventory:** verify current classical Mitsake roadmap:
   - KLV2 usage is real (`evaluate.leave_value` calls `klv2_leave` on NWL23); document every
     baseline path that uses KLV2/heuristic leave fallback.
   - Measure current Rust throughput on Ryzen 7 PRO 8840HS: legal moves/s, movegen latency,
     2-ply simulation/s, search latency/move, memory; benchmark 1-thread and fixed-N-thread.
   - Record baseline MP/spread vs Macondo Zig at 5 s/250 ms from existing fresh artifacts
     (recent control arms ~0.36–0.45 MP in cited panels; verify before using as fact) and
     clarify what "M3 beats classical baseline" means vs. "competitive with Macondo."
   - Audit `ismcts.rs`/`mccfr.rs` maturity and parity; decide reuse vs. prototype for Phase 2.
3. **Protocol freeze:** lexicon(s), challenge rule (engine-vs-engine legal GADGAG play assumes
   no phonies; void/double immaterial unless human/bluffing is in scope; document and freeze),
   six-scoreless-turn rule, seat-swap/pairing, and bag/RNG coupling. Define exactly what one
   cluster is and whether common random numbers couple bag draws between arms.
4. **Legal/licensing:** verify NWL23/KLV2 local-use terms, ENABLE1 license, Macondo/Quackle log
   use terms, and whether trained weights can be released; no external engine logs or
   restricted tables enter training/release until cleared.

## 5. Phase 1 (Option H): Cache-Resident Tiny Evaluator + Classical Search

### 5.1 Scope and call site (locked)

- **Model order:** **#1 ridge/bilinear linear model** over public features is the primary
  model (flat Rust arrays; model ≤200 KB; cache-resident; target ≤5–10 µs per candidate
  evaluation including precomputed features). **#2 compact int16 NNUE with incremental
  accumulator** (≤256–512 KB, target ≤10–20 µs) is allowed only if #1 plateaus and passes
  multi-core throughput tests. Dense MLP >100K params is not approved without a separate
  latency/sample-size case.
- **Call site:** M2 primary is **root action-value Q(s,a) ranking** over generated legal
  candidates (including pass/exchange) to order/prune candidate simulations in the existing
  Rust classical search; exact feature-extraction time is included in the latency budget.
  A leaf state-value V(s′) model (e.g., 1-ply/2-ply simulated reply leaves) is a separate
  M3 configuration only after root-only passes and exact call counts/latency are measured;
  if added, specify the opponent rollout policy and leaf-call budget. Never hide call-site
  ambiguity in "leaf evaluator."
- **Feature/execution budget:** per candidate, benchmark feature extraction + inference at
  batch=1 and batch=K; vectorize across features; cache root board features; measure 8
  concurrent games to expose L3/DRAM contention. If the budget fails, reduce model/features
  rather than move the goalposts.
- **Exact endgame:** unchanged exact Rust solver; Phase 1 learned scores may order root moves
  only and must never prune exact search. Contract: `bag_empty` exact path returns exact solve
  or reports deadline interruption; classical heuristic fallback on clock reserve.

### 5.2 Features, phases, and action edge cases

Public information only: board geometry/premium/cross-checks/hooks/lanes, scores, turn, bag
count, own rack/unseen counts, move history summary, phase indicators.

- **Pre-endgame (Phase 1):** bag 1–7 indicators, known unseen tile counts/rack tracking,
  tile-blocking/out-in-two opportunity features, bag-empty transition; not deferred to Phase 2.
- **Pass/exchange encoding:** explicit action-type one-hot, exchange tile-count/size,
  `is_pass`, `is_exchange`; spatial placement/board-geometry fields are zero/dummy for
  exchanges/passes (documented), and scoring features use legal scoring rules.
- **Q(s,a) features:** immediate score, bingo bonus, leave value (see KLV2 tracks), cross
  score, hooks/extensions, board exposure/openness risk, exchange size/tiles, tiles placed,
  phase/clock; keep feature definitions in a frozen schema file with tests.
- **Action/state distinction:** Q(s,a) ranks root actions; V(s′) if later used scores post-move
  states after a fixed opponent rollout policy. Do not mix them in one head without labels.

### 5.3 KLV2 two-track policy (required to avoid confounded M3)

Current code uses KLV2 leave values on NWL23 (`evaluate.leave_value`/`klv2_leave`). Therefore:

- **Track A — fair local ablation:** baseline and Option H use identical KLV2 access (where
  available locally); this isolates neural board/risk/action features from leave-table access.
  Local-only, no release of KLV2 or dependent artifacts without legal clearance.
- **Track B — clean-room reproducible:** neither baseline nor Option H uses KLV2; use public
  tile-count/heuristic features and learn/bootstraps leave value via explicit simulation
  counts (state the rollout/self-play count; 10^4–5×10^4 games alone is insufficient for
  thousands of 3–6 tile leaves). Use ENABLE1 only after license confirmation; otherwise label
  local-only reproduction and do not make open-reproducibility claims.
- M3 reports both tracks separately; Track A cannot support a clean public reproducibility
  paper by itself. If Track B cannot be legally cleared, publish methods/code with local-only
  NWL23 caveat and no restricted assets.

### 5.4 Training, data, and model governance (CPU-only)

- **Hardware/budget:** CPU-only, 8C/16T; budgets stated as **core-hours and wall-hours
  separately**. M1 data generation + M2 model sweeps: provisional cap **≤96 core-hours total
  M2, ≤4 model sweeps, ≤7 calendar days**; M1 data target **≥20,000 games** (locked floor,
  not 10^4–5×10^4 range) generated by a predeclared policy mix: classical self-play recent
  checkpoints (with epsilon/exploration), heuristic archetypes (greedy score, defensive
  blocker, bingo hunter, exchange-heavy), and occasional noisy/randomized moves to cover
  pre-endgame/exchanges. If external-engine logs are cleared, label and include them as a
  separate data source; otherwise self-play only.
- **Labels/cost:** outcome margin/win labels; optional variance-reduced multi-world labels
  with explicit multiplier W (cost counted in M1 data generation; no silent W× blowup).
  Split by game/seed, not turn, for held-out validation.
- **Storage:** budget ≤20 GB for 20K games of compact state/action features (top-K candidate
  features, compressed binary/Parquet); log estimated bytes/turn in M0; rotate raw logs.
- **Overfitting thresholds:** ridge/linear regularized first; cap parameters relative to
  independent games; held-out calibration/ranking gate: ≥1% relative improvement in
  Brier/quantile pinball and ≥0.5% top-1/NDCG ranking vs. heuristic, with no calibration
  degradation; else stop/pivot at sweep cap.
- **Checkpoint/rollback:** hash datasets/checkpoints/configs, keep manifest, retain best
  classical baseline checkpoint, reject non-reproducible/poisoned batches, support rollback.

### 5.5 Quantization, threading, and timeout safety (Phase 1 included)

- Linear/int16 NNUE implemented natively/quantized from the start; if a float MLP is ever
  approved, specify PTQ calibration + QAT fallback triggered by ranking/calibration loss
  beyond predeclared tolerance; re-run legal/parity/strength after quantization.
- **Threads:** pin to 8 physical cores (SMT optional); partition search/inference threads;
  avoid oversubscription; benchmark fixed 1-thread and N-thread configs on this APU with
  locked power profile/thermal pacing. No ROCm/Vulkan iGPU path.
- **Timeout:** explicit decision reserve; non-blocking cancellation checks in Rust/inference
  loops; fallback to classical heuristic within the clock; never overrun.

### 5.6 Distributional-to-search backup rule

Score actions with direct predicted expected margin and predicted win probability; when using
a quantile distribution, compute **win probability per world/path** first and average those
probabilities (never Jensen-convert an averaged margin into win probability). Predeclare
risk policy: expected margin primary for spread play; win probability / variance-aware utility
in late-game behind/ahead states; log both.

## 6. Phase 2 (Conditional): Belief-Aware Neural Search (Option G)

Enter only after Phase 1 passes M3 and ablations show remaining gap is evaluation/search.
Lock **SO-IS-MCTS** (single-observation information-set MCTS) on a shared information-set
tree with belief-weighted coherent worlds and canonical chance handling; no mixed
PIMC/expectimax substitution.

### 6.1 Corrected belief/particle specification

- Particle representation approximate posterior over hidden rack + bag state, not exact.
- **Backward/proposal belief update:** when opponent plays visible tile multiset `u_t`,
  condition on `u_t`: fix played tiles as held, sample the kept `7−|u_t|` tiles from the
  remaining unseen pool, and weight by prior × approximate rack-conditioned likelihood
  `P(a_obs | r_opp, s_pub)`; approximate partition over a budgeted legal candidate set.
  This prevents ESS=0 particle death on multi-tile plays/bingos.
- **Per-particle bag ancestry:** each particle carries its own bag multiset/an unseen-pool
  state; exchanges return unobserved tiles to that particle's bag and update its likelihood;
  no single global unseen distribution after exchanges.
- **ESS/resampling/tempering:** track ESS; stratified/systematic resampling below threshold
  (e.g., N/2); likelihood tempering; cap particle count under clock.
- **SO-IS-MCTS chance nodes:** explicitly use progressive widening/draw-multiset abstraction or
  determinization-tied chance sampling; never enumerate ~10^5+ labeled draw combinations.
- **Threading:** in-process worker threads with atomic cancellation flags and per-batch
  deadline checks; no separate inference process/IPC on the latency path.
- **PublicView:** public inputs only for inference/search/candidates; isolated offline
  variance-reduced multi-world targets are permitted for training with separate tests proving
  no hidden field enters deployed inputs. Exact endgame ordering only as in Phase 1.

### 6.2 Neural model (conditional)

Compact board/state/candidate model (CNN/axial-attention only after measured CPU budget;
shared root-board embedding memoized across worlds; candidate encodings cached; batch=1/K
latency measured; int8 PTQ/QAT as above). Heads: distributional margin + win probability
(consistency loss), candidate ranker, rack-conditioned opponent/reply policy/value.
RL league only after Phase 1/M4 gates; held-out archetype suite (greedy-score, defensive
blocker, bingo-hunter, Macondo-style simulation, league checkpoints) replaces intractable
exploitability; versioned replay/checkpoints/rollback; no GPU/paid compute without explicit
budget.

## 7. Evaluation, Power, and Compute Budget

### 7.1 Cluster definition, coupling, and metrics
- A cluster = one seed producing two seat-swapped games per arm; head-to-head internal
  comparison uses **2 games/cluster total** (not 4-game anchor panels). External Macondo
  anchor panels (4 games/cluster) are for final external validation only; use head-to-head
  Mitsake-vs-Mitsake for dev/ablations.
- Define bag/RNG coupling: use common random numbers for board/rack/bag draws where legal and
  document exactly; measure empirical paired SD; M-1 reports pairing details.
- Metrics: primary for internal variance-efficient screening = paired continuous spread
  (mean delta/CI); external confirmation predeclares MP primary with sample size sized for
  target effect (recognize dichotomizing continuous spread costs ≈π/2 more games). Report
  both plus activation, clocks, calibration, model/hardware metrics.

### 7.2 Formal power and core-hour budgets
At paired spread SD≈78 and MP SD≈0.42 (from prior panels; M-1 verifies), two-sided 5%,
80% power (`n ≈ (2.80·SD/δ)^2` clusters):
- MP +0.03 → ~1,540 clusters; +0.05 → ~550 clusters.
- Spread +10 → ~477 clusters; +15 → ~212 clusters.
- 160 clusters detects only ~0.093 MP (~9.3 **percentage points of win rate**) or ~17 spread.

Budget examples (calibrate actual seconds/game in M0; 2 games/cluster head-to-head):
- Dev screen (0.5–1 s/decision, 477 clusters for +10 spread): ~954 games × ~30–60 CPU-s/game
  ≈ 8–16 core-hours (~1–2 wall-hours on 8 cores), excluding overhead.
- Confirmation MP +0.03 at 5 s: ~3,080 games × ~150–240 CPU-s/game ≈ 130–205 core-hours
  (~16–26 wall-hours on 8 cores). Spread +10 confirmation ≈ 950 games ≈ 40–63 core-hours.
- Pareto 15 s point: recalculate after M0 throughput; likely hundreds of core-hours—so
  predeclare caps and use sequential/alpha-spending/pilot design before committing.
- Use predeclared group-sequential/SPRT/alpha-spending futility bounds (e.g., O'Brien-Fleming
  style) on dev/confirmation where appropriate to cut average cost; never stop post hoc
  without a predeclared rule. No confirmation panel starts without an approved core-hour/
  wall-hour budget.

### 7.3 Hardware/baseline facts
- Target machine: Ryzen 7 PRO 8840HS 8C/16T, 28 GB RAM, CPU-only (CUDA unavailable); this is
  mid-tier, not the low-end claim. Lock power profile/thermal pacing; benchmark 1 and fixed-N
  threads; later test a named lower-end CPU before any low-end claim.
- Current baseline provisional reference: recent 5 s/250 ms control arms vs Macondo roughly
  0.36–0.45 MP (exact values/SDs in raw panel JSONs; M-1/M0 records them); historical M1372
  49.35% is a different clock/config, not current baseline. M0 measures throughput and
  reproduces a reference panel before training.

## 8. Milestones, Gates, and Stop Rules

| Milestone | Work | Explicit gate / cap |
|---|---|---|
| **M-1** (3–5 days) | 18-failure full audit; Rust module audit; KLV2/lexicon/license inventory; baseline/failed-panel stats; rules/coupling freeze | Written taxonomy + full stats + legal/rules decision; if a bug found, fix before ML; no branch before this |
| **M0** | Reuse/verify Rust rules/movegen/endgame/panel harness; measure baseline NPS, legal moves/s, 2-ply sims/s, latency, memory, reference panel | Parity/clock tests pass; measured throughput & baseline budget signed; 1 vs N-thread numbers |
| **M1** | Self-play/public dataset + feature pipeline (pre/post exchange/pass encoding, pre-endgame features), versioning/rollback | ≥20,000 games within budget; storage ≤20 GB; hidden-info leakage tests; policy mix fixed; hashes/manifest |
| **M2** | Ridge/bilinear Q(s,a) primary; optional int16 NNUE #2 | Goal: ≥1% Brier/pinball & ≥0.5% top-1/NDCG vs heuristic, calibration no worse; model ≤200 KB (NNUE ≤512 KB), eval ≤5–10 µs (NNUE ≤20 µs, feature included); total ≤96 core-hours, ≤4 sweeps, ≤7 days; stop/pivot if not met |
| **M3** | Integrate root Q(s,a) ranking into classical search; matched-clock dev panels; exact endgame untouched | Dev head-to-head powered panel (lock δ before seeds; provisional +10 spread / 477 clusters at 1 s) beats baseline; then external Macondo panel only if confirmed; no Phase 2 before this |
| **M4** (conditional) | Phase 2 belief/SO-IS-MCTS/neural model only after M3+ablations show search/eval ceiling | Belief likelihood/ESS tests pass; SO-IS-MCTS call-site/chance widening; CPU latency gate; ablation gain over H; else stop |
| **M5** (conditional) | RL league/Pareto confirmation | Powered predeclared confirmation + named-hardware Pareto; else fallback negative-results paper |

**Stop rules:** no Phase 2/RL if M2/M3 fails; do not silently expand budgets beyond stated
core-hours/wall-hours; no external GPU/paid compute; no claim from underpowered panels.

## 9. Paper Viability and Publication Constraints

- **Phase 1 success:** compact learned evaluator + CPU Pareto + clean ablations + reproducible
  protocol = credible empirical/systems paper (moderate novelty; strongest if Track B or
  combined track has clear low-end Pareto and statistical rigor).
- **Phase 2 success:** belief-aware compact neural search with SO-IS-MCTS/particle/proposal
  updates + distributional value + full-game Macondo evidence = high-novelty paper if
  results hold; must report negative/positive ablations and held-out archetype suite.
- **Fallback:** full 18-failure post-mortem + rigorous Option H negative result + harness/
  methodology = negative-results/reproducibility workshop or arXiv paper; do not oversell
  strength or low-end claims.
- **Release:** no NWL23/KLV2/restricted assets or unlicensed weights; citation/claim verification
  and human oversight remain mandatory; no automated writing tool substitute for validation.
- **Removed:** PaperOrchestra discussion is omitted from this architecture proposal.

## 10. Open Owner Decisions (blocking M1 onward)

1. Approve M-1 only now, or also M0? (Recommend M-1 first, then M0 baseline measurement.)
2. Confirm legal/licensing status for KLV2/NWL23, ENABLE1 open track, and Macondo logs;
   choose Track A + Track B scope.
3. Approve CPU-only budgets (≤96 core-hours M2 etc.) and confirm whether any external GPU
   training budget is authorized (currently none).
4. Approve target effect δ for M3 dev/confirmation and formal sequential/power protocol.
5. Confirm baseline meaning: beat classical Mitsake is sanity gate; Macondo competitiveness is
   the external research claim.
6. Confirm whether pre-endgame and exchange/pass feature work is in M1 scope (proposed yes).
