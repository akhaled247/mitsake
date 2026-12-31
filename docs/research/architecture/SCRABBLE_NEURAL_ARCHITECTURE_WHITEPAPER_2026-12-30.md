# Mitsake Neural Reset Whitepaper: Belief-Aware Neural Search for Scrabble

**Date:** 2026-12-30  
**Status:** Architecture proposal for owner evaluation; **no engine reset or implementation approved yet**  
**Scope:** What to build if Mitsake is reset on a new branch, which model class fits Scrabble as a
computer-science problem, and what is realistically publishable.

## 1. Executive Summary

**Recommendation:** reset toward a **hybrid belief-aware neural search** system, not a pure
CNN/DNN, not a vanilla AlphaZero clone, and not an end-to-end LLM policy.

The proposed system combines:

1. A fast deterministic **Rust rules/move-generation front end** and exact endgame solver.
2. A **compact structured neural network** with a board encoder (CNN or axial-attention hybrid),
   a **candidate-move ranker**, a **distributional value head** (quantile/win-probability forecast),
   and an **opponent/belief model** over hidden tiles.
3. **Imperfect-information search**: belief-weighted coherent worlds with determinized/IS-MCTS
   (or depth-limited expectimax), neural leaf values/priors, clock management, and exact
   bag-empty endgame.
4. **Supervised warm start + self-play RL** with a population/league, auxiliary calibration and
   distributional objectives, and low-end CPU inference (ONNX/quantized or native runtime).

This is the best strength/compute trade-off for Scrabble's huge legal action space, hidden
information, stochastic draws, long horizon, and high score variance. It is also the cleanest
paper story: **belief-aware compact neural search for imperfect-information combinatorial games**,
with strength ablations and a low-end hardware Pareto study.

**Bottom line on paper viability:** conditional but real. A paper is viable if the system either
(a) beats the historical/classical baseline or Macondo/Quackle at matched clocks, or
(b) demonstrates a clear strength-per-compute/low-end Pareto advantage with strong ablations.
If it does neither, the defensible fallback is a negative-results/methodology/reproducibility
paper—not a “better engine” paper.

## 2. Scrabble as a Computer-Science Problem

| Property | Implication for architecture |
|---|---|
| Two-player zero-sum, imperfect information | Hidden opponent rack and bag order cannot be solved as a perfect-information game. Beliefs/opponent modeling are central. |
| Stochastic chance (tile draws) | Determinization/expectimax/MCTS must average over coherent worlds; variance reduction matters. |
| Enormous branching factor | Most legal plays are irrelevant; need fast move generation plus **candidate ranking**, not a softmax over all word sequences. |
| Constraint-heavy legality | Lexicon, board geometry, cross-words, hooks, blanks, exchanges, and rack constraints demand a deterministic rules engine/action mask—specification rules are a hard boundary, not something a neural model can approximate away. |
| Long horizon + high variance | Final score margin/win probability is noisy; distributional/quantile value estimates and careful calibration beat a single uncalibrated scalar. |
| Bag-empty endgame | Becomes a perfect-information finite game; exact search is feasible and should remain exact. |
| Low-end / offline target | Tiny model + CPU-friendly inference + Rust search; no giant network or LLM at play time. |
| Restricted lexicons | NWL23/KLV2 and other restricted assets stay local; papers/code releases must exclude restricted data and document local-benchmark reproduction limits. |

Maven/Ginsberg-era systems showed that **simulation + opponent modeling + strong evaluation**
dominate naive deep learning here. Modern learned components are most useful where classical
engines are weakest: public-state value estimation, candidate ordering, move-history/opponent
inference, and endgame/leave calibration.

## 3. Architecture Choices and Paper Viability

