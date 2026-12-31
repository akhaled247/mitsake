# Mitsake Neural Reset Whitepaper: Low-End Learned Evaluation First (Revision 2.2)

**Date:** 2026-12-30  
**Revision:** 2.2 — resolves the five Major findings from the ACCEPT-WITH-RESERVATIONS review of Revision 2.1  
**Status:** Approved M stages; **Option H Phase 1 HALTED 2026-12-31** per M2b Step 0 predeclared exit rule (owner accepted Step 0 evidence; no M2b Steps 1–2, no M3, no further cycles without explicit owner re-approval).  
**Scope:** Reset architecture, paper viability, compute/power accounting, and staged gates for Scrabble.

## 0. Changes in Revision 2.2

1. **M1/M2 target recipe and model heads locked:** candidate-level Monte Carlo labels with exact
   K=16, W=8, 50,000 sampled positions from 20,000 self-play games; ridge/Huber expected-margin
   head + L2-logistic win-probability head with calibration; quantile/pinball removed from
   Phase 1; explicit parameter-DOF cap, storage cap, and core-hour budget.
2. **Shortlist recall and search integration fixed:** M-1/M0 measure classical root shortlist
   recall and deep-search headroom; Phase 1 locks **Option 1** — Q(s,a) ranks/prunes to fixed
   K and reallocates the same simulation budget; final move is the existing classical
   simulation winner among evaluated candidates (no direct Q blending). A tuned classical
   shortlist-weight baseline is required; if shortlist headroom is absent, M3 target/plan
   pivots rather than chasing an unreachable +10 spread.
3. **External confirmation accounting corrected:** head-to-head panels (2 games/cluster) are
   distinguished from Macondo-anchor panels (4 games/cluster); both core-hour tables are
   explicit, CPU-seconds include both players/threads, and M0 runs a 50–100 cluster
   head-to-head pilot to measure the true H2H paired SD instead of reusing anchor SDs.
4. **Track A/B budgets and Track B bootstrapper defined:** Track A runs first; Track B is gated
   on M-1 license/ENABLE1-Macondo compatibility and separately budgeted. Caps are per executed
   track, not silently doubled. Track B learns additive + pairwise tile leave values from a
   specified simulation-rollout bootstrapper.
5. **Phase 2 particle memory fixed:** kept-vs-drawn SMC propagation retains the particle's
   prior kept rack; exchange subsets are sampled per particle; backward pool resampling is
   only an ESS-zero rescue.
6. **Minor fixes:** N=9 null-max/missingness correction (P(max≥+0.0578)≈31%; M-1 audits why 9
   summaries lacked MP); cached root features vs per-candidate timing clarified; bilinear
   effective DOF ≤5,000; storage pins K=16; Section 1 approval scope matches M-1-only;
   ENABLE1/Macondo compatibility and exact-endgame edge cases added to M-1/M0; thermal/clock/
   power logging; opponent-mix ratios; action-type feature masks and drift tests.

