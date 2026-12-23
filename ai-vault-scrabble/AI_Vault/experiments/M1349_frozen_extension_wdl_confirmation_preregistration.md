# M1349 preregistration — independent W/D/L confirmation of completed incumbents

## Question and hypothesis

Does threshold-8 exact search with completed-root-action preservation recover terminal match points over the current threshold-6 champion on a new, outcome-blind cohort of bag-empty public positions? M1340 used the same policy contrast and proof semantics and observed one strictly positive transition, no negative transitions, and a conservative interval whose lower bound was zero. M1349 is an independent development confirmation on new self-play seeds; it will not inspect or pool M1337 values.

## Cohort

Generate deterministic native max-score self-play using local NWL23 and seeds 13490001–13490128. For each seed, select its first player-0 public position with bag count zero and 7–8 combined rack tiles. Analyze the first 24 eligible roots in ascending seed order, requiring at least 20. Root inclusion depends only on public eligibility. These seeds are disjoint from M1332, M1336, M1337, M1340 and the integrity-incomplete M1348 cohort; no M1349 seed has been used. No outcomes or proof status are used in selection.

## Policies and clock

- Control: Rust SearchAgent, six candidates × four trials, depth one, exact threshold six, current score guard.
- Candidate: identical settings, exact threshold eight, with `exact_endgame_keep_completed_action=True`.

Both receive the same root stream and a 2,000 ms decision ceiling with 20 ms reserve and cooperative move-generation deadline. Record full decision wall, exact completion/fallback and node/time counters. No default changes.

## Fixed-action W/D/L reference

For each changed root, apply each selected action independently to the reconstructed public bag-empty state. Directly settle immediate terminals. Otherwise use the existing native `prove_endgame_outcome_bounded` at threshold eight with a 10,000 ms cap per distinct action. Identical actions have exact paired delta zero. A completed proof maps to MP [1,1], [0.5,0.5], or [0,0]. Every incomplete proof remains [0,1]. For candidate minus control use [candidate.lower − control.upper, candidate.upper − control.lower]. Retain every root, including unchanged and unresolved roots, in the denominator. Persist only hashed action identifiers and numeric evidence; never persist board, rack, word, or move identities.

Bootstrap independent seed clusters 20,000 times with PRNG seed 13490101. Resample the per-root lower and upper paired-delta endpoints separately; report the 2.5th percentile of lower means and the 97.5th percentile of upper means.

## Fixed advancement rule

Advance to a newly registered fair-clock Macondo strength comparison only if at least 20 roots are analyzed, at least four actions change, at least one changed action is a strictly proven positive transition, and the conservative 95% cluster interval lower endpoint is strictly above zero. Any strictly proven harmful transition and every timeout are reported. If the interval lower endpoint is not above zero, close with no strength inference and do not expand the proof cap or reuse this cohort. No external match seeds are reserved or invoked by this development study.

## Integrity

Freeze the runner, preregistration, relevant source, release extension and lexicon before execution. Keep M1337 values embargoed. Store raw numeric records under the M1349 artifact, do not change registered rules after results, and preserve all pre-existing working-tree changes.


Runner: `mitsake/scripts/m1349_frozen_extension_wdl_confirmation.py`. It must locate the actually imported `scrabble_native.scrabble_native` extension module and freeze its `.pyd` file SHA-256 before any position is analyzed; the package `__init__.py` hash alone does not satisfy this requirement. Abort before cohort execution if the extension module path is absent or is not an extension binary.
