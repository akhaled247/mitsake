# M1246 — spend unused decision time on more root trials

Status: preregistered before implementation and before the new match block is invoked. This is an opt-in strength comparison; it cannot change champion defaults.

## Question and hypothesis

Does increasing the champion SearchAgent's base trials from 4 to 24 improve match points against Macondo Zig v1.0.8 `go auto` when both policies have the same strict 1,000 ms actor-wall deadline, one worker, rules, lexicon, and opponent? The candidate is intended to use idle decision budget for more root evidence. The rival explanation is that extra trials do not change useful choices, or that cooperative deadline cutoffs remove the gain.

The choice is based on timing-only instrumentation from the invalid M1245 baseline: champion SearchAgent median decision wall was 54.338 ms, p95 175.180 ms, and 2,407/2,460 decisions finished within 250 ms under a 1,000 ms deadline. M1245 strength data are excluded. Its audit found that Macondo can exceed its SIU movetime, so M1246 adds an external SIU `stop` at the shared actor deadline. Macondo SIU documentation specifies that a search may continue past movetime under stop grace; `Search` uses SIU stop handling: [Macondo SIU engine API](https://pkg.go.dev/github.com/domino14/macondo/siuengine), [v1.0.7 source](https://github.com/domino14/macondo/blob/v1.0.7/siuengine/engine.go).

## Frozen matchup

- Control: champion policy, Rust backend, 6 candidates × 4 trials, rollout depth 1, `legacy` utility, `max_score` reply evaluation.
- Candidate: identical policy and search settings except 24 base trials.
- Opponent: Macondo Zig v1.0.8, SIU `go auto`, one worker, NWL23. Keep the exact binary/data/lexicon pins from M1245; do not load the optional value net.
- Both arms: 1,000 ms total actor-wall deadline for SearchAgent and Macondo, with a hard SIU `stop` scheduled against the actor deadline after reserving 20 ms for move parsing/return. `go auto movetime 1000` remains the engine request; external stop enforces the wall deadline. A stopped search must return a legal best move. Any decision over 1,100 ms invalidates the panel.
- CPU only, same Ryzen 7 PRO 8840HS host, one worker each. Record actual per-decision and whole-game wall time.
- 100 seed clusters / 200 seat-swapped games per arm (400 games total). Both arms use the same fresh seed block `20302311–20302410`, preserve each engine's initial rack and bag order across seat swaps, and run serially. This block must be `RESERVED_NOT_INVOKED` before either arm, then `INVOKED_RETIRED` before the first arm. Consume only after both arms and both independent audits succeed.
- Confirm local lexicon, Macondo binary, KWG, source freeze and clean output paths before invocation. Each panel writes fsynced progress/turn logs. If either arm errors or is interrupted, retain all artifacts, retire the block, and make no strength inference; never resume or replace games.

## Outcomes and gates

Primary outcome: paired candidate-minus-control match points against Macondo (win 1, draw 0.5, loss 0), averaged within the 100 common seed clusters. Report a two-sided 95% percentile bootstrap interval over clusters with 20,000 resamples and analysis seed `124603001`. Diagnostic advancement requires mean delta ≥ +0.025 and a 95% interval lower bound > 0. Also report each arm's absolute match-point rate and cluster interval; a claim that the candidate beats Macondo requires its absolute lower bound > 0.5.

Supporting outcomes: spread and paired interval, game-total wall-time distributions and ratio, per-turn deadline misses, completed search work, and Macondo stop requests/responses. No speed or spread substitution for match points. No champion promotion.

Integrity requires all 400 games complete with legal actions, correct seed/seat mapping, stable rack/bag fingerprints, matching rules/lexicon/policy and worker pins, nonmissing clocks, every decision ≤ 1,100 ms, and clock arrays reconciling within the preregistered 0.5 ms instrumentation tolerance. This tolerance accommodates the measured nested timer-boundary difference (maximum 0.3315 ms in M1245); it is not a budget allowance. The independent M1246 audit must emit `integrity_pass_strength_summary_complete`; otherwise no strength summary is used.

## Analysis discipline and provenance

M1245 remains closed as an integrity failure. Its W/D/L and spread are excluded. During a status command, raw M1245 panel JSON was inadvertently printed before its audit; this protocol deviation is retained in M1245's closeout and is not used to tune this hypothesis. M1246 uses fresh match seeds. Freeze all source, command, binary, lexicon, data, test and hardware hashes before the seed block is invoked. No criterion changes after either M1246 arm starts.
