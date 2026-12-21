# M1124 direct native depth-one common-rack evaluation

Registered 2026-12-19, before the M1115 cohort is sampled. Seedless replay diagnostic only: no new game seeds, official panel, cloud transfer, or champion-default change.

## Hypothesis

The M1123 paired-world prototype changed 4/8 actions at equal work, but routed depth one through the general depth-two native runner and failed its frozen cost gate (search-wall geometric mean ratio 1.3134, max 3.3574). The distinct M1124 mechanism reuses the lightweight native `search_choose` loop and samples one opponent rack per trial, then evaluates every root on that same rack. This is a direct implementation of common random numbers with no depth-two state or draw-order setup. It is disproved if selected actions do not improve independent full-game W/D outcomes, if the speed gate fails, or if paired-root evaluation has incomplete work or legality faults.

## Frozen route

Use eight M1115 formal champion public views, one per independent cluster, from seed clusters 20301847–20301854. In each cluster, select the earliest chronological champion `search` decision at `turn_index <= 3`. Freeze the serialized public view and exact six native equity-ranked root actions before running either method. Do not inspect hidden opponent racks or future game state. The cohort is distinct from M1123's M1099 views and from all other M1115 clusters.

Control uses the current native depth-one search with independent opponent racks. Treatment uses the same `search_choose` native loop with paired common racks. Each uses six identical legal roots, four trials/root, 1,200 ms end-to-end deadline, same reply generator, utility, lexicon, source rules and one worker. Treatment samples exactly four opponent racks; each rack is applied to all six root evaluations. No depth-two code path, additional trial, or other feature is permitted.

Derive deterministic action-selection RNG seeds as `11240001 + cluster ordinal`. Freeze both selected actions and their source hashes before constructing holdout worlds. Then generate 64 independent hidden rack/bag assignments per view from a distinct seed schedule; pair each world across the two frozen root actions, and finish both games with the identical unmodified current champion continuation policy and matching deterministic continuation seed. Keep raw world assignments and legal public action traces out of result summaries; store a durable digest per trace. Persist progress and exit status after every paired world.

## Integrity, performance and decision bars

All roots must be identical between arms, exactly 24 candidate evaluations must complete per arm, and every selected action and holdout game must be legal and terminal. A timeout, fallback or incomplete game invalidates that cluster; no replacement view or world. Report action-change count, per-root means/variance, complete search wall, charged game-total thinking time, W-D-L, match-point rate and spread.

Advance only if all integrity gates pass, treatment/control search-wall geometric mean ratio is at most 1.05, paired 64-world mean match-point delta is at least +0.025 with the 20,000-replicate seed-cluster bootstrap 95% lower bound above zero, and mean spread delta is nonnegative. These are development-screen bars only. A pass authorizes a separately preregistered fresh external panel, not champion adoption. On failure, retain no default change and do not retune using these eight clusters.

## Implementation boundary

Add a backward-compatible optional `pair_trial_samples` argument to the existing PyO3 depth-one search API. When false, preserve the current sampling and evaluation order exactly. When true, pre-sample the four opponent-rack count arrays once, then reuse array values across every root and trial; do not construct full draw orders. Route only the existing explicit `pair_trial_samples=True` opt-in through this path. Add focused tests for native activation, exact 24 evaluations, common-rack reuse, baseline parity when disabled, and legal action output. Preserve all unrelated dirty source hunks. If correctness or ABI checks fail, revert only owned source/test hunks and close M1124.
