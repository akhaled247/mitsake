# M737 preregistration: batched diagnostic move policy

**Date:** 2026-11-19. **Primary family:** Search structure and endgame solving (streak 1 after M736). **Secondary:** Root candidate generation/action support. **Class:** opt-in candidate and staged competitive confirmation; no champion/default change without existing adoption gates.

## Hypothesis

Under the same 1,200ms maximum decision clock, an opt-in move policy that evaluates a broader legal root support with the M736 exact-parity batch kernel on common hidden-rack worlds will improve paired spread against Macondo `macondo-simming` versus `champion-guarded-legacy-depth1`. The engine currently uses six candidates, four depth-1 legacy trials. M736 established a 5.386x median speedup for the fixed-world depth-2 diagnostic, but that result is performance-only and does not imply strength.

## Frozen candidate policy

1. On a public view with rack size 7, bag count >=8, and at least 12 legal plays, generate and freeze the first 12 native/Python-parity `equity_score_union` actions. Preserve ordering.
2. Derive evaluator seeds from the candidate's frozen per-agent RNG. Sample physical opponent racks without replacement from the public unseen multiset. Each world is shared across all 12 actions.
3. Score the action x world matrix with the native M736 batch API using `transition="legal_state"`, `reply_model="max_score"`, WESPA terminal handling, and the existing one-response counter. Choose the action with highest arithmetic mean; ties choose the earliest candidate.
4. Start with one complete 8-world batch. Continue in 8-world batches only if the measured remaining budget is >= the previous full-batch time plus a fixed 100ms reserve. Never interrupt a native batch. Maximum 32 worlds and a 1,100ms internal deadline; return by the 1,200ms outer decision cap. If the state is outside the supported gate, no complete batch finishes, or no legal play exists, delegate to the frozen champion configuration. No outcome-dependent model fitting or parameter tuning.

The treatment is a separate opt-in class. It does not change SearchAgent or production defaults. The scalar M736 implementation remains available as an exact-value reference, not as the treatment.

## Tier 1 and local Tier 2

Tier 1 requires exact scalar/batch value parity, common-world order, public-inventory conservation, immutable public views, deterministic tie resolution, legal output, safe fallback, and deadline/timeout containment. Tier 2 uses a fresh local NWL23 RandomAgent fixture frame **7370001-7370016**, at most one eligible public root/game, and six complete decisions spanning bag 8-20 and at least two branching ranges. Keep only public positions and feasibility metrics; omit action values/regrets and game outcomes. Each decision must complete a batch, return a legal action within 1,200ms, and preserve tile invariants. 180s/root and 900s aggregate hard limits; one-shot frame, no replacement. Failure retires the frame and bars Macondo target reservation.

## Competitive stages

After local Tier2 passes, freeze implementation/runtime and reserve a **runtime-only Macondo screen** using fresh rung-13 seeds 20296938-20296939 against the pinned NWL23 `macondo-simming` configuration. Use four paired seat-swapped games per seed across treatment/control; 1,200ms per decision, 1,200s combined wall. Persist completion, legality, decision-time, and process-integrity fields only; do not inspect scores or spreads. Any incomplete game, illegal move, >1,200ms decision, helper error, or outer timeout stops the sequence and retires the full screen. If it passes, a separate post-screen preregistration must freeze a new confirmatory cohort, analysis, and fresh implementation hashes before competitive result fields are opened or any new target seed is reserved.

The confirmatory strength hypothesis is falsified for the tested candidate if integrity/resource gates pass and the registered 95% upper endpoint is <=0. A positive result is not sufficient for advancement unless it also clears the unchanged rung-13 bar (mean paired spread >=+8 and 95% lower endpoint >0); intervals crossing zero or means below +8 are inconclusive. The current repository promotion court, EX-182, champion registry and multi-opponent review remain controlling. No seed or score has yet been used.

## Research limitations

The diagnostic value function uses max-score opponent replies and a single counter-response; it is not a game-theoretic oracle. Its fixed-world strength may depend on the modeled reply. Performance screens are not evidence of stronger play. M735 heldout roots, matrices, and outcomes are prohibited from M737 training, tuning, or confirmation.


## Pre-data amendment 01: fixed single-batch decision path

The first one-shot local fixture invocation on seed 7370001 reached an eligible root but exceeded the frozen 1,200ms outer decision cap (1,735.932ms) before any result artifact was written. Retire the entire original frame 7370001-7370016; no root/action values or strength data were persisted. The cause is that multiple consecutive batches allowed observed batch-time variation to exceed the estimate used by the continuation rule. Replace the adaptive continuation rule with **exactly one complete 8-world batch per supported decision** (12 actions, shared worlds), followed immediately by the frozen mean-max selection. Keep the 1,100ms internal and 1,200ms outer caps, candidate support, evaluator, fallback, local six-decision quota, and competitive hypothesis unchanged. Use a new disjoint one-shot local fixture frame **7370101-7370120**. Freeze updated implementation before reserving it; no target Macondo seed is authorized by this amendment. This is a substantive compute-control change, not a result-based parameter tune; it prevents any second batch from overrunning the per-decision budget.


## Pre-data amendment 02: reduced fixed batch after repeated latency falsification

The one-shot v02 frame 7370101-7370120 is retired after seed 7370101 reached an eligible root and the single 12-action x 8-world native batch exceeded the 1,200ms cap (1,637.571ms); no result/action-value artifact or score was persisted. This falsifies the operational feasibility assumption for the 8-world configuration on the observed machine. A synthetic, non-game performance probe on the same runtime measured 12-action x 4-world evaluation at 493.8ms plus candidate preparation at 193.6ms (687.7ms total); this motivates, but does not establish, game-root feasibility. Freeze a new candidate with the unchanged 12-action support and exactly one common-rack 4-world batch per decision. Selection remains the arithmetic mean with earliest-candidate tie break; retain all registered legality, view immutability, fallback, and 1,100ms/1,200ms limits. The local feasibility-only frame is newly disjoint, 7370201-7370220, six roots, one-shot. No Macondo seed is authorized. This reduces Monte Carlo precision; any later strength comparison must test this exact four-world policy, and local feasibility alone is not evidence of competitive value.
