# M1289: unstratified fixed-work late root replacement screen

## Purpose and hypothesis

M1288's preregistered balanced cohort was infeasible (8 eligible wins, 4 eligible losses among 12 remaining clusters). M1289 asks the same policy question with every remaining eligible cluster included and with outcome labels excluded from selection, measurement, and analysis. The candidate may reduce D2-reference regret by admitting the best immediate-score root outside equity top five while retaining six roots and four trials per root.

## Cohort and independence

Use the first game from every M1284 control seed cluster with at least one SearchAgent play at bag count 7-19, excluding all M1286 and M1287 clusters. Select the eligible play closest to bag count 13 (tie: earliest turn). Order clusters by SHA256 of `M1289:<cluster>`. Expected cohort size is 12 based on the preflight counts; if it differs, stop before any values or choices. Do not use or report W/L labels. These remain development positions from M1284; they support no strength claim.

## Arms and measurements

Control: production depth1 equity-six, 4 trials/root. Candidate: bag <=19, top five equity roots plus highest immediate-score root outside those five, equity-fill to six; same depth1 6x4 work. Use 16 matched SearchAgent seed pairs per position, four workers, and a 2,000 ms per-decision cap. Every choice must complete exactly 24 trials, return a legal move, and avoid fallback; otherwise mark the screen invalid and do not analyze the gate.

For each view, evaluate equity-six, score-six, candidate-six, and the recorded legal action with D1 and D2 legacy values over 32 shared unseen-rack worlds. World namespace: 128909041. Estimate each actual choice's regret against the D2 mean-best root in that view's union. Primary effect is the equal-weight mean over 12 clusters of (control mean regret minus candidate mean regret). Use 20,000 deterministic cluster-bootstrap resamples, seed 128909042. Advance only if effect >= +0.50 points and the 95% cluster-bootstrap lower bound > 0. Report completed work and full decision wall time.

## Integrity and decision

Preflight the cohort and root parity before value work. Freeze source, runner, data, lexicon, and native binary hashes. Do not inspect or group by game outcome. No official game seeds are involved. A pass allows only a fresh-seed serious-opponent panel proposal, never a champion default change. A failed screen closes this root replacement rule for this evidence line.
