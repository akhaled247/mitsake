# M655 preregistration: game-level search-credit bank

**Date:** 2026-11-15. **Primary family:** Compute allocation, sampling, and metareasoning (streak advances from 1 to 2). **Secondary:** Search runtime. **Class:** local legal-position resource/mechanism screen only; no opponent-strength, Macondo, EX-182, or promotion inference.

## Hypothesis and mechanism

On an exogenous sequence of legal NWL23 public roots, charging actual `depth2_cap_meter_elapsed_ms` lets a game-level finite credit ledger transfer unused per-turn cap to later roots. When the prior balance is positive, a cap-fill allocator can complete more depth-2 trials on that root while total cap-meter charges remain within cumulative credits. This is a work-allocation hypothesis. It does not claim that the extra trials improve move quality or game outcomes.

Create a fresh ledger for each four-root sequence. Credit `B=1,200ms` before each decision, carry signed unused balance/debt, and cap any requested turn limit at `H=6,000ms`. Control requests 1,200ms on each root and uses `candidates=12`, `trials=8`, `candidate_pool=equity_score_union`. Treatment uses the same candidate and trial settings; when the prior balance is positive, request `min(H, balance+B)` and switch only the allocator to `equity_score_union_capfill`. When the pre-decision balance is nonpositive, request `min(B, max(0,balance+B))` with the fixed 8-trial allocator. This matches M649's ordinary depth-2 width/trial/cap configuration while using entirely new local roots and no M649 outcomes. Debit the exact `depth2_cap_meter_elapsed_ms` from the returned stats, preserving any overrun as debt. Do not forgive debt or reset it between roots in a sequence. `isolated_trial_sampling=true` and per-sequence agent seed are paired across arms.

## Cohort and split

Use NWL23 and deterministic Greedy-vs-Greedy local games solely to produce public, legal root sequences. Collect the first four player-0 decision views at source plies 0, 2, 4, and 6 from ten fresh local seeds **65520001-65520010**. Seeds 65520001-65520005 are development for generator/integrity debugging only; 65520006-65520010 are held-out for the frozen resource comparison. Each saved view contains only the actor's rack and public unseen multiset, board, bag count, scores, phase, and rules state. Do not include opponent-rack or future-draw labels. Each sequence is an exogenous root stream: arm moves do not alter later roots. This intentionally isolates resource allocation and is not a game-strength sample.

Before treatment evaluation, freeze and audit all 40 roots. Require exactly four roots per game group, correct alternating source plies and player seat, tile-count invariants, legal root generation under NWL23, unique seed/group IDs, and disjoint development/held-out games. Reject the cohort without replacement if these gates fail. Do not inspect arm outcomes while building or validating roots.

## Endpoints and gates

**Primary:** total completed depth-2 trials on the 20 held-out roots, treatment/control ratio and paired per-game differences. A mechanism-screen pass requires (a) ledgers conserve exactly (`charged cap-meter ms + ending balance = 4*B` for each sequence), (b) no treatment sequence ends with negative balance, no requested cap exceeds 6,000ms, and (c) treatment completes at least 1.5x the control's total full depth-2 trials. A budget or integrity failure rejects this controller specification. A mechanism-gate miss with integrity intact is inconclusive for game-level allocation; do not retune on held-out roots.

Also report cap-meter time, effective cap, cap-hit count, fallback/full trial counts, per-root balance/caps, candidate visits, requested-versus-observed overrun, root-movegen and native-call wall time, game-cluster uncertainty (descriptive only, n=5), and move agreement. No positive resource result is a strength claim. No statistical significance threshold is applied to this five-group mechanism screen.

## Falsification, confounders, and stopping

Falsify the exact ledger implementation if a sequence violates conservation, leaks credit between games, loses debt, uses a cap over H, or debits an interval other than M654's exact cap-meter field. Falsify the preregistered useful-work prediction if the held-out ratio is below 1.5x with all gates passed; preserve the result and do not tune/replay the same cohort. If runtime or integrity fails, stop without replacement. Cap-meter elapsed is wall time and may exceed its requested limit due to in-flight work and finalization; debt must account for it. Root generation occurs outside the ordinary cap-meter interval, so report it separately. Fixed exogenous streams prevent arm feedback and limit external validity.

## Reproduction

From repository root, freeze the collector/evaluator source and current extension, then run:

```powershell
mitsake/.venv/Scripts/python.exe mitsake/scripts/m655_freeze_implementation.py
mitsake/.venv/Scripts/python.exe mitsake/scripts/m655_collect_roots.py
mitsake/.venv/Scripts/python.exe mitsake/scripts/m655_freeze_roots.py
mitsake/.venv/Scripts/python.exe mitsake/scripts/m655_evaluate_bank.py
mitsake/.venv/Scripts/python.exe mitsake/scripts/m655_analyze_resource_retry1.py
```

The evaluator must verify the root freeze before using held-out roots. Preserve raw roots, per-decision rows, logs, hashes, and report. No Macondo seeds or panel are used. If this screen passes, it authorizes only a separately preregistered decision-quality/competitive test; it does not authorize default changes. Since M655 advances Compute streak to 2, the next substantive hypothesis must use a different family.
