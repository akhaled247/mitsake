# Mitsake Neural Reset Whitepaper: Low-End Learned Evaluation First

**Date:** 2026-12-30  
**Revision:** 2 — rewritten in response to the adversarial review of Revision 1  
**Status:** Architecture proposal for owner evaluation; **no engine reset or implementation approved yet**  
**Scope:** What to build if Mitsake is reset on a new branch, which model class fits Scrabble as a
computer-science problem, and what is realistically publishable.

## 0. What changed from Revision 1

Revision 1 proposed a 5–20M-parameter CNN inside determinized IS-MCTS with an underspecified
public-state Bayesian update. The review correctly rejected that design. This revision makes
five structural changes:

1. **Primary recommendation is now Option H: a tiny learned evaluator** (linear/GBDT/NNUE/sub-1M
   MLP) inside fast classical simulation/search. A large CNN + belief search is a **conditional
   Phase 2**, entered only after Option H is measured and only if it hits a documented plateau.
2. **No Bayesian hand-waving:** belief updates are specified as **rack-conditioned** approximate
   particle filtering with legal-action partition-function estimation, ESS/resampling triggers,
   tempering, and explicit exchange/bag-pool handling.
3. **One search algorithm at a time:** Phase 1 uses the existing Rust fast classical
   search/simulation; Phase 2 locks **single-observation IS-MCTS (SO-IS-MCTS)** over shared
   information sets. Learned values may reorder moves but **never prune exact endgame**.
4. **Compute, hardware, clock, and panel-power math are explicit and gate every milestone.**
   Current hardware is CPU-only (AMD Ryzen 7 PRO 8840HS, 8C/16T, 28 GB RAM, Radeon 780M iGPU,
   PyTorch 2.14.0+cpu, CUDA unavailable); no GPU budget is assumed.
5. **KLV2 and other restricted tables are banned from neural inputs**, offline training targets
   may use isolated variance-reduced multi-world labels, and publication/release rules are
   separated from local NWL23 benchmarking.

The review's minor fixes (Maven = Brian Sheppard; GIB = Matt Ginsberg, Bridge; pre-endgame phase;
exchange/pass/rule edge cases; quantization plan; board-trunk memoization; distributional-to-
search backup rule; held-out opponent suite; timeout preemption; thread pinning; typo) are
incorporated below.

## 1. Executive Summary

**Recommended reset: start with Option H—compact learned evaluation inside fast classical
simulation/rollout—not a deep CNN + neural MCTS.**

Phase 1 (the default proposal):

- Reuse and parity-verify the existing Rust rules/movegen/exact-endgame core (`movegen.rs`,
  `gaddag.rs`, `endgame.rs`, `fast_endgame.rs`, `bag_empty_id_exact.rs`, `search.rs`, etc.) as
  M0; do not assume a ground-up rewrite.
- Train a **tiny public-state evaluator** (target ≤200K–1M parameters; GBDT/linear/NNUE or small
  MLP) to score candidate actions and leaves inside the existing fast classical search/rollout
  framework. No CNN at every leaf; no PIMC; no belief-search rewrite yet.
- Freeze rules, lexicon, clock, hardware, and evaluation protocol first; run a root-cause
  post-mortem of the prior 18 Tier-2 failures before building anything (M-1).

Phase 2 (conditional, only if Phase 1 passes its gates and then plateaus):

- Add a compact structured neural value/ranker and a **rack-conditioned opponent/belief model**
  (particle filter), then **SO-IS-MCTS** over belief-weighted coherent worlds with exact
  endgame switch. A 5–20M board CNN is not assumed; it must justify itself against the Option H
  latency/strength Pareto.

**Paper viability:** Option H alone gives a credible systems/empirical paper if it yields a
reproducible low-end CPU Pareto gain and clean ablations. Phase 2 raises algorithmic novelty
substantially if it produces a real full-game gain. Without a positive strength or Pareto
result, the honest fallback is a negative-results/methods paper, not a strength paper.

## 2. Scrabble as a Computer-Science Problem