**Prior Revision 2.1 changes retained:** Option H tiny-evaluator-first; KLV2 Track A/B;
core-hour/wall-hour budgets; statistical wording fixes ("Inconclusive", "percentage points of
win rate"); Phase 1 completeness; Phase 2 algorithmic fixes; M-1 gate before branch.

**Verified repository facts**
- Current machine is CPU-only: AMD Ryzen 7 PRO 8840HS (8 physical cores / 16 logical threads),
  28 GB RAM, Radeon 780M iGPU, `torch 2.14.0+cpu`, CUDA unavailable. iGPU ROCm/Vulkan is out of
  scope; this APU is mid-tier, not a low-end claim target.
- Existing Rust modules include `movegen.rs`, `gaddag.rs`, `endgame.rs`, `fast_endgame.rs`,
  `bag_empty_id_exact.rs`, `search.rs`, `ismcts.rs`, `mccfr.rs`, `board.rs`, `evaluate.rs`,
  `rules.rs`, etc. `ismcts.rs`/`mccfr.rs` are referenced by `lib.rs`/tests but production
  maturity/parity is unverified (M-1/M0 audit).
- Current Protocol P: candidate and control arms each play Macondo Zig v1.0.8 + NWL23 at
  5 s/250 ms, 2 seat-swapped games per arm per seed (160 clusters = 320 games/arm, 640 total).
  This is an anchor design; internal comparisons should use head-to-head 2 games/cluster.
- Verified baseline uses KLV2 on NWL23 (`evaluate.leave_value` → `klv2_leave`).
- Provisional 18 Tier-2 failure summary: only **9** parse MP deltas (mean +0.0069, median
  +0.0125, 6 positive/3 negative) and 12 parse spread deltas (mean −0.87, median +1.56,
  7 positive/5 negative). Other summaries lack metrics/older schema/crashes — M-1 must extract
  all raw panel JSONs and classify missingness. Under N=9 null trials at SE≈0.033, median max
  ≈+0.048 and P(max≥+0.0578)≈31% (consistent with noise; not evidence of an edge).

## 1. Executive Summary

**Authorization:** owner approved all M stages (M-1 through M5) on 2026-12-30. Proceed
stage-by-stage under the gates, budgets, and stop rules in this document, with Dev<->Critic
agreement before advancing; escalate only for stop rules, legal/license/restricted-asset
decisions, unauthorized external compute/dependencies, or unresolved disagreement.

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
| Stochastic chance | Belief-weighted worlds, variance-reduced training targets, explicit bag/exchange dynamics. |
| Huge branching factor | Fast Rust move generation plus candidate scoring/ranking; never raw-move softmax. |
| Hard rules | Lexicon/board/cross-word/hooks/blanks/exchange/pass/challenge/6-scoreless-turn/seat-swap rules are deterministic constraints. |
| Long horizon/high variance | Distributional/quantile value and calibration; avoid single-sample scalar overfitting. |
| Phases | Opening/midgame, **pre-endgame** (bag≤7; rack tracking/tile blocking/out-in-two), bag-empty exact endgame. |
| Low-end CPU target | Cache-resident tiny models, Rust inference, fixed threads/power profile; no GPU at play time. |
| Restricted assets | NWL23/KLV2 local-only; ENABLE1 present with attribution, license pending; ENABLE1 vs NWL23 rules drift must be checked. |

Prior-work correction: **Brian Sheppard** created Maven (Scrabble); **Matt Ginsberg** created
GIB (Bridge). A focused Scrabble/word-game AI literature check remains required for novelty.

## 3. Architecture Choices and Paper Viability

| Option | Strength outlook | Feasibility (CPU-only) | Paper viability |
|---|---|---|---|
| A. Classical search/heuristics | **Inconclusive** (historical panels underpowered; pending M-1) | High (existing code) | Low/medium: negative-results or methods only |
| B. Pure supervised CNN/DNN move predictor | Weak without search | Low–medium | Low |
| C. Perfect-info AlphaZero/MuZero clone | Wrong POMDP/chance model | Medium | Low |
| D. Vanilla RL (PPO/DQN) on raw moves | Sample-inefficient | Very low | Low–medium |
| E. Pure CFR/NFSP/ReBeL | Right theory, expensive | Low initially | High risk/high novelty follow-up |
| F. LLM/token policy | Slow, expensive, weak legality/geometry | Low | Low |
| **H. Cache-resident tiny learned evaluator inside fast classical search** | Best first test; ceiling unknown | **High** on current CPU | Medium–high if Pareto/ablations land |
| G. Belief-aware SO-IS-MCTS + compact neural ranker/value/opponent model | Higher ceiling after H plateau | Medium, conditional | High conditional; high engineering risk |
| G′. 5–20M board CNN at every leaf | Unproven; fails CPU latency/throughput | Low | Not recommended |

**Decision:** H first; G/G′ only after H passes M3 and ablations. No 5–20M leaf CNN is approved.

## 4. M-1 Prerequisite Audit (may proceed immediately; 3–5 days)

M-1 must produce:
1. **Full 18-failure post-mortem** from raw panel JSONs/artifacts: per-panel MP/spread, SD,
   MDE, sign/magnitude, clock/audit anomalies, missingness reasons (especially the 9 summaries
   without parsed MP), and multiplicity/winner's-curse analysis. Do not call the result a
   "wall" or a "real hidden edge" before this.
2. **Shortlist recall / search-headroom audit:** on 500–1,000 representative fresh positions
   (stratified by phase), compare classical static top-K shortlist (K=10/20/30/50) against a
   wide/deep classical search winner; report recall and spread delta, and whether static top-K
   drops the deeper winner. This determines whether root Q(s,a) has meaningful headroom.
3. **Baseline inventory:** verify baseline KLV2 usage paths; measure Rust throughput on the
   Ryzen 7 PRO 8840HS (legal moves/s, movegen latency, 2-ply simulations/s, search latency/
   move, memory; 1-thread and fixed-N); record baseline MP/spread vs Macondo Zig from fresh
   artifacts (recent control arms cited as roughly 0.36–0.45 MP at 5 s/250 ms — verify exact
   values and record raw JSON); audit `ismcts.rs`/`mccfr.rs` maturity/parity; verify exact
   endgame edge cases (`bag_empty_id_exact.rs`, `fast_endgame.rs`, `endgame.rs`: pass-out,
   6-scoreless-turn, rack-penalty tie-breaks, exact vs interrupted status).
4. **Protocol/license freeze:** lexicon(s), challenge rule (engine-vs-engine legal GADGAG bots
   assume no phonies; void/double immaterial unless human/bluffing enters scope; document),
   6-scoreless-turn rule, seat-swap/pairing, bag/RNG coupling/common-random-numbers, exact
   cluster definition; verify NWL23/KLV2 local-use terms, ENABLE1 license and ENABLE1 vs
   NWL23 rules drift, whether Macondo Zig v1.0.8 runs ENABLE1 cleanly, and Macondo/Quackle log
   use terms. No external engine logs or restricted tables enter training/release until cleared.

**M-1 reporting gate:** written taxonomy, full stats table, shortlist-recall results, rule/
license decisions, baseline throughput and panel numbers. If M-1 discovers a defect, fix it
before M0; if shortlist recall is already ≥98% with negligible spread loss, root-Q Option 1
has no headroom — adjust M3 target or pivot before building M1/M2.

## 5. Phase 1 (Option H): Cache-Resident Tiny Evaluator + Classical Search

### 5.1 Model order, call site, and search integration (locked)

- **Model order:** **#1 ridge/bilinear linear model** is primary (flat Rust arrays; model
  ≤200 KB; effective independent parameters/DOF ≤5,000 via low-rank bilinear `sᵀUVᵀa` plus
  strong regularization; target ≤5–10 µs per candidate after cached root features).
  **#2 compact int16 NNUE with incremental accumulator** (≤256–512 KB, target ≤10–20 µs) only
  if #1 plateaus and passes multi-core throughput; no dense MLP/CNN at leaves without a new
  latency/sample-size case.
