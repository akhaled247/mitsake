# M1398 preregistration — cheap vs serious continuation calibration

## Question

On fresh public decision states where Mitsake and static score-rank one choose different legal actions, does a cheap static max-score suffix preserve the paired action-value ordering from the same world under the serious Macondo-facing continuation used in M1328? This is a reference-specific calibration screen, not a strength comparison.

## Cohort and actions

- Collect 12 fresh public roots from deterministic max-score self-play, seeds `13980101`–`13980112`, using the first player-0 state with bag count 20–45 and at least 10 board tiles.
- Freeze current champion SearchAgent 6×4 depth-one action and full-list legal static max-score rank one at each root. Include all 12 roots in prevalence-weighted reporting. If fewer than 4 roots disagree, stop before world sampling.
- No outcome fields are read during root eligibility or action selection. Do not retain hidden rack, future bag, or word-bearing traces.

## Paired suffixes

For each changed root, draw two distinct hidden-rack/bag assignments from its public unseen multiset using SHA-256 domain `M1398:<root-seed>:<world-index>`. For each world and each frozen root action, run two continuations:

1. **Cheap:** after the forced root action, both players use native static max-score rank one through terminal.
2. **Serious:** after the forced root action, Mitsake uses the frozen 6×4 depth-one policy and Macondo v1.0.8 Zig `go auto movetime 2000` uses the same public information interface as M1328.

The same public root and physical assignment are used for both root actions and both suffix policies. Reinitialize actor and Macondo RNG from a deterministic world-derived seed. Replays must pass legal transition, score, tile-conservation and terminal checks before outcome analysis. The maximum planned work is 12 roots × 2 worlds × 2 actions × 2 suffixes = 96 terminal continuations, including unchanged roots as exact zero.

## Measures and fixed decision rule

For each changed root, average across its two worlds the cheap and serious action-value deltas (current action match points minus static action match points). Primary calibration statistic: sign agreement across roots where both mean deltas have magnitude at least 0.25 MP. Also report all-root correlation, spread deltas, informative-root count, transitions, and runtime. Use a 20,000-resample root-cluster bootstrap with seed `13980123`; preserve zero-change roots as zero in all-root summaries.

Advance to an independent larger calibration cohort only if at least 6 changed roots are informative, root-level sign agreement is >=0.70, and its cluster-bootstrap 95% lower bound exceeds 0.50. If fewer than 6 informative roots, report the activation limitation without estimating the sign gate. Otherwise close with no reliable cheap proxy. No post-result threshold changes.

## Integrity, scope, and limits

Pin Macondo v1.0.8 Zig, local NWL23/data/model, one worker for Mitsake and four fixed Macondo threads; use a 2,000 ms decision cap for both serious actors. Record actual elapsed terminal time. Persist aggregate results only, no hidden worlds/traces. No official match seeds, strength or ladder inference, or champion/default change. M1328’s completed cohort is reference evidence only and is not reused. Evidence that would disprove the cheap proxy is weak or negative serious/cheap ordering agreement on the fresh roots.
