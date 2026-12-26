# M1406 preregistration — static terminal-label error with larger-rack proofs

## Question

Do exact W/D/L proofs at the first unfinished bag-empty state correct labels produced by the existing M1122 static suffix often enough to justify a small value-head refit? M1405 established that bounded alpha-beta can prove a useful number of 11–14 combined-rack roots at 100 ms. This study measures label disagreement only; no model fit occurs unless its fixed gate passes.

## Cohort and method

Generate 300 fresh local deterministic M1122-style games, seeds 140610001–140610300, with the established top-2/top-4/top-8 policy schedule. At the first unfinished bag-empty state, run existing native bounded alpha-beta W/D/L with a 100 ms cap, `root_player=game.turn`, and max combined rack size 14. Continue the original static policy to terminal. Independently recompute final score settlement. Keep proof timeouts unknown. For completed proofs, compare the exact root W/D/L category with the static final game category and propagate the exact root category backward to every saved same-game prefix actor-relative label. Report overall outcome flips and close-margin (absolute pre-suffix margin <=20) prefix-label flips, with game-cluster bootstrap intervals. No outcomes select the cohort.

One excluded smoke game is the first seed in 140619999–140620098 whose deterministic first unfinished bag-empty root has at most 14 combined rack tiles. Smoke verifies exact/native invocation, settlement parity, and persisted progress without selecting by proof completion or outcome.

## Fixed advancement gate

Advance only to a separately grouped, small value-head refit if at least 50 roots are eligible, at least 20 exact proofs complete, proof coverage is at least 0.20, and the game-equal close-margin prefix-label flip rate is at least 0.10 with its fixed 20,000-resample game-bootstrap 95% lower bound above zero. This gate is unchanged from the M1391 question. Unknown proofs remain unknown. Any model refit requires its own independent root/seed holdout and actual root-choice value test; these labels alone do not establish strength.

## Integrity

Fresh main seeds are disjoint from M1391 and M1405. Keep NWL23 local. Persist only seed-cluster outcomes, proof metadata, aggregate label counts and timing; no board, move, rack, bag order, or tile assignment. Source-freeze before the smoke and main cohort. No benchmark seeds or production defaults.