- **Call site:** M2 primary is root action-value **Q(s,a)** over generated legal candidates
  (including pass/exchange). Root board/public features are cached once per turn (amortized);
  per-candidate feature extraction + inference are inside the ≤5–10 µs (linear) / ≤20 µs
  (NNUE) budget. Root feature-cache cost has a separate ≤1 ms/turn budget; both benchmarked at
  batch=1/16 and with 8 concurrent games (L3/DRAM contention).
- **Search integration — locked Option 1:** Q(s,a) ranks and prunes the legal candidate set
  to a fixed K; the same total simulation/rollout budget is reallocated across the remaining
  candidates; the **final move is still the classical simulation winner among evaluated
  candidates** (Q never directly chooses or blends into the final score in Phase 1). M3
  compares fixed K=16/32 with identical total simulation budget. Optional Q blending or leaf
  value V(s′) is a separate later experiment only after Option 1 is measured.
- **Shortlist baseline:** M2 compares against both the default heuristic AND a tuned classical
  shortlist-weight baseline (CMA-ES/SPSA on fast simulations) so gains cannot be a simple
  hyperparameter retune.
- **Exact endgame:** unchanged exact Rust solver; Phase 1 learned scores may order moves only,
  never prune; report exact vs interrupted status; classical heuristic fallback on clock.

### 5.2 Features, phases, action edge cases

Public information only: board geometry/premium/cross-checks/hooks/lanes, scores, turn, bag
count, own rack/unseen counts, history summary, phase indicators.

- **Pre-endgame in Phase 1:** bag 1–7 indicators, rack-tracking/known unseen counts, tile-
  blocking/out-in-two features, bag-empty transition.
- **Pass/exchange encoding:** explicit action-type one-hot and bias/intercept mask per action
  type, exchange tile-count/size, `is_pass`, `is_exchange`; spatial placement/board-geometry
  fields zero/dummy with action-type masks so zeroed fields cannot masquerade as an empty/
  closed board; feature-schema drift tests.