| Property | Implication |
|---|---|
| Two-player zero-sum, imperfect information | Hidden opponent rack and bag order; public-information belief state and opponent modeling matter. Exact posterior over hidden states is intractable; use approximate particles. |
| Stochastic chance | Determinizations/belief-weighting and variance-reduced training targets; belief over unseen pool changes when tiles are exchanged back into the bag. |
| Enormous branching factor | Fast Rust move generation + **candidate scoring/ranking**; never softmax over all strings. |
| Hard rule constraints | Lexicon/board/cross-word/hook/blank/exchange/pass/challenge/6-scoreless-turn/seat-swap rules are deterministic specification constraints (action masks), not learned heuristics. |
| Long horizon, high variance | Distributional value/quantile forecasts and calibration; naive single-sample scalar regression is noisy. |
| Three phases | Opening/midgame, **pre-endgame** (bag ≤ 7 tiles; rack-tracking/tile-blocking/out-in-two), bag-empty endgame (exact search). |
| Low-end CPU target | Tiny model, Rust inference path, fixed thread/SIMD budget; no GPU at play time. |
| Restricted assets | NWL23/KLV2 stay local; code/weights/paper releases must not require prohibited redistribution. |

**Prior work correction:** Maven was created by **Brian Sheppard** (Scrabble); **Matt Ginsberg**
created GIB (Bridge), not Maven. A focused literature review of Scrabble/word-game AI
(Maven, Quackle/Macondo-style simulation search, neural word games, imperfect-information
MCTS/ReBeL/CFR) is a prerequisite for novelty claims.

## 3. Architecture Choices and Paper Viability

| Option | Strength outlook | Feasibility on current CPU-only hardware | Paper viability |
|---|---|---|---|
| **A. Classical search/heuristics (current direction)** | Known wall in current evidence; 18 Tier-2 failures; no validated default-on win | High (already built) | Low for strength; medium for negative-results/methods |
| **B. Pure supervised CNN/DNN move predictor** | Weak: huge action space, no search, distribution shift | Low–medium | Low |
| **C. Perfect-info AlphaZero/MuZero clone** | Wrong game model; hidden racks/bag/chance ignored | Medium training cost | Low; reviewers will flag POMDP mismatch |
| **D. Vanilla RL (PPO/DQN) on raw moves** | Sample-inefficient, sparse reward, huge action space | Very low CPU-only | Low–medium |
| **E. Pure CFR/NFSP/ReBeL/sequence-form** | Game-theoretically right, practically expensive | Low initially | High novelty/high risk; follow-up component |
| **F. LLM/token policy** | Too slow/expensive, no offline low-end play, legality/geometry weak | Low | Low for strength |
| **H. Tiny learned evaluator (GBDT/linear/NNUE/small MLP) inside fast classical simulation/search** | Best first move: isolates evaluation gain, fits CPU, low risk; ceiling may be modest | **High** on current hardware | **Medium–high** for systems/low-end empirical paper if gain/Pareto lands; strong mandatory baseline |
| **G. Belief-aware SO-IS-MCTS + compact structured neural ranker/value/opponent model** | Higher ceiling if Option H plateaus; adds belief/search novelty | Medium; must be staged after H and compute gates | **High conditional** if full-game gain + ablations; high engineering risk |
| **G′. Option G with 5–20M board CNN at every leaf** | Unproven; latency/throughput arithmetic fails on low-end CPU | Low without strict root-only/batched design | Not recommended as first proposal |

**Decision rule:** build **H first**. Option G/G′ may be opened only after H passes its gates
and analysis shows the remaining bottleneck is evaluation/search beyond a tiny evaluator. The
paper story is either:
- **Primary:** “Compact learned evaluation delivers a CPU Pareto gain in Scrabble simulation
  search” (H, optionally with a lightweight neural ranker), or
- **Extended:** “Belief-conditioned neural search for imperfect-information Scrabble” (G), with
  H as the mandatory ablation/baseline.

## 4. Provenance of the Rejection: Diagnosis Before Reset (M-1)

A reset must not rebuild an undiagnosed failure. **M-1 (prerequisite, 1–2 days):** classify the
prior 18 Tier-2 failures using existing artifacts into:
- implementation/clock/parity/audit bugs;
- underpowered panels / selection noise;
- proxy-to-full-game transfer failure;
- primary-spread-gate vs MP-metric mismatch;
- restricted-asset/feature dependence or evaluation protocol mismatch.

Initial repo facts to verify and quantify in M-1:
- 18 Tier-2 failures in `experiment_tree.json`; most recent panels report valid clusters,
  clean clocks (0 ms overrun), and arms differing only in one flag, yet fail the primary spread
  CI gate; several have **positive MP point estimates** (e.g., A133 +0.0156, A141 +0.0281,
  VALUE-104 +0.0313, VALUE-109 +0.0578) with CIs crossing zero. That pattern is more consistent
  with small effects + insufficient power than a universally broken harness, but must be
  confirmed item by item.
