# M1292: phase-specific Macondo policy substitution

**Status:** preregistered development strength screen. **Date:** 2026-12-21.

## Question and intervention

Does replacing Mitsake's decisions during a fixed public midgame phase with pinned Macondo `go auto` recover terminal match points against the same fixed opponent? The control uses the current SearchAgent 6-candidate x 4-trial depth-1 policy for every challenger turn. The hybrid uses pinned Macondo Zig v1.0.8 `go auto` for challenger turns with 14 through 35 tiles in the bag, inclusive, and SearchAgent elsewhere. The fixed opponent is the same pinned Macondo Zig v1.0.8 `go auto` policy for every game in both arms.

Both challenger policies receive a 2,000 ms per-decision wall limit. Macondo SIU uses `go auto movetime 2000`, a hard deadline stop at 1,980 ms, and 50 ms grace; any timeout, protocol error, illegal action, or decision over 2,050 ms fails integrity. SearchAgent uses the registered cooperative 2,000 ms deadline with a 20 ms reserve. Both engines use four workers and the local `macondo-tf` model with one ONNX thread. Macondo and Mitsake use the same local NWL23 rules and WESPA double score settlement. Macondo receives a CGP built from the current game with the opponent rack hidden. Only public board, acting rack, score, bag/zero count, and lexicon can affect teacher decisions.

## Sample and seed lifecycle

Use 8 fresh seed clusters, 20302907-20302914, with two seat-swapped games per cluster in each arm (16 games per arm). The same initial deals and seat order are used across arms. The seed block is reserved before invocation; mark it `INVOKED_RETIRED` immediately before the first official game and consume it only after both arms, independent integrity audit, and summary succeed. Any incomplete official run retires the block permanently. No interim outcome inspection or retries.

Before invocation, run one seedless matched control/hybrid two-game activation smoke, independently replay legal actions, confirm that the hybrid activates only within the registered bag band, report complete charged game-total times, and verify both fixed Macondo configurations and the exact worker/clock setup. Freeze source, binaries, lexicon, and dependencies before changing the seed row to invoked. Any preflight failure blocks official invocation.

## Outcomes and decision rule

Primary screen metric: paired terminal match-point delta (hybrid minus control), averaged first within each seat-swapped seed cluster. Supporting metrics: W-D-L, cluster mean spread delta, game-total challenger/opponent decision time, teacher activation count by game, helper context/timeout errors, and action legality. Report a 95% paired-cluster bootstrap interval with 20,000 resamples and fixed seed `12920101`.

This small screen advances to an independent larger confirmation only if (a) all 16 games in both arms complete and pass integrity, (b) the hybrid completes at least 3 teacher calls in at least 12 of 16 games, (c) there are no teacher clock/context errors, (d) mean paired match-point delta is at least +0.10, and (e) at least 5 of 8 cluster deltas are positive. Failure closes this phase intervention on the tested setup. Passing is exploratory and is not a champion-adoption result or a stand-alone Mitsake strength claim.

## Analysis safeguards

No game state is selected based on outcomes. Phase eligibility uses only the current public bag count. Analyze only after both arms and independent action/clock audits pass. Retain all teacher activations, their public inputs, returned moves, and charged times. Because trajectories diverge after action changes, pairing is by initial deal and seat-swapped cluster, not by later tile draws. Do not treat activation counts or spread as replacements for the primary match-point result. Do not tune the bag band, teacher, clock, opponent, gate, or analysis after results.

## Provenance and limitations

This direct intervention differs from M1106 fixed-action continuation rollouts and M1286 proxy-root regret: it replaces one public decision phase in complete games and measures terminal outcomes. M1284's Macondo v1.0.8 local setup supplies the pinned executable, data, model, and protocol infrastructure; its outcomes are not used to select this cohort or tune the intervention. The screen has only eight seed clusters, so its interval may be wide. Teacher and fixed opponent use the same Macondo configuration and clock. Results cannot establish that the hybrid is stronger than the stand-alone Mitsake engine.
