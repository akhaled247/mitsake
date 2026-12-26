# M1376 preregistration — last complete depth-2 round checkpoint

## Question

At a hard decision cap, can the native depth-2 uniform-union and capfill selectors retain only full-depth evidence from the last all-root completed round, instead of discarding completed ranking evidence or mixing depth-1 fallback values into a depth-2 mean?

## Frozen mechanism

Add opt-in suffix variants `equity_score_union_checkpoint` and `equity_score_union_capfill_checkpoint`; normalize to the existing pool mechanics and enable checkpoint behavior only for those variants. Existing options must remain byte/behavior equivalent. At the start of each round, snapshot selection accumulators/counts. Commit implicitly when every root contributes a full depth-2 value. On interruption or any depth-1/error fallback, restore the preceding snapshot, preserving consumed RNG and all actual-work telemetry. Preserve support, score guard, tie order, clocks, and independent streams. With no completed round, keep the current legal static fallback. Do not add extra sampling or alter the deadline.

Selection state comprises totals, squared totals, per-root empirical depth-2 values, equity totals, and candidate visit counts. Actual `trials_full`, fallback calls, elapsed work, and RNG state remain telemetry/state of work and are never rolled back. A fallback may not enter depth-2 sums, mean denominators, confidence values or empirical depth-2 lists. No staged partial root subset may commit.

## Correctness gates

Before position diagnostics:

1. Deterministic helper tests interrupt before root 0, midway through each root order, on the final root after a depth-1 fallback, and after an earlier complete round. Confirm only complete all-root rounds affect committed counts/values; failed staging cannot mutate earlier committed state; zero-complete-round behavior is fallback.
2. Verify capfill fallback values are absent from committed depth-2 statistics, while actual-work counters still report them.
3. For no-interruption schedules, option-on and option-off must produce exact actions, stats, and RNG traces.
4. Run affected Rust unit tests and focused native bridge tests. Any baseline behavior drift stops the route.

## Outcome-blind diagnostic

Use 12–20 distinct public root positions with the frozen existing capped-search settings and fixed per-decision cap. Select roots only by preregistered cap-hit/partial-round telemetry, without reading game results, hidden racks, or future moves. Compare old behavior with opt-in checkpointed union and capfill separately. Record candidate support, full rounds, partial rounds, actual full/fallback calls, retained counts, selected action, wall time and clock overrun. Require at least six positions with one completed round followed by an interrupted round and at least two checkpoint-vs-control action differences to establish activation. This diagnostic is not a strength claim.

If activation is demonstrated and correctness gates pass, a separately frozen fresh-world terminal screen may compare changed fixed root actions under identical legal continuation policy and independent worlds. No external opponent or champion promotion from M1376. If activation is absent, or committed values fail exact accounting/parity, stop and close without terminal outcomes.

## Integrity

The route is local and outcome blind through the diagnostic. Do not inspect embargoed M1350 outcomes. No official benchmark seed use or external contact. Keep M1350 conclusions fixed. Fresh development positions/worlds only. No post-result criterion changes. A result supports only this opt-in mechanism; default adoption requires separate strength gates.

## Frozen diagnostic run

Use development game seeds 137610000–137610015 and a fixed 1,200 ms depth-2 cap, 12 root candidates, eight trials, 4 arms per root (union control/checkpoint and capfill control/checkpoint). Construct one public position at ply 12 by advancing a fresh game with the unchanged static equity-first policy. All four arms receive the identical public root view and deterministic search RNG seed. Report only decision/action IDs, aggregate work and latency; do not read or serialize hidden racks, future tiles, game winners, or final spreads. The smoke seed is 137619998.

Activation threshold is the outcome-blind diagnostic rule above: at least 6 roots per family with >=1 complete full-depth round followed by discarded partial work, and >=2 root-action differences between control and checkpoint across activated roots. Any clock overrun is reported, not excluded. This establishes only activation under the fixed budget. No terminal outcomes are opened in M1376; a later separately registered fresh-world test is required for decision value.


Implementation preflight note: an initial launcher smoke failed at Python import before loading a game (scrabble_engine was not on the script path); no seed state or outcome was accessed. The smoke seed was advanced to 137619998 and the script now adds the repository Mitsake package path explicitly. Diagnostic gates are unchanged.

