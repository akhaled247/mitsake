# M869 preregistration: QD search over observation-limited source policies

**Registered:** 2026-11-22. **Status:** preregistered; implementation/freeze pending. **Primary family:** Root candidate generation/action support. **Secondary:** data generation/runtime. **Family streak:** substantive Root hypothesis; no infrastructure exemption.

## Hypothesis

A small MAP-Elites search over parameterized policies that act only on `PublicView` can produce an archived policy repertoire with broader held-out coverage of attainable low-bag public root descriptors than a fixed Greedy-vs-Greedy generator, at equal held-out game counts. The causal mechanism is policy search toward reachable public-state niches, not static policy mixing.

This is a source-generation diagnostic. It does not predict move quality, regret reduction, or playing strength.

## Why this is new and what it tests

M865's >=16 descriptor-cell gate was impossible and its coverage inference is withdrawn. M867's distinct >=4 gate was possible; its fixed GG/GH/HG/HH policy population failed. M869 searches a structured policy space and archives policies by the *reachable root descriptors they generate*. It does not reuse M865/M867 rows, states, or seeds. The descriptor removes invariant occupancy and has maximum support nine:

- bag count: 1 or 2;
- hidden-world count: 2-8 or 9-32 (bag-1 can only occupy the first band);
- legal-play branch count: 12-32, 33-64, or 65-120.

No metric or gate will ask for more than nine cells.

## Treatment and control

- **Control:** one Greedy-vs-Greedy game for each registered seed.
- **Treatment discovery:** 16 deterministic linear move-ranking policies, 4 games each, on 64 discovery seeds total. Eight initial policies and eight children produced by frozen single-coordinate mutation/crossover rules. Each policy is the same on both seats and receives only the acting `PublicView`.
- Policy play ranking uses only public-view legal plays and four frozen features: normalized immediate score, tiles placed, leave value, and exposed triple-word premium penalty. No policy reads exact opponent rack, bag order, RNG state, full `Game`, or future draws. Non-play fallback is the existing legal exchange/pass behavior.
- **Archive:** one elite policy per observed eligible descriptor cell. Quality is the count of distinct registered discovery seeds on which that policy reaches the cell; ties use lower policy ID. Retain at most nine cells. A policy with no eligible root cannot enter the archive.
- **Treatment confirmation:** freeze the resulting archive before any held-out execution. Assign its policies round-robin in archive-cell order over the same 32 held-out seeds as control. The assigned policy remains fixed for the full game.

Implementation must encode the policy boundary so the chooser accepts `PublicView` and a policy genome only. The collector may inspect the current public view to count eligible roots but may not use private rack, bag order, or RNG state for eligibility or policy choice.

## Endpoints and gates

Primary endpoint: count of descriptor cells observed in both even- and odd-numbered held-out seed partitions for each arm. Pairing is by identical held-out seed identity and initial tile shuffle.

**Advance gate:** treatment has at least 3 parity-common cells and at least 1 more than control. This is below the proven maximum of 9 and is not borrowed from M865's impossible threshold. If the treatment archive contains fewer than two distinct policies, fail the treatment-feasibility gate and do not collect held-out games.

Secondary descriptive measures: held-out eligible-root rate and descriptor union; policy archive size and per-policy training coverage; game count, wall time, and failures. No significance or strength claim is made from these source-coverage metrics.

Falsification: with intact protocol and a nonempty treatment archive, failure of the frozen primary advance gate rejects this policy-genome/archive/budget combination. It does not reject QD generally or all targeted trajectory search.

## Seed, split, work, and stop policy

- Discovery seeds: `8691001-8691064` (64 games per arm for training comparison; each treatment policy assigned four seeds; control runs once on every seed).
- Held-out seeds: `8691065-8691096` (32 paired games per arm), never inspected during policy selection.
- Local diagnostic only; do not submit NWL23 positions or data to external services. These are not official Macondo seeds. Before execution, re-audit exact-token and interval collisions against `docs/plan/benchmark-seeds.md` and `EXPERIMENT_REGISTRY.md`.
- One-shot total budget: 192 full games, 600 seconds wall cap. No restart, extension, policy retuning, or held-out reuse. Stop on first correctness/information-boundary failure, incomplete source row, hash mismatch, or cap. Retire the complete reserved range on any invoked game.
- Run focused correctness tests only after final source freeze, then the runner once. Preserve raw metadata/results, frozen source hashes, exact command/environment, and SHA-256. Do not persist board/rack/history/action/value data; only seed, arm/policy ID, completion, eligibility, and descriptor counts/union.

