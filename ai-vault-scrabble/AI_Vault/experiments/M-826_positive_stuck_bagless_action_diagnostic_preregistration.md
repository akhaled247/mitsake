# M826 preregistration: positive-stuck bagless action diagnostic

**Status:** preregistered before M826 state capture/evaluation. This is a mechanism-targeted local diagnostic; no competitive strength or promotion claim.

## Question and hypothesis

M822's ordinary fresh cohort matched conservation-on/off at 6/8, but every root opponent rack had zero stuck face score. M825 then passed exact same-depth/runtime gates for a cross-set fast scan with shared board masks (0.8585 CPU ratio), again on ordinary greedy-depletion states whose roots had zero stuck score. The conservation mechanism has therefore not been evaluated in its target state stratum.

Hypothesis: among reachable bagless 7-10 total-rack-tile states where exhaustive legal-placement analysis finds positive opponent stuck face score at the root, the pinned Macondo/MAGPIE conservation mechanism—now using M825's verified fast scan/shared-mask path—will improve agreement with local pinned Macondo v0.13.9 SIMMING actions by at least one of eight positions versus width24 conservation-off, without reducing median completed depth or increasing fallbacks. This is a selected-stratum policy-alignment diagnostic, not a general strength result.

## Frozen state selection

- Search local seeds `8260101-8260200` in order; capture at most eight positions and stop after reaching eight. A candidate must be a reachable, legal, bag-empty state with 7-10 combined rack tiles and root opponent stuck face score >0, where stuck score is computed by exhaustive legal placements with the full known opponent rack.
- For each seed, use the existing Greedy depletion policy: during bag sizes 2-20, force the highest-scoring legal single-tile move if available, otherwise use GreedyAgent; use GreedyAgent after the bag empties. Inspect every state in the target rack band through game end, so a zero-stuck first state does not discard later eligible states.
- Record every seed attempt, eligible-state count, root stuck numerator/denominator, state descriptor, and capture turn. Capture cap 300 seconds, no range expansion or replacements. M822/M823/M824/M825/M816/M819/M821 and retired M820 states are excluded.
- Selection uses the pre-treatment mechanism variable only. Do not select based on Mitsake or Macondo choices.

## Arms, reference, and gates

- Control: width24, one worker, conservation off. Treatment: width24, one worker, conservation on with the M825 fast cross-set/shared-mask path. Both use exact threshold6, depth2, `equity_score_union`, 6,000ms cap, and identical per-pair SearchAgent seeds; alternate arm order.
- Obtain one local pinned Macondo v0.13.9 `SIMMING_BOT` action per captured state (15s decision, 20s outer timeout). It is a policy reference, not an exact oracle or compute-matched strength opponent.
- Require exactly eight complete positive-stuck legal states and complete legal results in all arms/reference. Directional gate: treatment gains >=1 reference agreement, median completed depth is no lower, and fallbacks are no higher. Record action, stuck ratio, wall/CPU, depth, nodes, fallback, and Macondo wall regardless of outcome. No p-value or strength inference.
- Release build, focused Rust/Python tests, M826 preflight, legal/invariant checks, fresh source freeze, and non-overwrite artifact checks are mandatory before/through collection. Any integrity failure retires the entire seed block; no retries or outcome tuning.

## Boundaries and resources

Local Windows only; at most 100 seed simulations/300 seconds, 16 Mitsake decisions x 6s, eight Macondo calls x 20s, 600 seconds total. No official seed, cloud, full-game match, champion/default change, or promotion. M796 full-panel host stop and M815 cloud/NWL23 rights boundary remain.

Source references: pinned Macondo [`heuristics.go`](https://github.com/domino14/macondo/blob/8a2a24b89445e52162b37ff850e2c1f944fca797/endgame/negamax/heuristics.go) and M825 independent cross-set/shared-mask implementation. Macondo/MAGPIE GPL-3.0 source is reference only; do not copy code.

Reproduce from `mitsake/`: `scripts/m826_positive_stuck_bagless_diagnostic.py --preflight`, then execute once. Refuse overwrite; preserve captures, progress, source freeze, outcome, and manifest under `AI_Vault/external_runs/M826/`.