- `Protocol P` uses **160 swapped-seat clusters** = 2 games per arm per seed (320 games/arm,
  640 total). Observed paired MP SDs in recent panels are ~0.38–0.44 and spread SDs ~73–83.
  At SD≈0.42, 160 clusters give SE≈0.033 MP and 80%-power MDE≈0.093 MP (~9.3 points) and
  ~17 spread points; detecting +0.02/+0.03/+0.05 MP requires ~3,500/1,540/550 clusters
  respectively. M-1 must compute exact observed SD/power per existing panel and define a
  formal future power calculation before any confirmation run.
- Existing Rust core is present (rules, board, GADDAG, movegen, exact/fast endgame, search,
  ISMCTS, MCCFR modules). M0 default is **reuse + parity verification**, not rewrite; document
  which modules are production-ready vs diagnostic.

If M-1 finds a harness/clock/scoring bug, fix that before spending on ML; if it finds a genuine
heuristic ceiling, proceed to M0.

## 5. Final Proposed Architecture

### 5.1 Phase 1 (primary): Option H — Tuned Tiny Evaluator + Fast Classical Search

**Core engine**
- Existing Rust core re-verified for rules parity, exact endgame, legal move generation, and
  public-state boundaries. Fix and freeze rule parameters: lexicon (local NWL23 vs any open
  benchmark lexicon), challenge rule (void vs double/penalty—choose and document), six
  consecutive scoreless turns, first-player seat-swap protocol.
- Python remains training/evaluation/orchestration only; production inference is Rust native
  (no Python/ONNX latency on the critical path if avoidable).

**Evaluator**
- Inputs: deterministic public-state features (board geometry/premium/lane openness, scores,
  turn, bag count, own rack/unseen tile-count vector, move features: score, bingo, cross-score,
  hooks/exposures, exchange size, tiles placed, board risk).
- Model family: start with GBDT/linear or tiny MLP/NNUE (≤200K–1M params; target single-eval
  CPU latency ≤50–100 µs after measurement; no KLV2/leave-table input). Compare against the
  current heuristic evaluator and against a no-evaluator simulation baseline.
- Outputs: distributional/quantile or win-probability value + calibrated scalar margin; if
  used to order candidates, listwise candidate rank; conversion to scalar search backup is
  predeclared (expected margin for spread play, win probability for match play; quantile
  distribution gives both, with cross-head calibration checks).
- **KLV2 policy:** no KLV2/restricted leave table values in inputs or training labels unless a
  legal open-lexicon track is explicitly defined. Learn leave value from tile-count/public
  features or omit it; legal review of lexicon/weight release before M1.

**Search**
- Existing Rust fast classical search/rollout framework (e.g., depth-1/2 simulation / current
  `search.rs` equivalent) with the tiny evaluator replacing or augmenting leaf/rollout scores.
- Learned values may **order** moves; they may not prune exact endgame. Exact solver unchanged.
- **No PIMC/IS-MCTS in Phase 1** — one algorithm only; clock allocator uses remaining clock,
  move number, variance, and search budget; fallback to current heuristic on deadline.

**Training and data (CPU-only budget)**
- Generate public-information self-play games with the verified classical engine/opponent pool
  (starting target 10^4–5×10^4 games, to be frozen after measured throughput; no 10^6-game
  assumption). If external engine logs are legally cleared, document license and keep local;
  otherwise self-play only.
- Supervised targets: outcome-based margin/win labels and optional variance-reduced multi-world
  labels generated in isolated training-only simulation (see PublicView policy below).
- Train/validate on CPU; hard budget provisional: ≤24 CPU-hours per model sweep, ≤7 days for
  M1/M2; if data generation/model training cannot meet this, downscale model before proceeding.

**Gates (Phase 1)**
- M2: offline calibration/ranking improves over heuristic baseline on held-out public data;
  single-eval latency ≤100 µs (batch=1) and root scoring within the predeclared budget on the
  named CPU.
- M3: beats the classical Mitsake baseline at matched clocks on dev seeds with a predeclared
  power calculation; only then evaluate against Macondo/Quackle on fresh confirmation seeds.
  “Beat classical Mitsake” is a **sanity gate**, not a strength/publication claim.

### 5.2 Phase 2 (conditional): Belief-Aware Neural Search (Option G)

Enter only if Phase 1 passes M3 and ablations show the remaining gap is search/evaluation, not
rules/data bugs. Lock one algorithm before M2 for this phase: **SO-IS-MCTS (single-observation
information-set MCTS)** over a shared information-set tree, belief-weighted coherent worlds,
canonical chance nodes, and learned leaf values/priors. No mix of PIMC + expectimax + IS-MCTS.