| Architecture | Strength outlook | Main risk | Paper viability |
|---|---|---|---|
| **A. Pure classical search/heuristics (current Mitsake direction)** | Has hit a measurable wall: 0 externally validated default-on wins; 18 Tier-2 panel failures | Diminishing returns on incremental heuristics; proxy-to-full-game transfer failures | Low for a strength paper; medium only as negative-results/methods study |
| **B. Pure supervised CNN/DNN move predictor** | Unlikely strong: huge action space, distribution shift, no explicit search | Data/label scarcity; cannot reason over hidden worlds; exploitable | Low unless a novel method is demonstrated |
| **C. Perfect-information AlphaZero/MuZero clone** | Mismatched model: ignores hidden racks/bag/chance; may look strong on public positions but fail live | Wrong game-theoretic assumptions; expensive self-play; weak transfer | Low as a direct claim; reviewers will flag hidden-information flaw |
| **D. Vanilla RL (PPO/DQN/REINFORCE) on raw moves** | Sparse reward, huge discrete action space, high variance | Sample inefficiency; hard exploration; no formal belief state | Low to medium; only with strong structural priors |
| **E. Pure CFR/NFSP/ReBeL/sequence-form game theory** | Theoretically right for imperfect information | Compute/data complexity and implementation burden; hard to get strong full-game Scrabble in budget | Potentially high conceptual novelty, high feasibility risk; best as a follow-up or component |
| **F. LLM/token policy** | Poor fit for full-strength low-end play: latency, cost, move legality/grounding | Cannot efficiently search word placements; not offline/cheap; weak geometry | Low for strength; different paper at best |
| **G. Recommended: belief-aware hybrid neural search + candidate ranker + distributional value + opponent model + RL league** | Best realistic path to strength; neural parts target classical bottlenecks | Engineering complexity; belief/search integration; training budget; leak-proof public-state design | **Highest practical viability**: strength + ablations + low-end Pareto + methodology |

**Why G wins on paper viability:** it has a clear systems contribution (how to combine compact
neural evaluation with hidden-information search under a hard CPU budget), several falsifiable
scientific claims (belief conditioning, candidate ranking, distributional value, self-play),
strong baselines (classical Mitsake, Macondo, Quackle-style simulators), and a natural
reproducibility story. **Spec-guided RL** is useful only as a constraint layer (legal-action
masking, exact rules, clock limits)—not as a substitute for the belief/search architecture.

## 4. Proposed Architecture (Final Recommendation)

### 4.1 Core engine and interface

- **Rust core:** board/rack/bag state with public/private boundaries, DAWG/GADDAG-style legal
  move generation, cross-word/hook checks, exchange/blank handling, scoring, exact endgame
  solver (alpha-beta/transposition table, bag empty), and deterministic seedable world
  sampling.
- **Python layer:** training, data generation, evaluation orchestration, opponent adapters,
  analysis; no production path through Python at inference time.
- **Public view contract:** every feature/search input is derived from `PublicView` + own rack;
  privileged-state tests assert that true opponent rack/bag order never enters features,
  targets, or hidden-state diagnostics without explicit isolation.
- **Compatibility:** keep the existing Macondo/Quackle match harness and fresh-local seed
  protocol as external evaluation; do not change rules or validation gates.

### 4.2 Belief state and opponent model

Scrabble's hidden state is small enough to represent as a posterior over coherent worlds:

- Unknown tile pool (unseen tiles), opponent rack distribution, and remaining bag order.
- **Particle/world sampler:** generate coherent determinizations constrained by seen board,
  known own rack, tile counts, opponent move history, and pass/exchange behavior.
- **Learned opponent model:** neural network predicts opponent move/reply distribution and
  rack/tile likelihoods from public history; updates beliefs after each observed move via
  approximate Bayesian filtering/reweighting.
- **Search coupling:** determinized worlds are weighted by belief likelihood; never condition
  on the true opponent rack unless explicitly running an isolated privileged diagnostic.

### 4.3 Compact structured neural network

**Input/encoder**

- **Board encoder:** residual CNN over 15×15 board channels (letters, blank, premium squares,
  cross-word checks, anchors, lane openness, recently played regions); optional axial-attention
  Transformer layer over rows/columns for long cross-word interactions. CNN is the default for
  low-end latency; axial attention is a research ablation.
- **Global state encoder:** MLP/small Transformer over own rack tile-count vector, scores, turn,
  bag count, unseen counts, move-history summary, and phase.
- **Candidate move encoder:** shared MLP over explicit move features (score, bingo, leave
  equity/proxy, cross-score, board exposure/openness, hooks/extensions, exchange size, turn
  variance) plus spatial placement encoding; scores candidate moves relative to the same
  public state (listwise ranker/pointer over generated legal candidates).

**Prediction heads**

1. **Distributional value:** quantile/expectile vector for final score margin; calibrated
   win-probability head for match play. Report both match points and spread in evaluation.
