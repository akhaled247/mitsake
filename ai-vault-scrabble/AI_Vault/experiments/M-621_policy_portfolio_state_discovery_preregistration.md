# M621 preregistration: policy-portfolio quality-diversity state discovery

**Status:** preregistered before generating M621 games. **Date:** 2026-11-14.
**Primary family:** Other — adversarial position discovery / quality-diversity state generation.
**Question:** Does a diverse legal policy portfolio produce reachable NWL23 bag-empty states in rack/branching cells missed by homogeneous greedy self-play, with enough low-branch states for independent exact reference values?

## Hypothesis and mechanism

M619 found zero states in 48 homogeneous greedy games. A generator that changes behavior near bag-empty play can avoid skipping the entire 7–10-tile combined-rack window: short-shedding policies leave tiles on both racks and move the combined rack total through the target interval. Stochastic score selection diversifies board trajectories. A descriptor archive retains states from multiple rack-size and legal-branching regimes rather than one global generator winner.

**H1:** at least four development states in descriptor cells with <=32 legal root plays pass public reconstruction and complete independent exact evaluation, and at least one has baseline regret >=20 points. This only establishes the feasibility of the new state-generation mechanism and opens same-cell held-out evaluation.

## Compared generation families

The frozen four-policy population is: (1) existing `GreedyAgent`; (2) score-top stochastic selection (uniform among top-four legal plays); (3) short-shed-to-10 (when bag empty and combined rack >10, prefer a legal move that sheds exactly enough tiles to reach 10 while leaving at least one tile); (4) minimum-shed (when bag empty, prefer the legal move placing the fewest tiles while leaving a nonempty rack). All policies use ordinary legal move generation and `Game.apply`; before the bag empties, non-greedy policies use their declared score-top stochastic rule. Each policy plays both seats against itself.

This is policy-portfolio illumination, not evolutionary coevolution. Policies and descriptors are frozen before collection. No adaptation based on M621 outcomes.

## Frozen cohort, descriptor archive, and split

- Fresh diagnostic seeds `62110001–62110064`, not benchmark seeds and not reused from M614/M619 or opened cohorts.
- Seed order is split: first 32 development, last 32 held-out. Policy assignment cycles deterministically through the four policies within each half (eight games/policy/split).
- Capture at most the first eligible nonterminal state per game: bag empty, combined rack size 7–10, and 1–64 legal root plays. Record actual racks in the restricted diagnostic artifact and validate the public view reconstructs them from unseen tiles.
- Descriptor cells are rack total 7–8 or 9–10 × root legal plays 1–12, 13–32, or 33–64. Retain at most two states/cell/split in seed order. Record source policy, board occupancy, score lead, root/opponent rack sizes, and exact legal count. Selection does not inspect engine or oracle outcomes.
- Generate at most 64 games with a 600-second cap. Hash/freeze the full cohort, including held-out states, before computing baseline decisions or oracle values.

## Evaluation

- Gate states by public-view reconstruction, 100-tile/two-blank invariant, exact board/scores/turn, and legal-move identity.
- Development exact-reference evaluation is restricted to descriptor cells with <=32 root plays. Use frozen champion-config `SearchAgent` on the current checkout (registered depth 1, legacy utility, max-score reply, score-sacrifice guard, exact threshold 6; source changes are hashed and the result is not called the historical champion binary) and a separately implemented unpruned full minimax oracle. Record each legal root action's exact terminal-spread value and baseline-action regret.
- Independent oracle cap: 30,000 recursive calls/state; aggregate cap 300 seconds. Capped rows are feasibility outcomes, not values. No production exact solver call is used by the reference.
- Development opening gate: >=4 completed legal states and at least one regret >=20 points. If it fails, do not evaluate held-out oracle values.
- If it passes, evaluate held-out states only in descriptor cells represented among completed development states, with identical checks/caps. A same-cell held-out regret >=20 recurs as a diagnostic witness; this still does not establish ordinary-play strength or authorize any engine change.
- Primary feasibility metrics: eligible states per policy/cell, validated states, completed oracle states, call/runtime cost. Strategic metric is exact regret, descriptive unless held-out replicates.

## Falsification and limits

- Zero eligible or reconstructed states falsifies the portfolio's feasibility claim in this sampling budget.
- States appear only under one source policy/cell: archive demonstrates narrow support, not general coverage; preserve that anomaly and do not relabel it broadly.
- Most low-branch states hit the oracle cap: state generation succeeds but exact-reference feasibility fails.
- No development regret >=20 or no held-out recurrence: no general move-quality weakness claim.
- No strength inference, no opponent-panel run, no changes to official ladder rules, benchmark thresholds, defaults, champion, or promotion state.

## Reproduction and artifact requirements

Before collection, freeze runner/source/lexicon/runtime hashes. Save per-seed collection statuses, policy and cell descriptors, immutable cohort JSON/hash, integrity checks, source per-action oracle rows, and separate development/held-out results. Reproduce with `mitsake/.venv/Scripts/python.exe mitsake/scripts/m621_policy_portfolio_state_discovery.py`. Do not rerun the seed block or tune generator policies on held-out outcomes.