**Belief model (corrected specification)**
- State of knowledge: own rack, board, scores, public move history, unseen tile multiset; hidden
  variables = opponent rack and bag order. Exact posterior is intractable (e.g., binomial
  combination counts make initial hidden racks ~10^9 labeled assignments), so represent it as
  a **particle approximation** over coherent worlds, not an exact posterior.
- **Rack-conditioned opponent policy:** for a sampled opponent rack `r_opp`, compute
  `P(a | r_opp, s_pub) = exp(f(a, r_opp, s_pub)) / Z(r_opp, s_pub)` over a budgeted legal-action
  candidate set/beam, with a documented approximation of `Z`. This captures missed bingos,
  leave quality, and low-probability exchanges; a public-state-only reply head cannot do so.
- **Particle filter:** update weights by observed-action likelihood, track ESS; resample with
  stratified/systematic resampling when ESS falls below a threshold (e.g., N/2), apply
  likelihood tempering to avoid collapse; cap particle count to search/time budget.
- **Exchanges and hidden-tile dynamics:** exchanging returns tiles to the unseen pool; update
  the unseen-tile distribution by marginalizing the unobserved returned tiles over the model
  (or an explicit exchange model), never treating the pool as frozen. Include pass/challenge
  branches and pre-endgame tile-blocking/rack-tracking features.
- **PublicView isolation:** strictly public inputs for inference/features/search/candidates.
  Offline training targets may use **isolated variance-reduced multi-world labels** (e.g.,
  averages over hidden-world completions) with separate unit tests proving no hidden field
  enters model inputs or deployed search; document target-generation provenance.

**Neural model (compact, justified only by Phase-2 measurements)**
- Prefer compact board/state encoders (CNN/axial-attention hybrid only if CPU latency gate
  passes); share/memoize the public root board embedding across worlds and cache candidate
  encodings; score candidates in batches.
- Heads: distributional/quantile margin + calibrated win probability (with consistency loss),
  candidate ranker/prior, rack-conditioned opponent/reply policy/value, auxiliary
  leave/trajectory losses.
- **Quantization:** define PTQ baseline with calibration; use QAT if listwise ranking or
  win-probability calibration degrades beyond predeclared tolerance; re-run full legal/parity
  and strength gates after quantization.
- **Threshold:** any model >1M params or any per-leaf neural call requires measured
  single-eval and batch=1/256 latency on the target CPU plus a written compute budget; 5–20M
  CNNs are not approved for inner search leaves by default.

**Search and exactness**
- SO-IS-MCTS shared tree over information sets, belief-weighted coherent worlds, learned
  priors/values; chance nodes sample/aggregate consistently; clock-aware root allocation.
- Exact endgame (bag empty) switches to exact alpha-beta/transposition solver; neural value may
  **order** moves only, never prune. Report exact/heuristic status if deadline interrupts.
- Timeout safety: inference runs in a worker/process with a deadline/cancellation token and
  per-batch deadline checks; Rust search falls back to classical heuristic within the clock.
- Thread policy: pin Rust search threads + inference intra-op threads to avoid oversubscription;
  benchmark 1-thread and fixed-N-thread configurations explicitly.

**Training RL (only after Phase 2 gates)**
- Self-play league/PFSP with search-improved policy/value targets; reward = match win/result
  primary, margin secondary; calibration/quantile auxiliary losses; held-out opponent archetype
  suite (greedy-score, defensive blocker, bingo-hunter, Macondo-style simulation, checkpoint
  league) replaces intractable “exploitability.” No external GPU/paid compute without explicit
  budget; CPU-only provisional schedule with hard stop dates.
- Version every dataset/checkpoint/replay buffer with hashes, seeds, and rollback; reject
  poisoned/non-reproducible batches; retain classical baseline checkpoint.

### 5.3 Evaluation and Pareto protocol

- Reference match clock for comparability: existing Protocol P **5 s decision / 250 ms reserve**;
  Pareto sweep at predeclared matched budgets (e.g., 1 s, 5 s, 15 s per decision) on identical
  hardware and thread allocation for both engines. First freeze target CPU/threads/SIMD
  baseline: current machine AMD Ryzen 7 PRO 8840HS (8C/16T, 28 GB RAM, no CUDA); a separate
  named low-end CPU test is required before any “low-end hardware” claim.
- Formal power calculation from observed paired SDs and intended effect before confirmation;
  dev/ablation seeds disjoint from confirmation seeds; 160-cluster legacy panels are reported
  as underpowered for small MP effects unless target effect is large enough (see M-1).