2. **Candidate policy/rank logits:** listwise ranking prior over legal candidate moves; used for
   move ordering/pruning and MCTS priors, never as the sole legality mechanism.
3. **Opponent/reply model:** predicted reply distribution/reply value from public state.
4. **Auxiliary calibration losses:** leave/next-turn score, calibration/coverage diagnostics.

**Budget:** target approximately **5–20M parameters**, int8/ONNX or native CPU runtime, peak
memory well under ~500 MB, and a configurable inference budget (e.g. batch scoring candidates
within tens of milliseconds per decision on a named low-end CPU; full decision inside the
matched clock). Target inference hardware must be fixed in the protocol before tuning.

### 4.4 Search and clock policy

- Generate all legal candidates; deduplicate/rank top candidates by learned prior + classical
  features.
- Run **belief-weighted determinized IS-MCTS/PIMC** or depth-limited expectimax over coherent
  worlds with neural leaf values; maintain information-set consistency (avoid illegal
  world-specific clairvoyance in the selected action).
- **Exact endgame switch** with bag empty (alpha-beta/transposition, time-aware); learned value
  may order/prune but must not corrupt exactness.
- **Clock allocator:** adaptive root budget from remaining clock, move number, value
  uncertainty/variance, and candidate margin; fallback to classical engine on timeout.
- Log search trees, world counts, inference latency, and decision traces for ablation/paper
  artifacts.

### 4.5 Training pipeline

1. **Supervised warm start**
   - Generate public-information self-play games using a strong legal classical baseline and
     later a league of checkpoints.
   - Train distributional value, candidate ranker, and opponent/reply heads on game outcomes
     and search targets. If using external engine games is legally permitted, document license,
     do not copy source, and keep restricted lexicons local; otherwise self-play only.
2. **Self-play RL (impersonal/imperfect-information aware)**
   - AlphaZero-style search-improved policy/value targets from IS-MCTS/determinized search, or
     off-policy RL; league/PFSP population with frozen checkpoints and classical/opponent
     baselines.
   - Objective: win/match points primary, score margin/spread secondary; distributional and
     calibration auxiliary losses; no post-hoc reward/criterion changes.
   - Track sample efficiency, Elo/MP progression, calibration, and exploitability/opponent
     diversity.
3. **Optional game-theoretic extension**
   - If self-play plateaus or opponent modeling is the bottleneck, add CFR/NFSP-style belief/
     strategy training or ReBeL-style belief-value iteration as a bounded research branch, not
     as an up-front rewrite.

### 4.6 Low-end evaluation and deployment

- Single quantized model + Rust search, CPU-only; no network calls.
- Report latency/turn, decisions/sec, peak RSS, model size, and strength vs matched classical
  baseline and Macondo/Quackle across named low-end hardware.
- Keep a classical fallback path for timeout/unsupported hardware; verify legality and parity
  invariants before any strength claim.

## 5. Paper Viability and Publication Plan

### 5.1 Primary paper framing (if results are positive)

**Title direction:** *Belief-Aware Compact Neural Search for Scrabble / Imperfect-Information
Combinatorial Games.*

**Potential contributions**

1. A reproducible hybrid architecture combining belief-weighted determinized/IS-MCTS with a
   compact board/candidate neural evaluator under a strict low-end CPU budget.
2. Evidence on what matters: candidate ranking vs value vs belief/opponent model vs RL
   fine-tuning, measured with matched-clock full-game panels and calibration.
3. A **strength-per-compute / low-end hardware Pareto** claim (latency, memory, inference
   budget vs Macondo/Quackle/classical baseline), only if benchmarks are honest and repeatable.
4. A public-info-only, leak-audited implementation and evaluation harness (with restricted
   lexicon assets excluded from release).

**Required positive evidence before claiming a strength paper**

- Statistically supported win over classical baseline at matched fair clocks on fresh local
  seeds (predeclared gates; existing 160-cluster panel scale or justified power).
- Ideally competitive with or beating pinned Macondo/Quackle on full-game match points with
  reported uncertainty; spread secondary.
- Clear ablations isolating neural value, candidate ranker, belief/opponent model, search
  determinization, and RL; calibration and failure analysis.
- Named low-end hardware inference measurements and reproducibility instructions; no official
  seed consumption for exploratory claims.

