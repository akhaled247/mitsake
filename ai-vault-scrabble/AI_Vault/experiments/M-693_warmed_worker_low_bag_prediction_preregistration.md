# M693 preregistration: warmed-worker exact low-bag prediction

**Date:** 2026-11-16  
**Primary family:** Belief state, rack inference, and hidden-information modeling (streak 2 after M692).  
**Secondary family:** Runtime/correctness infrastructure.  
**Status:** Preregistered; implementation, worker-preflight, and freeze pending; no source seeds reserved or used.

## Rationale and hypothesis

M692 Tier 1 passed 15/15 and source/native freeze verification passed. Its one-shot collection produced 37 fresh public roots. The first prediction runner launched a new Python/native/lexicon process per arm and root; all 74 calls timed out at the 2-second outer watchdog before returning any vector. A separate import/load diagnostic measured lexicon loading alone at 1,652.32ms. No posterior update completed and rack labels remain sealed. M692 seed frame 6920201-6920240 is retired and prohibited from reuse.

The M692 post-disposition slate compared (A) dynamic resident predictors, (B) observation-consistent shallow search, and (C) empirical opponent reply calibration. A was selected because the measured failure was process startup contaminating per-update caps; a warm, persistent worker changes lifecycle and measurement boundaries. This is a fresh preregistered attempt on new source seeds, not a continuation of the retired cohort. Belief state is a different family from the prior Compute streak, and the family streak advances to 2.

**Hypothesis:** On fresh local NWL23 RandomAgent low-bag transitions, the corrected exact action-conditioned posterior improves normalized opponent-rack-composition Brier over the frozen 64-particle T6/gamma=1 posterior, under an execution path that loads runtime dependencies once and times only the predictor call. Uniform unseen composition is a secondary comparator. This is a local predictive claim, not Macondo generalization or strength evidence.

## Registered worker and resource contract

- A resident exact worker and a resident particle worker each import code/native dependencies, load the NWL23 lexicon once, then emit a READY handshake before receiving jobs. Initialization has a separate 30-second cap and is logged separately from update latency.
- Parent sends one public transition JSON line at a time. Each worker processes jobs sequentially and emits exactly one JSON response carrying the state ID, normalized prediction, algorithm-reported inference time, and diagnostics. Worker schema forbids hidden rack and bag-order fields; workers must not instantiate/read a `Game`.
- Parent starts the registered 1,200ms exact and 500ms particle operation timers after dispatch. Exact posterior has no interrupt API; a 2,000ms parent watchdog kills a resident worker if no response arrives. If killed, restart that arm only for the next unattempted state; never retry the timed-out state. Record worker restart/startup separately. Calls over registered algorithm limits are failures even if a response arrives before the outer watchdog.
- Worker preflight uses only the isolated deterministic fixture seed `6930001`, excluded from the source frame. It must show READY within 30s, exact/particle output parity against the frozen direct-call interfaces on the same fixture, correct IDs over at least five sequential requests, and rejection of a hidden field. This one fixture run is Tier 2 feasibility only and occurs before source-seed reservation.

## Fresh cohort and label protocol

Use one eligible transition per game from 40 fresh local NWL23 RandomAgent-vs-RandomAgent seeds **6930201-6930240**, ascending; one attempt, no replacement/rerun. One low-bag (1-3), seven-tile observer transition immediately after an opponent play per game. Require at least 20 eligible groups. Freeze source, native binary, NWL23/KLV2, worker protocol, collectors, predictors, scorer, seed list, and validators before reserving this block.

Collector emits only public state and transition records. Predictor reads only public records and writes exact/particle/uniform vectors. Hash and freeze all predictions before labels. A separate deterministic local replayer regenerates each game only after prediction freeze and releases only selected opponent-rack 27-type composition, never rack order. Scorer verifies one-to-one identities and hashes. Any replay, integrity, freeze, or hidden-state failure invalidates the full one-shot cohort. If prediction coverage is below 75% for either model or fewer than 20 complete paired groups remain, classify infeasible and do not release labels. Retire the full source block after collection.

## Metrics and gates

Use M692 amendment 03's Brier scaling: `Brier=(1/27)*sum_(A..Z,blank)(p[t]-actual_count[t]/rack_size)^2`. Primary contrast is paired exact-minus-particle Brier averaged by game; secondary contrast is exact-minus-uniform. Compute a 20,000-resample paired game-cluster percentile interval using fixed seed **69350001**. Advancement requires >=20 complete paired groups, exact-minus-particle mean <=-0.00001 with CI upper <0, and exact-minus-uniform mean <=+0.00010. Evidence against requires CI lower >0; otherwise inconclusive. Also report coverage, exact p95/max update time, particle p95/max sampling time, worker startup/restarts, and integrity. Enforce exact <=1,200ms, particle <=500ms, no exact >2,000ms, and >=75% complete paired coverage.

No threshold changes after the source cohort. No M692 rack labels/seeds, M680/M642/M676 data or heldout outcomes; no Macondo seed reservation, strength panel, production/default/champion/EX-182 change. A positive local Brier result is predictive evidence only and requires separate decision-value and competitive-strength tests before integration.

## Falsification and transfer

The worker mechanism fails if READY/startup exceeds 30s, prediction output differs from direct-call outputs on the fixture, state identity drifts across sequential jobs, hidden-field injection is accepted, or the parent watchdog fails to kill a hung worker. Runtime/data-integrity failure is infeasibility, not predictive evidence. The predictive hypothesis fails if the primary CI lies wholly above zero. RandomAgent self-play has limited external validity; better rack-composition prediction may not improve moves or match results.

Richards & Amir, *Opponent Modeling in Scrabble*, IJCAI 2007, https://ijcai.org/proceedings/2007/239, motivates Bayesian action-conditioned rack inference. M680's corrected complete-old-rack prior and M679 shared-super-rack likelihood remain the frozen algorithmic components. M693 changes process lifecycle to measure their registered inference costs; it does not treat M692's startup timeouts as model results.