## Tiered evaluation

1. **Tier 1:** policy-boundary unit checks, deterministic feature/ranking fixtures, descriptor support bound, move legality, complete game tile invariants, and independent same-seed replay of stored public action logs without exposing hidden tiles to policy code.
2. **Tier 2:** mechanism isolation using discovery games: verify mutation changes behavior, archive is keyed by attainable descriptors, and at least two distinct archived policies are produced. No promotion inference.
3. **Tier 3:** one frozen held-out comparison using the primary gate above.
4. **Tier 4:** not applicable. Any general source-coverage follow-up or strength evaluation requires a new slate/preregistration, fresh seeds, and independent confirmation.

## Integrity and reproduction

The implementation, tests, seed audit, and output schema must be frozen and hashed before any test or game invocation. The run must set `SCRABBLE_ENGINE=python` and `SCRABBLE_NATIVE=0`; interpreter/runtime version and exact test/runner commands go in the source-freeze artifact. Native and production defaults remain untouched. Reproduction uses the exact commands and hashes in the freeze artifact. Champion remains `champion-guarded-legacy-depth1`.

## Known limitations and interpretation

The policy genome is deliberately small; a failure can mean this representation or budget is inadequate. A fixed seed distribution can still favor policies; the paired held-out split limits but does not eliminate that risk. Descriptor breadth is not decision value. The discrete coverage gate has low statistical resolution and is an exploratory advancement rule only. A pass selects a candidate for a new source-quality test with strategically meaningful, independently assessed roots; it does not establish playing strength.

## Amendment 01: frozen genome search and archive semantics (before implementation)

The initial 8 genomes, in `(score, tiles, leave, exposure)` order, are `[(6,0,0,0),(0,6,0,0),(4,3,0,0),(4,0,2,0),(4,0,0,-3),(6,-1,1,-1),(3,2,2,-1),(2,4,1,0)]`. Their play features are `score/100`, `tiles_used/7`, `clamp(leave_value/20,-1,1)`, and `-exposure_penalty/15`. Choose the legal play maximizing the dot product; ties use `tie_key`. If there are no plays, choose the first sorted legal exchange, else pass. Every genome is deterministic and sees only `PublicView`.

Initial policies 0-7 each play self-play on 4 discovery seeds (first 32 labels). Capture the first eligible root per game. For each observed descriptor, archive the genome reaching it on the most distinct assigned seed IDs; ties use lexicographically smallest genome tuple. If the archive is empty, stop before held-out games and record feasibility failure. Generate children 0-7 from archive descriptors in lexicographic order, cycling if fewer than eight archive entries exist. For children 0-3, copy the corresponding parent and mutate coordinate `i mod 4` by +1 for even i or -1 for odd i. For children 4-7, alternate genes from parent i and the next archived parent (cycling), then apply the same coordinate mutation. Clip all genes to [-8,8]. If a child duplicates an earlier genome, retain it as a distinct policy ID; ties in archive quality resolve by genome tuple then policy ID. Children each play four distinct second-half discovery seeds. There is no adaptive seed selection.

The final confirmation archive is sorted by descriptor, and its policy list is assigned round-robin to held-out seed order. The replayer check is a focused deterministic unit test that runs the same complete game twice from the same seed and compares public action digest and first eligible descriptor; no action/history is persisted by the experiment runner. Runner event rows retain only fields listed in the main registration. This amendment does not change seeds, gates, game budget, or the hypothesis.

## Amendment 02: make the policy search phase-conditioned (supersedes Amendment 01 genome details)

A pre-implementation adversarial review found that a single global four-weight ranking would be too close to static policy-mixture/parameter search and would weakly instantiate the selected goal-conditioned mechanism. Replace only the genome/variation details below; preserve the hypothesis, seed allocation, archive objective, held-out comparison, gates, and budgets.

