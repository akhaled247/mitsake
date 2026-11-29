# M867 preregistration: policy-population coverage for low-bag root sourcing

**Primary family:** Data, opponent characterization, and empirical behavioral models. **Stage:** local source-feasibility screen only. No root states, hidden racks, candidate ranks, values, Macondo results, or strength outcomes are retained.

## Hypothesis and mechanism

At the same number of game seeds, sourcing roots from four deterministic Greedy/Heuristic seat profiles will produce broader eligible descriptor coverage than Greedy-vs-Greedy alone. This tests whether M865's narrow support was partly caused by its single self-play policy, before considering fixture synthesis or changing eligibility.

The treatment is a fixed profile population: GG, GH, HG, HH. The control is GG. For each fresh seed, run one treatment profile and one GG control with the same initial shuffle seed. Profile assignment cycles deterministically across the four profiles; both seats and seed assignments are frozen before execution. This is a state-source mechanism, not PSRO training or an opponent-strength evaluation.

## Frozen eligibility and descriptors

Use the exact M865 root predicate and 24-cell descriptor without modification: bag count 1/2; both racks size 7; 2-32 exact distinct hidden rack/bag worlds; 12-120 legal plays; dimensions remain bag band, world-count band, branching band, and board-occupancy band. Capture only the first eligible root per game. Persist only seed, arm/profile, game/turn index, eligibility, descriptor, and completion status. Never persist the board, racks, history, actions, or values.

Seeds 8661001-8661128 are paired source identities. Run two games per seed: control GG and treatment profile `(offset // 2) % 4`, where `offset=seed-8661001`. Thus each arm invokes exactly 128 games, each treatment profile invokes 32 games, and each profile has 16 even-seed and 16 odd-seed games. The first-rack tile permutation is paired through the same game seed. This is a fresh local simulator frame, not an official/Macondo benchmark seed. Run a collision audit before invocation.

## Metrics, gates, and budget

Primary descriptor metric: count of descriptor cells containing at least one eligible root in **both** even-seed and odd-seed subsets, separately for treatment and control. Advancement of this feasibility screen requires treatment coverage >=4 cells and at least 2 more common cells than control. This fixed practical gate is descriptive and does not claim a strength gain. Also report eligible-root counts/rates, union descriptor coverage, per-profile coverage, pairwise paired-seed eligibility changes, and missing-cell identities.

Tier-1 integrity requires exact seed/arm/profile binding before `Game.new`, 128 treatment + 128 control invocations with no duplicates, equal game counts, exact predicate/descriptor parity with M865 boundaries, no private state in durable output, and journaled per-game completion. Any integrity failure invalidates the run. Hard wall cap is 900 seconds. The frame is one-shot; any invocation retires all 8661001-8661128 and there is no replacement. Do not save partial root states or calculate regret.

If the coverage gate fails, close this source-population mechanism and move to a new slate. Do not add policies, increase games, change bins, or use M865 events as data. A pass authorizes only a new separately registered source cohort for the previously untested QD regret question, with fresh labels and exact-value feasibility. It does not authorize engine integration, panel evaluation, or a strength claim.

## Falsification and confounders

If treatment coverage is below 4 or gains fewer than 2 shared cells over its fresh matched GG control, the policy-profile population fails this preflight under the registered 128-seed budget. This does not prove every policy population is ineffective. Coverage may change because policies alter tempo, exchanges, end states, and rack turnover; those are parts of the source mechanism, but not evidence of representativeness. Same-seed pairing controls the initial randomized tile order, not later policy-induced state divergence. The M865 264-game observations are context only and are not used in this contrast.

## Prior art and transfer

Lanctot et al., *A Unified Game-Theoretic Approach to Multiagent Reinforcement Learning* (NeurIPS 2017), https://proceedings.neurips.cc/paper_files/paper/2017/file/3323fe11e9595c09af38fe67567a9394-Paper.pdf. PSRO expands a policy population and samples opponents from a meta-strategy; the paper's goal is empirical game solution and strategic robustness. M867 transfers only fixed population sampling to a source-distribution diagnostic. It does not implement PSRO, compute a meta-strategy, or claim equilibrium coverage. No code is copied.

## Freeze-first execution

Implement isolated profile binding/eligibility audit and one-shot runner, with focused tests for pairing, equal work, profile balance, descriptor bins, privacy-safe output, and no resume. Freeze this document, M866 slate, code/tests/dependencies, exact seed range, interpreter, local lexicon and source hashes before tests. Run focused tests once; only if they pass, run the paired 256-game frame once under 900 seconds. Preserve raw per-game public metadata and aggregate output. No production/champion/default change.