### 5.2 Fallback paper if strength does not reach threshold

A rigorous **negative-results / methodology** paper remains viable at arXiv/workshop/
reproducibility venues: *what fails when compact neural evaluation meets imperfect-information
Scrabble search, and why*, with the 18 prior Tier-2 failures as context and controlled ablations
of the new architecture. Top-tier main-track acceptance is unlikely without a positive strength
or Pareto result, but the work is still useful and publishable in the right venue.

### 5.3 Practical publication constraints

- Do not redistribute NWL23/KLV2 or other restricted assets; state local-only replication
  requirements and avoid restricted-data transfer.
- Prefer public-information claims; any retrospective/privileged diagnostic must be isolated
  and clearly excluded from production/confirmation evidence.
- PaperOrchestra/automated writing tools can help turn structured Idea Summary + Experimental
  Log into a draft, but cannot create novelty or validate claims; manually verify all citations,
  numbers, baselines, and license terms. Use simulated-review scores only as diagnostics.
- Before claiming novelty, do a focused literature review of Scrabble/word-game AI
  (Maven/Ginsberg, Quackle/Macondo-style simulation search, neural word games, imperfect-info
  MCTS/ReBeL/CFR) and position the contribution honestly.

## 6. Reset and Execution Plan (New Branch Only)

Keep the current repo, evidence tree, harness, and constraints intact; create a new branch or
worktree (e.g. `neural-reset`) rather than deleting the current Mitsake history.

| Milestone | Deliverable | Go / kill gate |
|---|---|---|
| M0 | Rust rules/movegen/exact-endgame baseline + Macondo panel reproduction | Legal/parity/clock tests pass; panel harness reproducible |
| M1 | Public-view dataset + feature pipeline + training logs | No hidden-info leakage; throughput sufficient for 10^4–10^6 games |
| M2 | Supervised distributional value + candidate ranker | Offline calibration/ranking improves; CPU inference inside budget |
| M3 | Determinized/IS-MCTS integration + clock allocator | Beats classical baseline on matched-clock dev panels; otherwise diagnose/pivot |
| M4 | Learned belief/opponent model + ablations | Belief/search ablation shows real gain, not just tuning noise |
| M5 | Self-play RL league fine-tune + low-end Pareto benchmark | Independent full-game panel result + reproducible hardware metrics |

If M3/M4 show no measurable full-game gain over classical at matched clocks, stop and either
pivot to the CFR/ReBeL-style research branch or write the negative/methodology paper—do not
burn the queue on undirected tweaks.

## 7. Key Risks and Owner Decisions

1. **Compute budget and time:** self-play + neural search training is materially more expensive
   than the current harness; decide GPU/CPU training budget and wall-clock horizon before M1.
2. **Model backbone:** default CNN + candidate MLP for low-end latency; axial-attention
   Transformer is a promising ablation if CPU budget allows. Avoid large models initially.
3. **External data/opponents:** confirm license/terms for using local Macondo/Quackle game logs
   or self-play only; never copy opponent source into Mitsake; keep restricted assets local.
4. **Target hardware:** name the low-end CPU/RAM class for the Pareto claim and freeze the
   inference protocol before evaluating strength.
5. **Publication target:** main-track ML/game-AI venue requires a positive result; arXiv/
   workshop/reproducibility is the realistic fallback if the hybrid is informative but not
   stronger.
6. **Main-branch preservation:** reset must be additive on a branch/worktree; current research
   artifacts, seed ledger, and constrained-asset handling remain untouched.

## 8. Decision Summary

| Question | Recommendation |
|---|---|
| Best model family? | **Belief-aware hybrid neural search**: compact board/candidate CNN/Transformer + distributional value + opponent model + IS-MCTS/determinized search + self-play RL |
| Pure AlphaZero? | No — imperfect information/chance and huge actions require belief/determinization and move generation |
| Pure supervised DNN? | No — weak without search; useful as warm start/evaluation |
| Pure CFR/ReBeL? | High-risk, high-novelty follow-up/component; not the initial reset |
| Low-end claim? | Only with fixed-hardware inference/memory/latency Pareto benchmarks; plausible with compact quantized model + Rust search |
| Paper viability? | **Conditional / medium-high** if strength or Pareto result lands; strong fallback as methodology/negative-results paper; PaperOrchestra is drafting help, not evidence |
