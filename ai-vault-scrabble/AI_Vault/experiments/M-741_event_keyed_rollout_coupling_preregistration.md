# M741 preregistration: event-keyed common-random-world coupling

**Status:** preregistered, pre-implementation. **Date:** 2026-11-19. **Primary family:** Compute allocation, sampling, and metareasoning. **Secondary family:** Search structure. The family streak advances only if the mechanism is evaluated; M740 was infrastructure-only.

## Hypothesis and mechanism

In shallow stochastic Scrabble search, candidate actions can consume random draws and invoke randomized policy choices along different control-flow paths. A sequential PRNG seeded identically for each action can therefore assign unrelated random values to corresponding latent events. M741 tests whether an event-keyed coupling—where a world is sampled once and random policy/tile events use stable keys `(world_id, public_ply, event_kind, ordinal)`—induces more positive covariance between same-world root-action returns than independent streams or same-seed sequential streams. At equal rollout count, this should reduce variance of paired action-value differences and lower simple regret against an exact finite-world reference.

This is a conditional claim. Common random numbers can increase variance under negative covariance, and event alignment can corrupt marginals if its keys do not preserve the underlying without-replacement tile process. Marginal parity is a hard correctness gate; positive covariance is measured, not assumed.

## Treatment and controls

- **Treatment:** Construct each public-conditional latent world once from the exact unseen tile multiset. Reuse that hidden rack and bag permutation for all root actions. Derive stochastic reply-policy choices from a counter-based keyed stream using immutable replicate/world identity and canonical public event identity, so action-specific control flow does not shift unrelated random draws.
- **Control 1:** Independent latent worlds and independent per-action policy streams.
- **Control 2:** Shared latent worlds, but ordinary per-action sequential PRNG streams initialized with the same replicate seed.
- All arms use the same root actions, frozen reply policy, rollout count, legal move generator, and terminal evaluator. Calls and completed rollouts are exactly matched. No adaptive allocation or tuning is included.

The key mapping, tile-without-replacement construction, reply policy, candidate support, rollout depth, and terminal evaluator will be frozen before exact reference values are computed. A marginal mismatch invalidates the treatment; it cannot be repaired by changing keys after inspecting value results.

## Tier 1: correctness and feasibility

Create deterministic legal NWL23 public states without random seeds. Amendment02 specifies seedless canonical-deck self-play; amendment03 fixes six deterministic deck rotations to ensure enough distinct low-bag turns without value-based search. Each state must have a nonempty bag, at least three legal root plays, at least eight possible hidden-rack assignments, and a finite exact joint hidden-rack/bag-world space small enough to enumerate under 30 seconds and 1 GiB. Require six valid states, two each at bag sizes 1, 2, and 3. If this fixture gate fails, dispose M741 as fixture infeasible; no replacement seed, rotation, or loosened bounds.

On enumerable states, independently enumerate exact world probabilities and verify:

1. Each arm's sampled hidden-rack, bag-order, reply-action, and return marginals match the exact process within the preregistered exact tolerance (tile/rack probabilities within `1e-12`; exact discrete policy frequencies must match enumeration).
2. Root board, rack, bag multiset, and public history are unchanged by each counterfactual evaluation.
3. Same `(world_id,event_key)` yields the same random variate across root actions; different event keys do not alias in the enumerated fixture.
4. Every returned play is legal and every tile remains conserved.

No rollout covariance, regret, or action-value results are examined until these checks and source hashes are frozen.

## Tier 2: mechanism isolation

Use six preregistered deterministic fixture states, with no training/heldout reuse. For every state, enumerate exact expected return per root action under the frozen stochastic reply policy and tile process. Freeze the top six common legal root actions before sampling. Evaluate all three arms at 32, 64, 128, and 256 worlds per action, with 64 replicate blocks per state generated from a fixed PCG64 seed recorded in the implementation freeze. Equalize full simulated decision count, not wall time; report wall time separately.

Primary metric: treatment-to-independent-control ratio of paired action-difference variance, averaged across all unordered root-action pairs and states at 128 worlds. Secondary mechanism metrics: return covariance distribution and 256-world simple regret against the exact best action. Compare event-keyed treatment to both controls with paired state/replicate bootstrap intervals (20,000 replicates, PCG64 seed fixed in the implementation freeze).

**Mechanism pass:** marginal correctness passes; variance ratio point estimate `<=0.80` and 95% upper bound `<1.0` versus independent control; and simple-regret mean is no worse than either control by more than 0.25 spread points. **Evidence against:** variance-ratio 95% lower bound `>=1.0`, or simple-regret treatment harm CI lower bound `>0.25`. Otherwise inconclusive. Do not change thresholds after results.

This diagnostic can establish a sampling-mechanism benefit only. It cannot establish general playing strength, opponent generalization, or promotion eligibility. A later fresh competitive test would require its own preregistration, compute-matched Macondo panels, held-out seeds, and official promotion court.

## Falsification, contamination, and resource limits

The hypothesis is falsified for this fixed rollout policy/fixture distribution if the upper confidence bound fails the variance gate, or the treatment materially worsens simple regret. A marginal-distribution or tile-conservation error is an implementation failure and immediate stop. Fewer than six eligible deterministic fixtures is a feasibility failure; no random-seed substitute is allowed. All M740 fixture/source seeds are retired or unused as recorded; M738 root/event data, M739 action labels, and M739 outcomes are excluded from tuning. M373/M674 are literature/history controls only, not reused samples.

Hard bounds: 30 seconds / 1 GiB per exact fixture, 256 worlds per action per arm per state, 3,400,000 total rollout calls (the registered maximum is 3,317,760), and 3,600 seconds aggregate wall time. Stop immediately on any cap breach or invariant failure. No Macondo seeds are needed or reserved for this diagnostic.

## External research and provenance

Glasserman & Yao (1992), “Some Guidelines and Guarantees for Common Random Numbers,” *Management Science* 38(6), https://pubsonline.informs.org/doi/abs/10.1287/mnsc.38.6.884: paired-difference variance depends on induced covariance; synchronization alone is not a universal improvement. “Realizing Common Random Numbers: Event-Keyed Hashing for Causally Valid Stochastic Models,” arXiv:2603.11084 (2026), https://arxiv.org/abs/2603.11084: event identity can stabilize random inputs across counterfactual branches with different control flow. Both are algorithmic references only; no source code is copied. Original evaluation settings differ from Scrabble and do not establish transfer.

## Seed/data policy and promotion

Deterministic fixtures only; no game seeds are reserved. Freeze fixture bytes, legal-move set, exact-world enumerator, event-key mapping, source hashes, bootstrap seed, and test commands before opening any Monte Carlo value output. Preserve all preexisting repository work. The production champion, defaults, benchmark thresholds, and promotion gates remain unchanged. No commits or pushes.

## Reproduction and next action

From `mitsake/`, after implementation and freeze:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=line --override-ini addopts= -q tests/test_m741_event_keyed_coupling.py
.\.venv\Scripts\python.exe scripts/m741_validate_tier1.py
.\.venv\Scripts\python.exe scripts/m741_tier2.py
```

Next implement only the deterministic exact-world fixture enumerator and event-key marginal/parity tests. Do not execute Tier 2 until Tier 1 passes and source/fixture hashes are frozen.
