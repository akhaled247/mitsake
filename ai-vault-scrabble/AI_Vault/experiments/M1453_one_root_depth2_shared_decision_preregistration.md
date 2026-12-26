# M1453 preregistration: one-root depth2 response with a single shared-prefix policy call

## Question

On fresh paired games against local Macondo SIMMING, does replacing exactly one champion depth1 6x4 action with a bounded depth2 6x4 action improve terminal match points? M1452 found that two timed, identical D1 calls could disagree before treatment, so this design makes one D1 call on each shared public state and replays the same legal action into both referee states. No M1452 outcome data exist or are used.

## Frozen policy and coupling

Both arms use the same champion depth1 6x4 SearchAgent on ordinary turns. Until treatment, call that policy once on the shared public state and replay the returned action to both cloned games; call pinned Macondo once on each shared opponent turn and replay that move. At the first SearchAgent turn with 7–14 bag tiles, clone the post-prefix SearchAgent state. The control clone chooses depth1; the candidate clone chooses depth2 6x4 with an 1,800 ms rollout cap and 2,000 ms total deadline. Lock both root actions before continuing. Then switch candidate back to depth1 and continue both branches independently, retaining each clone's own RNG state. Shared decisions are charged equally to both logical arms.

Opponent: local pinned Macondo v1.0.8 `BestPlay(SIMMING_BOT)` via the verified repo-level CGP helper; NWL23/WESPA-double rules; one SearchAgent worker. Freeze script, shared-prefix helper, Python/native build, lexicon, Macondo binary/data, helper, seed registry, and relevant environment. Main never overlaps another measured panel.

## Fresh screen and gates

Use 12 fresh game-seed clusters with both search-seat assignments (24 paired games). The eligible root is the first public SearchAgent decision with 7–14 bag tiles; no substitution if missing. Exactly one depth2 intervention per game. Primary endpoint is candidate-minus-control match points, averaged within seed cluster then across 12 clusters, with 20,000-draw cluster bootstrap 95% interval and bootstrap RNG seed 14530123. Supporting: W/D/L, spread, root action changes, per-arm total SearchAgent and Macondo time, decision latency, and completeness.

Advance only with at least 4/24 changed root actions, every search decision within 2,050 ms, candidate root p95 ≤2,000 ms and max ≤2,050 ms, all 24 games terminal and legally replayed, mean paired MP ≥+0.03, and cluster-bootstrap lower 95% bound >0. This screen cannot promote a default; any serious-opponent confirmation needs a separate fresh preregistration and the established adoption gate.

## Smoke, blind audit, and seed lifecycle

One separately reserved smoke cluster stops at the root and verifies common-state parity, root action legality, tile invariants, and the independent branch fixture. No terminal outcome is generated or analyzed. Main writes progress and root action locks only. A separate blind audit must pass exact 24 unique seed/seat rows, root-lock correspondence, legal replay, terminal completion, eligibility, and all clock checks before `analyze` may read scores or match points. If smoke or audit fails, stop and retire invoked seeds; do not retry on the same seed.

Fresh M1453 smoke seed **20303704** and main block **20303705–20303716** are prospectively reserved. No M1452 seed is reused. Main row becomes `INVOKED_RETIRED` before first arm and `CONSUMED` only after both arms, blind audit, and summary succeed. Failed/incomplete arms remain retired.