- Metrics: match-point delta primary, spread secondary with CIs, activation/switches,
  latency/p99, peak RSS, model size, no overrun, calibration (Brier/quantiles), ablations,
  opponent-archetype results. Report exact MDE for each panel; never reinterpret a failed
  gate post hoc.
- Rules/lexicon and release checks before any external claim: no NWL23/KLV2 redistribution;
  reproducibility only for users with legally local assets; open-lexicon track only if a
  legally open lexicon is confirmed; no claim of “better low-end hardware” until multi-budget
  matched measurements exist.

### 5.4 Paper viability after revision

| Plan | Paper angle | Strength of case |
|---|---|---|
| Phase 1 (H) succeeds | Compact learned evaluator + CPU Pareto + reproducible simulation search + rigorous ablations | Viable systems/empirical AI/game-AI paper; moderate novelty; strong if low-end Pareto and ablations hold |
| Phase 1 → Phase 2 (G) succeeds | Belief-conditioned compact neural search for imperfect-info combinatorial games | Highest novelty; requires positive full-game result + belief/search ablations + clean public-info release |
| Either fails | Negative-results/methodology: why proxy/tiny evaluators fail or how tiered falsification works | Workshop/arXiv/reproducibility fallback; not a strength paper |
| No result | No paper | Honest outcome; do not fabricate claims |

PaperOrchestra (or any writing agent) is optional drafting assistance only; it cannot validate
claims, citations, baselines, licenses, or novelty. All numbers/citations must be human-verified
and restricted assets excluded from releases.

## 6. Reset Plan, Budgets, and Numeric Gates

Keep the existing repo/evidence/harness intact; new branch/worktree only (e.g., `neural-reset`).
Do not delete current evidence or seed ledger.

| Milestone | Scope | Concrete gate / stop rule |
|---|---|---|
| **M-1** | Root-cause audit of 18 Tier-2 failures; verify existing Rust core maturity/parity; rules/lexicon/license decision | Written failure taxonomy + power table; if bug found, fix before ML. Stop if no clear reason to reset. |
| **M0** | Reuse/verify Rust rules/movegen/endgame + Macondo panel harness; benchmark current baseline at matched clocks | Parity/legal/clock tests pass; reproducible panel; named CPU latency baseline recorded |
| **M1** | CPU self-play/public dataset generation + feature pipeline (no KLV2 inputs); data/checkpoint versioning | ≥10^4–5×10^4 games feasible within ≤7 days CPU; hidden-info leakage tests pass; license clearance recorded |
| **M2** | Option H tiny evaluator trained and benchmarked offline | Held-out calibration/ranking improves over heuristic; single-eval ≤100 µs; training ≤24 CPU-hours/sweep |
| **M3** | Option H integrated in fast classical search; dev matched-clock panels vs classical Mitsake and Macondo/Quackle | Beats classical Mitsake on predeclared powered dev panel; then fresh confirmation panel with precomputed power; otherwise diagnose/pivot or stop |
| **M4** (conditional) | Phase 2 belief model + SO-IS-MCTS + compact neural ranker/value | Belief-conditioned likelihood tests/ESS sanity; ablations show gain over Option H; CPU latency gate passes |
| **M5** (conditional) | RL league/training + multi-budget Pareto + paper ablations | Independent powered confirmation result + reproducible named-hardware Pareto; else fallback paper |

**Stop rules:** if M2/M3 shows no measurable gain over classical baseline at matched clocks,
stop the neural branch or pivot to the negative-results paper; do not spend on Phase 2 or RL
without passing prior gates. If CPU-only training cannot meet M1/M2 budget, do not silently
assume external GPU—request explicit budget first.

## 7. Open Decisions for Owner

1. Approve Option H-first reset scope vs. a larger Phase-2 commitment; confirm reuse of existing
   Rust core (recommended) vs. rewrite.
2. Confirm compute availability: currently CPU-only/no CUDA; is external GPU training budget
   explicitly authorized, or must training stay within current CPU bounds?
3. Confirm rules/lexicon configuration and whether any legally open lexicon benchmark track is
   available; otherwise publish code/methods with local-only reproduction caveat and no
   restricted assets.
4. Confirm low-end hardware target class(s) for Pareto claims and match-clock budgets.
5. Confirm target venue (main-track vs workshop/arXiv/reproducibility) and acceptable
   negative-results fallback.
6. Approve M-1 root-cause audit before opening the `neural-reset` branch.
