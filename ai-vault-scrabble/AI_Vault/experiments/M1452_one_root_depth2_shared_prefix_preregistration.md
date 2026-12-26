# M1452 preregistration: one-root depth2 response under shared-prefix pairing

## Question

On a fresh paired development screen against Macondo SIMMING, does replacing exactly one current-champion depth1 choice with the bounded depth2 6x4 choice change terminal match points in Mitsake's favor? Common Macondo decisions before the intervention are invoked once and charged equally to both logical arms. The intervention is outcome-blind and occurs at the first SearchAgent turn with 7–14 tiles in the bag.

## Intervention and coupling

- Control and candidate use current champion depth1, 6 candidates × 4 trials, on every ordinary Mitsake turn.
- At the selected public root only, control takes its depth1 action and candidate takes depth2, 6×4, with an 1,800 ms inner cap and a 2,000 ms total decision deadline. Both root outputs are locked before either game continuation is observed. Each arm then resumes depth1 for the rest of the game.
- Both games begin from the same seeded physical deal. Until complete referee state first differs, use independently instantiated Mitsake agents and call Macondo once per shared Macondo turn, replaying the same legal move into both games. Charge the measured shared Macondo decision time to each arm's logical game total. After the root actions differ, continue each branch independently against the same pinned opponent configuration.
- Search sees only its own rack and public state. The referee retains full state. Record complete legal replay and tile conservation. No outcomes from earlier M1446 confirmation data are used.

## Fresh development screen

Use 12 fresh game-seed clusters, each with both search-seat assignments (24 paired seat games). Select seeds only from a new row in `docs/plan/benchmark-seeds.md`, after the currently active M1451 panel has finished. Do not invoke any M1452 game until the exact seed row is reserved and the separate smoke passes. No M1451 seed is reused.

The eligible root is the first SearchAgent decision with 7–14 tiles in the bag. This public rule is fixed before outcomes. If a seed has no eligible root, retain it as an incomplete cluster; do not substitute. At most one candidate root replacement occurs per game. Identical D1/D2 actions count as no intervention.

Opponent: local pinned Macondo v1.0.8 `BestPlay(SIMMING_BOT)` through the already validated CGP helper; ordinary NWL23/WESPA-double rules. Use one Mitsake search worker in both arms. Freeze the runner, M1444 shared-prefix implementation, Python/native build, lexicon, Macondo binary/data, helper, and relevant environment before smoke. Main runs must not overlap M1451 or another measured benchmark.

## Smoke and integrity

Use one separately reserved fresh smoke cluster. Replay the common prefix to the eligible root. Apply both policy outputs to cloned identical states and check legal application, exact state divergence (when actions differ), public-view parity before branching, and tile-inventory invariants. Include a forced alternate legal action if the policies agree so the independent-branch path is exercised. Smoke does not produce or analyze a terminal game outcome. Stop before main if source/configuration/clock/parity/replay checks fail.

Main writes progress and action locks only. A separate `audit` invocation must first verify the exact 24 unique seed/seat rows, exact action-lock correspondence, completed legal replay, terminal completion, eligibility, and every recorded search decision within 2,050 ms. The auditor reads only structural, legality, and clock fields and must finish before `analyze` reads terminal scores or match points. A failed or incomplete audit closes the route without outcome analysis.

## Endpoints and screen rule

Primary: candidate-minus-control match points, averaged first over the two seat assignments within each game-seed cluster, then across 12 clusters. Report a 20,000-draw paired cluster bootstrap 95% interval with seed 14520123. Supporting: W/D/L, spread, distinct root actions, shared-prefix plies/calls, independent continuation calls, per-arm total SearchAgent and Macondo decision time, root decision latency, and incomplete clusters.

Advance only if at least 4/24 root decisions change action, every candidate root call is ≤2,050 ms with p95 ≤2,000 ms, all scheduled games are complete and pass the legal/clock audit, and mean paired MP is at least +0.03 with cluster-bootstrap lower 95% bound above zero. Otherwise close without strength inference. This small screen cannot promote a default; a pass requires a separate fresh-seed serious-opponent confirmation under the existing adoption gate.

## Seed and result handling

The M1451 main process exited successfully and its main seed row is consumed; its outcomes were not read for this route. M1452 smoke seed **20303690** exceeded the registered 2,050 ms root ceiling, so the smoke gate failed. The unused main block **20303691–20303702** is retired and cannot run. Protocol amendment 01 allocates **20303703** solely to identify the over-budget arm; it cannot reinstate M1452 main. All invoked seeds remain retired and are never reused. Preserve partial outputs; never analyze outcomes before a full registered screen and blind integrity audit complete. Runner stages for any eligible future formal run remain `run`, `audit`, then `analyze`; no stage may be combined or skipped.