Each policy genome is a 9-integer tuple `(switch_index, early_score, early_tiles, early_leave, early_exposure, late_score, late_tiles, late_leave, late_exposure)`. `switch_index` selects a frozen bag threshold from `(7,14,21,28,35)`. When `view.bag_count` is above that threshold, rank plays with the early weights; otherwise use the late weights. This phase switch uses only public bag count and acting `PublicView`. The eight initial genomes are:

1. `(0,6,0,0,0, 4,0,2,-1)`
2. `(1,4,3,0,0, 4,1,1,-2)`
3. `(2,2,6,0,0, 4,0,2,-3)`
4. `(3,5,4,-1,0, 3,2,1,-3)`
5. `(1,0,6,0,0, 6,-1,2,-1)`
6. `(2,6,2,1,0, 2,0,4,-4)`
7. `(3,4,5,0,-1, 4,1,2,-2)`
8. `(4,3,4,2,-1, 5,0,1,-4)`

Each four-weight phase block scores the same normalized public features already frozen in Amendment 01. For initial children 0-3, copy parent `i mod n` and mutate flattened genome coordinate `i` by +1 for even i / -1 for odd i. For children 4-7, alternate flattened genes from parent `i mod n` and the next archived parent (cycling), then mutate coordinate `(i*7) mod 9` by +1 for even i / -1 for odd i. Clamp switch index to 0..4 by modulo 5; clamp all other genes to [-8,8]. Duplicate genotypes remain distinct policy IDs. Parent selection, archive ordering, quality, seed assignment, and tie breaks remain as in Amendment 01.

This is a structural policy change: the action-ranking objective changes at a public, bag-count threshold, permitting a tile-throughput phase followed by a board/leave phase. The direct falsifier remains the registered held-out coverage gate. No result has been observed; this amendment precedes implementation and all registered execution.

## Amendment 03: event semantics and action fallback (before source freeze)

Only the first eligible public observation per full game contributes a descriptor, matching M865's first-root capture semantics without reusing its rows. When no play exists, the policy chooses the first lexicographically sorted legal exchange; if none exists, it passes. This is the preregistered legal fallback (it does not call a private-state helper). The control and treatment receive the same initial shuffle seed, but later bag draws can diverge because actions/exchanges alter the bag; describe this as paired initial-deal blocking, not common-random-number coupling. Event rows are flushed after each completed/partial game and contain only seed, stage/arm policy ID, completion, eligibility, and descriptor. Any incomplete row stops the run; no result is written and all invoked labels are retired. The 600-second cap includes lexicon load and all games; its per-turn check may overshoot by the time needed to finish the in-progress action and invariant check.

## Amendment 04: preserve game-level evidence on early stops (before source freeze)

A review found that buffering a treatment row until its paired control completed could lose a completed treatment game's journal row on timeout. The runner now flushes each arm row immediately after its game. On a time-cap/incomplete game, it stops before invoking the paired continuation, writes a compact result with status `INCOMPLETE_STOP`, the completed/incomplete row counts and event digest, and does not calculate the held-out gate. If the initial QD archive is empty, it writes `INITIAL_ARCHIVE_EMPTY` after the initial 32 treatment/control seed pairs and does not invoke child/held-out labels. If the final discovery archive has fewer than two distinct programs, it writes `ARCHIVE_DIVERSITY_FAILED` after all 64 discovery pairs and does not invoke held-out labels. These are preregistered feasibility outcomes, not protocol exceptions. Unexpected exceptions still stop and retain the flushed event journal; no resume/replay. This changes durable stop reporting only, not assigned games, scoring, or advancement gate. This amendment supersedes Amendment 03's prior statement that controlled incomplete runs write no result.

## Amendment 05: persist the QD candidate archive (before source freeze)

The final result artifact will include each retained archive entry's descriptor, 9-gene program, distinct discovery-seed hit count, and source policy IDs (`p00`-`p07`, `c00`-`c07`). This is algorithm metadata, not game state; it enables reproduction, lineage analysis, and later recombination. Event rows remain limited to the frozen schema and continue to exclude boards, racks, histories, actions, values, and full trajectories. No scoring, gates, labels, or compute budgets change.