- **Q(s,a) features:** immediate score, bingo bonus, leave value (KLV2 tracks below), cross
  score, hooks/extensions, board exposure/openness risk, exchange size/tiles, tiles placed,
  phase/clock.
- **Action vs state:** Q(s,a) ranks root actions; V(s′) later (only after root-only passes)
  scores post-move states after a fixed opponent rollout policy. Never mix labels/heads.

### 5.3 KLV2 two-track policy and Track B leave bootstrapper

Current baseline uses KLV2 on NWL23 (`evaluate.leave_value` → `klv2_leave`).

- **Track A — fair local ablation (execute first):** baseline and Option H use identical KLV2
  access where locally available; isolates neural board/risk/action features. Local-only; no
  release of KLV2/dependent artifacts without legal clearance.
- **Track B — clean-room reproducible (gated separately):** neither uses KLV2; only run after
  M-1 confirms ENABLE1 license and Macondo Zig ENABLE1 compatibility. Bootstrapper: fit
  ridge leave model with 27 tile-count main effects + 351 pairwise interactions (~378
  features) from **2,000,000 synthetic Monte Carlo leave rollouts** on ENABLE1 public
  states/racks (fast 4-ply/classical rollout returns, additive+pairwise synergy), budget cap
  **≤16 core-hours** measured in M0; document rollout generator/seeds. If license or budget
  fails, report local-only and no open-reproducibility claim.
- **Per-track budgets:** caps below are **per executed track**, not combined; Track A runs
  first. Track B requires owner approval plus separate budget; if both are run, total caps
  double (explicitly approved, never silent). M3 reports both tracks separately if authorized.

### 5.4 Training, labels, and model heads (locked recipe, CPU-only)

- **Data:** 20,000 self-play games generated with the verified classical engine on current CPU.
  Opponent mix frozen: 60% classical self-play recent checkpoints (10% epsilon/exploratory),
  10% greedy-score, 10% defensive blocker, 10% bingo-hunter, 5% exchange-heavy, 5% noisy/
  randomized; no external logs unless legally cleared and separately labeled.
- **Counterfactual labels:** sample **50,000 decision positions** stratified by phase/turn from
  those games. For each position, evaluate **K=16 candidate actions** (top classical/static
  candidates plus exploratory/wide candidates) with **W=8 coherent rollout completions** using
  the fixed classical rollout policy; record candidate mean margin, win rate, and variance.
  Total 6.4M rollouts; measure rollout ms in M0. Target labels: per-candidate expected margin
  (primary) + win indicator (secondary, for logistic head). Isolated training-only hidden
  completions are allowed; deployed inference uses public fields only.
- **M1 compute estimate:** 20k games × ~25 moves × ~50 ms/move ≈7 core-hours (measure in M0);
  candidate labels 6.4M rollouts × measured t_rollout (e.g., 2 ms → ~3.6 core-hours; 5 ms →
  ~8.9 core-hours). Caps (per track): **M1 ≤48 core-hours**, **M1+M2 total ≤96 core-hours**,
  **M2 ≤4 model sweeps**, **≤7 calendar days**; always report core-hours and wall-hours
  separately. If measured throughput exceeds caps, reduce sampled positions/K/W before
  proceeding—no silent W× or K× blowup.
- **Model heads (match metrics):** ridge/Huber regression for expected margin Q; L2-logistic
  regression (with Platt/isotonic calibration on held-out games) for win probability; ranking
  evaluation on held-out top-1/NDCG. **No quantile/pinball head in Phase 1** (Phase 2 only).
- **M2 gate:** held-out **≥2% relative margin MAE/RMSE improvement** and **≥0.5% top-1/NDCG**
  over tuned classical shortlist ranking; if win-probability head is used, **≥1% relative
  Brier improvement** and calibration slope 0.9–1.1; no regression in calibration. Stop/pivot
  at sweep cap.
- **Storage:** pin **K=16 candidate features/turn**, compressed binary/Parquet; ≤20 GB total
  per track; record bytes/turn estimate in M0; validate game-level splits (no turn leakage).
- **Checkpoint/rollback:** hash datasets/checkpoints/configs, manifest, retain classical
  baseline checkpoint, reject non-reproducible/poisoned batches, support rollback.

### 5.5 Quantization, threading, timeout, hardware controls (Phase 1)

