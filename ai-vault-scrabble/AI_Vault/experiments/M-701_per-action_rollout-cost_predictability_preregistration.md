# M701 preregistration: test whether Scrabble root-action rollout costs are predictable

**Date:** 2026-11-17. **Primary family:** Compute allocation, sampling, and metareasoning (streak 1 after switching from M700 Root candidate support). **Status:** preregistered diagnostic; no code freeze or local source-seed use yet.

## Hypothesis

Depth-2 rollout costs differ across root actions, and part of that action-specific cost persists across independently sampled opponent racks. If the first few trials of an action predict its later trial cost, a sequential cost-aware best-arm policy can spend a fixed wall budget more effectively than uniform allocation. M700's large equal-call wall gap motivates this mechanism, but M700 recorded only whole-root time and cannot establish per-action attribution or predictability.

The diagnostic tests only cost predictability. It does not test action quality or playing strength. The hypothesis is supported only if repeated per-action cost ordering is reliable out of sample; a whole-root treatment/control runtime difference is not enough.

## Frozen protocol

- Before any data generation, add per-candidate cumulative and per-trial elapsed time telemetry to the serial native depth-2 path, thread it through the existing Python `SearchStats`, and verify that telemetry does not change legal actions, full trial values, or counts on deterministic paired rack worlds.
- Generate one eligible public NWL23 root from each of 20 fresh local RandomAgent games, seeds 7010201-7010220. Select one root/game with no private racks or source outcomes serialized. Use the existing eight-action `equity4_score4_fill8` pool and fixed candidate order.
- On each root, run eight depth-2 trials per candidate (64 total) with uniform allocation, the existing max-score reply model, identical public state, common rack samples across candidates, and a 6,000ms per-root cap. Record each action's first four and last four full-trial costs separately, plus fallback/cap status. Repeat no root or seed.
- Primary metric: root-level Spearman rank correlation between per-action mean cost in trials 1-4 and trials 5-8; report median, mean, and root-bootstrap 95% CI. Secondary: within-root max/median cost ratio and repeatability of each action's log-cost rank. Warm native and lexicon before each measured root; instrumentation overhead is measured and disclosed.
- Minimum feasibility: at least 15/20 roots complete all 64 full trials without cap/fallback. Otherwise dispose as a feasibility failure; no replacement roots.
- Predictability gate: median per-root cost-rank Spearman >=0.60 and root-bootstrap 95% lower bound >0.30. A median <=0.30 or upper bound <=0.30 is evidence against useful action-specific cost prediction at this resolution; otherwise inconclusive. No scheduler may be tuned against these same cost observations.
- No Macondo seed use, competitive-strength inference, production default, champion, EX-182, or promotion change. All M701 local roots are development data; a future cost-aware strength test requires a new preregistration and fresh heldout data.

## Falsification and risks

The mechanism is falsified for this court if early per-action timing does not rank later per-action timing, even if aggregate candidate pools have different costs. If cost ranking is stable but expensive actions also have disproportionate strategic value, a cost-blind scheduler could still be preferable; this diagnostic cannot answer that question. If per-trial timing overhead is material or trial order/cache effects dominate, classify the measurement as inadequate and design an independent cost oracle before proposing adaptive allocation.

## External transfer record

Kanarios, Zhang, and Ying, *Cost Aware Best Arm Identification* (RLC 2024), model each arm with both a reward distribution and a cost distribution; they propose CTAS and a lower-complexity Chernoff Overlap rule, and show that ignoring heterogeneous cost can be suboptimal in their evaluated setting. Harding and Kandasamy, *Balancing Performance and Costs in Best Arm Identification* (NeurIPS 2025), formulate identification risk as sampling cost plus recommendation penalty and propose DBCARE. Transferable idea: model candidate-action value uncertainty jointly with its rollout cost. Assumptions that may fail here: stationary independent arm reward/cost samples and known cost distributions; Scrabble candidate costs depend on sampled rack, board geometry, move-generation caches, and shared state. Smallest next implementation after this diagnostic: if cost ranks replicate, compare a preregistered cost-aware scheduler and uniform scheduler on fresh roots under equal wall time against a heldout high-sample value reference. Sources and inspected versions are recorded in `M-700_post_disposition_three_family_slate.md`; no source code is copied.
