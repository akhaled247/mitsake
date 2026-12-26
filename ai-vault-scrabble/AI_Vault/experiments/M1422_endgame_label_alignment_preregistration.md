# M1422 preregistration — bag-empty terminal-label alignment

## Question and correction to the initial hypothesis

M1373 does not use static-evaluation labels: its W/D/L targets are realized terminal outcomes from M1122 self-play. The test is therefore whether those policy-dependent outcomes disagree with optimal W/D/L at the first bag-empty state, and whether bounded exact proof coverage is high enough to justify a later training-label study. Only the last nonterminal post-action example before the bag-empty root can be directly aligned without reconstructing counterfactual histories.

## Frozen diagnostic

Generate 200 fresh deterministic M1122-style local games with seeds 142200001–142200200, using the established top-2/top-4/top-8 schedule. Stop replay at each game's first unfinished bag-empty root, then resume the same policy to terminal and retain only its terminal result. For roots with 7–14 total rack tiles, run the existing native bounded alpha-beta W/D/L solver once with a 100 ms cap and no retry. Incomplete results remain unknown. Compare the exact root-player category with the realized terminal W/D/L converted to the root player's perspective. Also report the prior mover's M1373-perspective label flip (the inverse of root-player realized W/D/L versus the inverse of the exact root category).

Serialize seeds, root tile count, root score margin, exact completion/category, elapsed time, and realized W/D/L only. Do not serialize either rack, bag order, or hidden assignment. The diagnostic is not a competitive strength test and uses no benchmark seeds.

An excluded smoke scans 142299999–142300098 for the first 7–14-tile root; it must replay deterministically, obtain a legal terminal self-play result, and return either an exact category or an explicit incomplete status within the native cap tolerance.

## Interpretation fixed before outcomes

Report eligible-root and exact-proof coverage, exact-versus-realized label flips overall and among absolute root margins <= 20 points, and proof elapsed time. This screen can motivate a separate, prospectively registered label-training experiment only if at least 20 exact roots complete and at least 10% of completed roots flip. It cannot justify training, model adoption, a strength claim, or a production change. If the gate fails, close the route without training.

## Integrity

Freeze this protocol, runner, M1122 generator, game/move/native bridge sources, native extension, and local NWL23 lexicon before smoke. Use only the fresh seed ranges above. Preserve every completed main row and do not retry an incomplete proof.