- Linear/int16 NNUE quantized natively; if a float model is later approved, PTQ calibration +
  QAT fallback on ranking/calibration loss beyond predeclared tolerance; re-run parity/legal/
  strength after quantization.
- **Threads:** pin to 8 physical cores (SMT optional); partition search/inference threads;
  avoid oversubscription; benchmark 1-thread and fixed N-thread; log CPU clock/TDP/power
  profile and thermal pacing during multi-hour panels (sustained AVX-512 on a mobile APU
  throttles and drifts wall budgets). No ROCm/Vulkan iGPU work.
- **Timeout:** explicit decision reserve; non-blocking cancellation in Rust/inference loops;
  classical heuristic fallback within clock; no overrun.
- **Distributional-to-search backup rule:** score actions with direct expected margin and lead
  win probability; if distributional probabilities are used later, compute per-world/path win
  probability first and average probabilities (never Jensen-convert averaged margin); risk
  policy predeclared (expected margin for spread; win probability/variance-aware late game).

## 6. Phase 2 (Conditional): Belief-Aware Neural Search (Option G)

Enter only after Phase 1 passes M3 and ablations show remaining evaluation/search bottleneck.
Lock **SO-IS-MCTS** (single-observation information-set MCTS) on a shared information-set tree
with belief-weighted coherent worlds; no PIMC/expectimax mixing.

### 6.1 Corrected SMC belief propagation

- Approximate particle posterior over hidden rack + bag state; exact posterior intractable.
- **Kept-vs-drawn SMC propagation:** each particle retains its prior kept opponent rack and bag
  state. When opponent plays visible multiset `u_t`, split `u_t` across kept tiles from prior
  rack vs. newly drawn tiles from its bag (proposal weighted by prior kept/draw probability ×
  rack-conditioned likelihood `P(a_obs | r_opp, s_pub)` over budgeted legal candidate set).
  This preserves multi-turn inference (e.g., concealed blank/S/Q tracking) rather than
  resampling all `7−|u_t|` tiles from the global unseen pool.
- **Exchange subset propagation:** on exchange of `k` tiles, sample which `k` tiles from each
  particle's prior rack were returned, weight by `P(exchange subset | r_opp, s_pub)`, add
  returned tiles to that particle's bag (unseen), draw replacement tiles from its bag; each
  particle holds its own bag multiset/ancestry.
- **Rescue proposal:** backward pool sampling (fix `u_t`, sample kept `7−|u_t|` from remaining
  unseen pool) only for zero-weight/ESS collapse resuscitation; never default update.
- **ESS/resampling/tempering:** track ESS; stratified/systematic resampling below N/2;
  temper likelihood; cap particles under clock.
- **SO-IS-MCTS chance nodes:** progressive widening/draw-multiset abstraction or
  determinization-tied chance sampling; never enumerate ~10^5+ labeled draw combinations.
- **Threading:** in-process worker threads with atomic cancellation flags and per-batch
  deadline checks; no separate inference process/IPC.
- **PublicView:** public inputs only for deployed features/search; isolated offline
  variance-reduced multi-world targets allowed with separate leakage tests. Exact endgame
  ordering only.

### 6.2 Neural model (conditional)

Compact board/state/candidate model only after measured CPU budgets; memoize shared root-board
embeddings across worlds; cache candidate encodings; batch=1/K latency measured; int8 PTQ/QAT
as above. Heads: distributional margin + win probability with consistency loss, candidate
ranker, rack-conditioned opponent/reply policy/value. RL league only after M4 gates; held-out
archetype suite (greedy-score, defensive blocker, bingo-hunter, Macondo-style, checkpoints)
replaces intractable exploitability; versioned replay/checkpoints/rollback; no GPU/paid compute
without explicit budget.

## 7. Evaluation, Power, and Compute Budget

### 7.1 Cluster definition and metrics
- Cluster = one seed with two seat-swapped games per arm; head-to-head internal comparison
  uses **2 games/cluster total**. External Macondo-anchor panels (candidate vs Macondo and
  control vs Macondo: **4 games/cluster**) are for final external validation only; direct
  Option H vs Macondo head-to-head (2 games/cluster) is allowed only if the predeclared
  hypothesis is “beats Macondo” rather than “beats baseline relative to Macondo.”
