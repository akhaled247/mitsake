# M1098 corrected phase-aware SIMMING feasibility pair

Status: prospective, before reservation of seed 20301826. One fresh seed, two seat-swapped games; feasibility only and no strength inference.

## Why this is a new seed

M1097 seed 20301825 is permanently `INVOKED_RETIRED`. Its frozen runner wrapped Macondo in `_EndToEndDecisionWallAgent` but tested only the outer agent for Macondo internals. The phase-aware clock branch therefore did not activate; both games hit the historical 2.5-second exact/preendgame no-proof forfeits. The run is retained as `INTEGRITY_STOP_NO_INFERENCE`; no outcome analysis is authorized. M1098 fixes wrapper unwrapping and adds a deterministic synthetic check proving exact cap selection and static fallback activation through that wrapper. It uses a new seed and freezes the corrected code before invocation.

## Policies and clock

Compare current Mitsake champion against pinned Macondo v0.13.9 `SIMMING_BOT` under equal 60,000ms cumulative clocks per actor. Charge full choose wall, including helper startup and any fallback. Macondo uses one simulation thread; Mitsake uses one configured search worker.

For ordinary Macondo turns, cap `min(2.5s, remaining actor clock - 0.5s)`. Accept deadline output only with positive completed iterations, one metric, legal emitted rank-1 move. For exact endgame turns (the pinned adapter's `bag + opponent rack size <= 7` classification), cap `min(20s, remaining actor clock - 15s)`. Accept the exact action only if uncancelled telemetry confirms completion and independent replay proves legality. If the exact cap is unavailable or helper reports context cancellation, discard its action and invoke `SIMMING_BOT_NO_EG` with a separately bounded 2.5s cap, provided clock remains. Pinned Macondo source defines this as a static legal best move when the endgame solver is disabled; mark it as fallback, never search completion or proof. Any fallback failure or cumulative clock exhaustion is a forfeit. No pass substitution.

## Durability and decision

Fsync each turn trace and completed game before proceeding. Persist actor-only search decision-start views, phase and cap, exact telemetry, fallback provenance, emitted action, and charged wall. Recreate each game from its seed only in the local audit process and replay every applied action using the reconstructed actor rack; validate board, score, bag, turn continuity and public-view privacy without writing hidden rack or bag contents. Reconcile both cumulative clocks from event charges. Require exactly two seat-swapped games, both terminal or clock-adjudicated, complete legal replay, and successful summary before `CONSUMED`; any integrity failure leaves the invoked seed retired and makes no competitive inference. M1079 and failed M1097 history stay intact. M1038 remains held.

## Readiness gate

Before reservation require the M1097 seedless ordinary completed-work probe, difficult 14-tile exact proof within 20s, legal static fallback probes, pinned assets, corrected wrapper synthetic check, no output collision, and fresh seed scan. No champion default change or strength claim follows this feasibility pair.
