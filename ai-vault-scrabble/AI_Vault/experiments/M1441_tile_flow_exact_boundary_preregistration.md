# M1441 preregistration — real tile flow to exact bag-empty value

## Question and hypothesis

Do legal root-action alternatives in 2–6 tile pre-endgames produce useful, reproducible W/D/L differences after realistic chronological refills and a switch to exact bag-empty solving? M1431's one-reply score estimate and M1432's directionless branch tempo counts do not model the actual tile sequence. This screen measures whether the exact boundary resolves enough matched action choices to justify a policy study.

## Frozen screen

- Source: actor-public M1372 Search turns only. No outcome, final spread, opponent rack, or terminal fields may be read. Eligible rows are logged plays with public bag count 2–6.
- Exclude exact public keys present in M1435. Choose the lowest SHA-256 keys from distinct M1372 pairing clusters; first two are smoke only, next twelve are main. No game seed is invoked or reserved.
- For each main root, baseline is its logged legal action. Alternative is the highest static-equity move among the six native top moves that differs from baseline; roots without one are ineligible and replaced by the next hash-selected distinct cluster before outcomes are opened.
- Eight independent public-compatible physical tile permutations per root. Both actions receive identical starting opponent rack and ordered bag. All subsequent actors use only their current PublicView and deterministic native static-equity rank one; sampled hidden assignments are never passed to a chooser.
- Continue actual `Game.apply` transitions through refills until terminal or the bag first empties. At that boundary call `native_solve_endgame_outcome_bounded` from the root actor's perspective with a 250 ms cap and 14 combined rack tiles. Complete proof gives W/D/L; terminal game uses actual settled score. Timeout/incomplete remains unknown `[0,1]` match points.
- Report paired W/D/L deltas only on complete pairs, plus conservative all-pair bounds assigning every unknown candidate/control result adversarially. Also report transition frequency, paired proof completion, action changes, nodes, wall time, and crashes. No strength or policy claim.

## Advancement / stop rule

Stop if fewer than 60 of 96 branch pairs reach terminal or exact-solver boundary, fewer than 48 pairs are fully resolved within cap, or fewer than 3 roots show any resolved W/D/L action difference. Otherwise this is feasibility only and may justify a separately registered independent-world terminal-value screen. No engine source, default, build, official seed, or adoption change is allowed.

## Integrity

Freeze source/input hashes and loaded native-extension hash before smoke. No native rebuild. Keep every solver timeout as unknown. The script records no tile identities, rack contents, boards, or game outcomes. Artifacts are unique to M1441. Preserve all coworker-owned engine/build/seed state.