- Define bag/RNG coupling/common random numbers and document; measure empirical paired SD in
  M0 pilot (50–100 head-to-head clusters) before freezing cluster counts — anchor SDs
  (~0.42 MP/78 spread) are **not** assumed valid for H2H pairs.
- Metrics: internal dev screening primary = paired continuous spread (variance-efficient);
  external confirmation predeclares MP primary sized for target effect (dichotomizing spread
  costs ≈π/2 more games); report both, plus activation/clocks/calibration/hardware metrics.

### 7.2 Corrected power and core-hour budgets
Using prior anchor SDs only as provisional examples (verify/M0 H2H pilot): `n=(2.80·SD/δ)²`:
MP SD 0.42 → +0.03 MP ≈1,540 clusters; +0.05 ≈550. Spread SD 78 → +10 spread ≈477 clusters.
160 clusters detects only ~0.093 MP (9.3 **percentage points of win rate**) or ~17 spread.

**Head-to-head 2 games/cluster (internal A vs B):**
- +10 spread, 477 clusters = 954 games. At 1 s ~15–30 min CPU/game? (measure) ≈8–16 core-hours
  for 30–60 CPU-s/game; budget approved after M0.
- Confirmation MP +0.03, 1540 clusters = 3,080 games; at 5 s ≈130–205 core-hours (~16–26
  wall-hours on 8 cores) if 150–240 CPU-s/game (both players/threads included).

**Macondo-anchor 4 games/cluster (external A and control vs Macondo):**
- MP +0.03, 1540 clusters = 6,160 games ≈257–411 core-hours (~32–51 wall-hours on 8 cores).
- Spread +10, 477 clusters = 1,908 games ≈80–127 core-hours (~10–16 wall-hours).

**Direct Option H vs Macondo H2H 2 games/cluster:** 3,080 games ≈130–205 core-hours (SD from
M0 pilot; not anchor SD).

CPU-second estimates include both sides' threads; explicitly record Macondo protocol threads
(SIU 4, ONNX 1, workers 2) and wall vs core time. No confirmation panel starts without
approved core-hour and wall-hour budget; use predeclared group-sequential/SPRT/alpha-spending
futility bounds to cut average cost; no post hoc stopping. Dev screens use faster clocks
(0.5–1 s) head-to-head before 5 s confirmation; Pareto sweep budgets recalculated from M0
throughput and capped before running.

### 7.3 Hardware/baseline
- Target machine: Ryzen 7 PRO 8840HS 8C/16T, 28 GB RAM, CPU-only; mid-tier, not low-end claim.
  Lock power/thermal profile; log CPU clock/TDP; test a named lower-end CPU before any low-end
  claim; 1-thread/fixed-N thread benchmarks.
- Baseline provisional: recent 5 s/250 ms control arms vs Macondo ~0.36–0.45 MP (raw JSONs in
  M-1/M0; historical M1372 49.35% is different clock/config); M0 reproduces a reference panel
  and records throughput.

## 8. Milestones, Gates, Stop Rules

| Milestone | Work | Explicit gate / cap |
|---|---|---|
| **M-1** (3–5 days; authorized now) | 18-failure full audit + missingness/multiplicity; shortlist recall; Rust module audit; KLV2/ENABLE1/license/Macondo-ENABLE1 compatibility; baseline throughput/panel; rules/coupling freeze; exact-endgame edge cases | Written taxonomy/stats/headroom/license/rules report; if bug fix before ML; if top-K recall ≥98% and negligible spread loss, root-Q has no headroom → revise plan before M1 |
| **M0** (authorized) | Reuse/verify Rust core; measure legal moves/s, 2-ply sims/s, latency, memory, 1/N threads; 50–100 cluster H2H pilot SD; reference panel; feature-cache latency; exact-endgame audit | Parity/clock/edge-case tests pass; measured throughput/core-hour model; signed budget; no Phase 2 |
| **M1** (authorized) | 20k self-play games + 50k-position×K=16×W=8 labels + features/action masks/pre-endgame/exchange/pass; storage/hash/rollback | ≥20,000 games; labels/caps ≤48 core-hours M1; ≤20 GB/track; leakage/schema tests; per-track |
| **M2** (authorized) | Ridge/bilinear Q(s,a) primary; L2-logistic win-prob; tuned classical baseline; optional NNUE #2 | ≥2% relative margin MAE/RMSE + ≥0.5% top-1/NDCG vs tuned baseline; Brier ≥1% + calibration 0.9–1.1 if logistic gated; ≤96 core-hours total M1+M2, ≤4 sweeps, ≤7 days; model ≤200 KB, ≤5,000 DOF, eval ≤5–10 µs (NNUE ≤20 µs incl. per-candidate features) |
| **M3** (authorized) | Option 1 Q ranking/pruning to K=16/32 with same rollout budget; matched-clock H2H dev panels; exact endgame unchanged | Lock δ before dev seeds after M0 pilot; provisional +10 spread/477 clusters at 1 s or revised by headroom; beats classical baseline; external Macondo confirmation only if passed, with approved budget; else stop/pivot |
| **M4** (authorized, conditional on M3) | Phase 2 SMC/SO-IS-MCTS/neural model only after M3 + ablations | Belief likelihood/ESS tests, kept/exchange propagation; chance widening; CPU latency; ablation gain over H; else stop |
| **M5** (authorized, conditional on M4) | RL league/Pareto confirmation | Powered predeclared confirmation + named-hardware Pareto; else negative-results paper |

