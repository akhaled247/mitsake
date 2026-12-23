# M1347 preregistration — public-world opponent bingo exposure

## Motivation and skepticism

Descriptive analysis of completed, audited M1315 rollout games found mean net bingo differential (Mitsake minus Macondo) +1.00 in Mitsake wins and −0.865 in losses; the win-minus-loss difference was 1.865 bingos (32-pair-cluster bootstrap 95% interval [1.25, 2.46]). This association is unsurprising and does not establish that Mitsake's choices caused the bingos. M1339 tested a generic high-reply-score tail and did not advance; this screen isolates whether legal opponent seven-tile bingos are actually exposed by alternatives in the current supported root set.

## Outcome-blind cohort and mechanism

Read only M1315 `completed_decision.public_view_before` records for `agent_id=search`; do not load panel result files or inspect later turns. Require opponent rack size 7 and bag count 1–45. Select at most one position per seed cluster using a fixed hash, then take the first 20 eligible clusters. Reconstruct the current Rust production 6×4 selected action and current six-action equity support on each public view.

For each selected action and each of 32 common physical opponent-rack samples drawn from the public unseen pool, apply the root move and use complete legal move generation to determine whether the opponent has any legal play using all seven rack tiles. Do not use the actual opponent rack. Compare the current selected action with supported alternatives whose static equity is at most 5 points lower, retaining all worlds in the denominator. This is a one-reply threat exposure diagnostic; no continuation score or match result is inferred.

## Gate and disposition

Advance only if at least four of 20 roots have current-action bingo exposure ≥12.5% and an admissible alternative reduces it by ≥12.5 percentage points on the same worlds. Otherwise close as insufficient actionable exposure. A pass requires a separately registered terminal continuation/value test on fresh worlds before any game panel. No production source/default change or strength claim follows this preflight.
