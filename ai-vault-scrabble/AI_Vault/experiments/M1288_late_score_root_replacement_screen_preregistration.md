# M1288: fixed-work late score-root replacement screen

## Hypothesis

On late public positions, replacing the lowest-ranked sixth equity root with the highest immediate-score play outside the top five equity roots can recover rare useful candidates without raising the production 6-root/4-trial work count. The mode activates only when bag count is 19 or lower and is opt-in.

## Cohort

Use the remaining audited M1284 control-arm public decision views after excluding all M1286 and M1287 seed clusters. Assign each seed cluster the W/L label of its smallest game index. Select six win and six loss clusters with a play at bag count 7-19, using fixed SHA order `M1288:<label>:<cluster>`; choose the first-game play closest to bag count 13. Use 32 new shared public unseen-rack worlds per view under namespace 128809041. The smoke uses an additional excluded cluster. No official game seed is reserved or consumed.

Only public views, legal moves, recorded selected actions, and post-audit outcome labels used for W/L balancing are allowed. Hidden racks and actual draws are never supplied to candidate ranking or value calculation. M1284 positions and outcomes remain development evidence only.

## Arms and measurement

Control is production depth1 equity-six, four independent legacy trials/root. Candidate is the proposed late-only root set: five best equity roots plus the best immediate-score root outside those five, with equity fill if no outside score root exists. It is also six roots and four independent legacy trials/root. At bag count above 19 it must return the exact control root list. The Rust and Python candidate-set functions must agree on public fixtures.

For each view, compute D1 and D2 legacy values for equity-six, score-six, and the recorded legal action on the same 32 sampled racks. Run 16 actual SearchAgent choices per arm with matched seed values and record the root, completed trials, and full decision time. Compare each chosen action's D2-reference regret against the union best. Primary screen is control-minus-candidate mean regret across 12 clusters; require at least +0.50 points and a stratified 95% cluster-bootstrap lower bound above zero to advance. Secondary measures are choice changes, outside-equity admission rate, root count, completed work, and decision time.

## Decision

A pass allows a fresh-seed, serious-opponent W/D/L panel proposal only. It cannot change champion defaults. Failure closes the late-replacement rule. No post-result changes to the estimator, sample count, or gate.

## Integrity

Run disjoint smoke and root-support/native parity checks before the cohort. Freeze source, native binary, data, and lexicon hashes. Save all root identities, value matrices, actual choices, timing, schedules, and an independent audit. The proxy remains policy-dependent; no strength claim follows from this screen.