**Stop rules:** no M0 without owner approval; no Phase 2/RL if M2/M3 fails; no silent cap
expansion; no external GPU/paid compute; no claim from underpowered panels; if headroom
absent, adjust target/pivot before spending.

## 9. Paper Viability and Publication Constraints

- **Phase 1 success:** compact learned evaluator + CPU Pareto + clean ablations + reproducible
  protocol = credible empirical/systems paper (moderate novelty; strongest if Track B clean
  open-lexicon track is legally cleared). Tuned classical shortlist baseline strengthens
  causal claim.
- **Phase 2 success:** belief-aware compact neural search with kept/drawn SMC, SO-IS-MCTS,
  distributional value + full-game Macondo evidence = high-novelty paper if results hold;
  report ablations/held-out archetype suite.
- **Fallback:** complete 18-failure post-mortem + rigorous Option H negative result + harness/
  methodology = negative-results/reproducibility workshop/arXiv paper; do not oversell
  strength or low-end claims.
- **Release:** no NWL23/KLV2/restricted assets or unlicensed weights; verify citations/claims/
  licenses with human oversight; no writing-tool substitute for validation.

## 10. Owner Decisions (resolved 2026-12-30)

Owner decision recorded 2026-12-30: **approve the changes that will make Mitsake stronger and
produce a feasible research paper**, within existing repository/legal/safety constraints.
Resolved decisions:

1. **All M stages approved:** M-1 through M5 under whitepaper gates, budgets, stop rules, and
   Dev<->Critic agreement; no per-milestone owner pause.
2. **Tracks:** Track A (local NWL23/KLV2 fair ablation) approved for local development and
   panel work only, with no public redistribution of NWL23/KLV2 bytes or dependent restricted
   artifacts. Track B (clean-room reproducible, no KLV2, ENABLE1/open-lexicon track) is
   approved as a paper-feasibility priority, conditional on confirming ENABLE1 license/
   attribution and obtaining/verifying an ENABLE1-compatible Macondo lexicon/config via a
   legality smoke test. No restricted-asset transfer or release; any NWL23-in-git cleanup/
   public-release posture must be handled as an explicit legal/packaging decision that preserves
   local development.
3. **Compute:** CPU-only budgets and per-track caps approved; **no external GPU/paid compute,
   paid inference, or new dependencies are authorized** (none assumed). If a later stage needs
   external compute, request an explicit budget first.
4. **Power/target/headroom:** formal power/sequential design and target effect delta approved
   for selection after the M0 head-to-head pilot SD measurement; M3 shortlist-recall headroom
   gate confirmed (root-Q is primarily within-shortlist ordering; drop-rescue secondary and
   negligible beyond top-16).
5. **Baseline semantics:** beating classical Mitsake is a sanity gate only; Macondo/Quackle
   beat or relative comparison is the external research claim, reported with matched clocks and
   proper uncertainty.
6. **Phase 1 scope:** pre-endgame features, exchange/pass encoding with action-type masks and
   schema-drift tests, and the M1 feature/test work are approved and included.

No other owner approvals are outstanding for M0-M5; escalate only for whitepaper stop rules,
legal/license/restricted-asset decisions, unauthorized compute/dependencies, or unresolved
Dev/Critic disagreement.
