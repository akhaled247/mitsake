# M862 preregistration: common-world pairing inside fixed-budget SR-MCTS

**Primary family:** fixed-budget tree search / Compute allocation. **Stage:** Tier 2 synthetic algorithm test with a fresh confirmation partition. No Scrabble lexicon, position, seed, Macondo, cloud resource, or production code.

## Hypothesis and novelty

In a fixed-budget stochastic max-min tree whose leaf returns share an aligned zero-mean world shock, applying common-random-number coupling to the tree-aware Successive Rejects algorithm SR-MCTS will lower root-action misidentification relative to independent-leaf SR-MCTS at the same maximum number of leaf evaluations. The mechanism is that paired world shocks cancel in the empirical cross-subtree and within-subtree gaps used by SR-MCTS. The benefit should weaken under a null shock and may reverse when shock loadings differ across subtrees.

This is a new coupling of two known mechanisms: SR-MCTS from Li, Nguyen & Jun (arXiv:2605.11324v1, 2026), and common-world paired rollouts from prior Mitsake experiments M372/M385/M386. The paper's independent-leaf sub-Gaussian theorem does **not** cover the paired treatment. This experiment tests the finite empirical claim only and makes no theorem-transfer claim.

## Exact max-min tree and stochastic leaves

There are K=4 root actions, each with L=4 opponent-response leaves. The exact leaf-mean matrix is:

```text
[[ 0.20, 0.35, 0.43, 0.48],
 [ 0.17, 0.30, 0.42, 0.47],
 [ 0.06, 0.24, 0.35, 0.46],
 [-0.04, 0.16, 0.32, 0.44]]
```

The exact action value is the minimum leaf mean in each row: `[0.20, 0.17, 0.06, -0.04]`; root action 0 is uniquely optimal with gap 0.03. With registered epsilon 0.015, only root action 0 is epsilon-good.

For each leaf `(i,j)` and sample index `t`, reward is `mu[i,j] + 0.30*c[i]*Z[t] + 0.12*E[i,j,t]`. `Z` and every `E` are independent Rademacher variables within their specified indices; rewards remain in [-1,1]. Three preregistered shock regimes:

- **Aligned:** `c=[1,1,1,1]`. In the paired arm, every leaf uses the same `Z[t]` at sample index t. In the independent arm, each leaf uses an independent `Z[i,j,t]`.
- **Null:** `c=[0,0,0,0]`; paired and independent world modes have identical marginals and no shared shock.
- **Heterogeneous:** `c=[1,1,-1,-1]`; the shared shock cancels within two root pairs but changes cross-pair comparisons. This is an adverse-structure diagnostic, not expected to benefit pairing.

All arms share the same idiosyncratic `E[i,j,t]` tape per seed and leaf; this pairs algorithm outcomes across methods without changing any leaf marginal. Exact rational enumeration of the means and max-min values is independent of treatment code. The runner separately verifies reward bounds and that paired/independent leaves have identical registered marginal distributions.

## Algorithms and work accounting

1. **Treatment:** faithful reimplementation of Algorithm 2 SR-MCTS: phase-based cumulative leaf targets `n_k = ceil((T-KL)/(H_(KL)*(KL+1-k)))`, empirical subtree minima, paper-defined empirical gap for each active leaf, and its safe rule that removes a whole non-best subtree only when all active leaves in that subtree attain the largest gap; otherwise remove one largest-gap leaf. Tie-breaking is fixed by ascending `(root, leaf)` index. Run with common-world `Z[t]` shared across leaves.
2. **Primary control:** identical SR-MCTS schedule, gap calculation, and elimination code, but independent `Z[i,j,t]` per leaf.
3. **Reference controls:** uniform leaf allocation with paired worlds and with independent worlds. Each evaluates every leaf `T/(KL)` times and recommends the largest empirical subtree minimum.

Maximum budget `T=2048` leaf evaluations per algorithm/scenario/seed; report actual count, each leaf count, phase schedule, eliminations, exact action value, recommended action, simple regret, and epsilon-good status. SR-MCTS may stop when only one subtree remains and use fewer than T; it may never exceed T. Uniform controls use exactly T. Equal maximum compute caps are the primary fairness condition; unused evaluations are reported.

## Streams and confirmatory design

- Discovery streams: `8620001-8620128`.
- Held-out confirmation streams: `8620129-8620256`.
- Each stream runs all four algorithms under all three shock regimes with common per-leaf idiosyncratic tapes. No stream is rerun. No parameter or algorithm changes may be made after discovery results are inspected.
- One-shot runner cap: 30 seconds combined with focused tests. Stop on hash mismatch, correctness failure, missing output, or timeout; no retry.
- Paired bootstrap for confirmatory treatment-minus-control differences: 20,000 resamples of the 128 confirmation streams, fixed bootstrap seed `86208600`, one-sided 95th-percentile lower bound.

## Primary metrics and gates

Primary comparison is paired SR-MCTS versus independent SR-MCTS on the aligned regime, evaluated on the 128 held-out confirmation streams. Define improvement per stream as `1[control wrong] - 1[treatment wrong]`.

1. Exact oracle returns `[0.20,0.17,0.06,-0.04]`, unique best action 0, epsilon-good set `{0}`; every reward remains in [-1,1]; all methods stay within T.
2. On aligned confirmation, treatment misidentification rate is lower by at least 0.10 and the paired-bootstrap one-sided 95% lower bound for mean improvement is above zero.
3. On null confirmation, paired SR-MCTS is non-inferior to independent SR-MCTS within a 0.05 absolute misidentification margin (one-sided bootstrap lower bound for treatment-minus-control improvement > -0.05).
4. Report heterogeneous-shock confirmation without a superiority gate. A loss there narrows the hypothesis to aligned common shocks and must be preserved.
5. Report paired and independent uniform baselines to distinguish the coupling effect from tree-aware allocation; no additional superiority claim is preregistered for these baselines.
6. The source algorithm's phase counts, active leaf set, subtree minima, and elimination invariants must match an independently written exact reference on small deterministic tables. No leaf may be sampled after elimination; no active subtree may be eliminated by single-leaf deletion if that would violate the paper's registered whole-subtree case.

A gate failure is not evidence for changing thresholds or reusing streams. Discovery streams are descriptive; only confirmation streams adjudicate gates. Passing supports a synthetic correlated-return allocation mechanism only. It does not justify minimax deployment in Scrabble; Macondo's stochastic opponent-policy objective and hidden-rack legality require a separate transfer study.

## External source transfer

Li, Yinan; Nguyen, Tuan; Jun, Kwang-Sung. *epsilon-Good Action Identification in Fixed-Budget Monte Carlo Tree Search*, arXiv:2605.11324v1, 11 May 2026, https://arxiv.org/abs/2605.11324. Algorithm 2 uses tree-aware Successive Rejects with gap-based leaf/subtree elimination; paper experiments compare uniform, bottom-up SAR, and SAR+Compare on synthetic 10x10 max-min trees, with 1,000 trials. Its fixed-budget guarantee assumes independent sub-Gaussian leaf rewards. M862's common-world coupling violates independence, so the paper guarantee is not claimed for the treatment. No source code copied.

## Freeze-first

Implement the exact independent oracle, SR-MCTS, paired/independent leaf samplers, uniform controls, focused tests, and runner in isolated files. Freeze the slate, this preregistration, all code, interpreter/version, exact commands, seed manifest, and hashes before any test or result-producing execution. Run focused tests and one runner once under 30 seconds. Preserve negative results and all sample/cost logs.
