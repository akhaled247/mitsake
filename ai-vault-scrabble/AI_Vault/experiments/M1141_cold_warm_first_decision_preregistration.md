# M1141 cold vs warm first depth-2 decision

Status: preregistered before replication. This is a seedless mechanism diagnostic using existing M1140 public views; repeated use is intentional and cannot support independent strength inference.

## Question

M1140's first SearchAgent call on one process took 1,928 ms wall but only 172 ms CPU, while later calls on distinct views took about 95-282 ms. Test whether the same position is slow on the first call in a fresh process and faster on a second identical call after native/KLV initialization.

## Frozen cohort and arms

Use the eight historical-slow public views already frozen by M1140. For each view, launch a fresh sequential Python subprocess, load the same local NWL23 lexicon, then run two new SearchAgent instances on the identical view with identical seed and fixed config: six candidates, four trials, depth two, 2,000 ms rollout cap and total deadline, max-score reply, equity pool, exact endgame threshold six, score-sacrifice guard and cooperative movegen deadline enabled. First call is cold; second is warm in the same process. Calls are sequential. Do not perform additional warmups.

Measure each decision's wall and process CPU separately; record full SearchStats, legal action, same-action parity, source/native hashes and subprocess startup wall. Cache state is the sole intended within-process difference. Do not change source or environment between pairs.

## Gates

Initialization effect supported only if all 8 pairs complete with legal actions and full stats, at least 7/8 cold/warm actions match, median cold-minus-warm wall >=100 ms, and paired-position bootstrap 95% lower bound >50 ms (10,000 resamples, seed 1141). Otherwise do not propose a startup/prewarm change from this evidence. If wall drops without CPU or native/root/trial stage timing changes, report the effect as wall-only and investigate scheduler variance before implementation.

## Claims and integrity

This repeated-position test only assesses a cold-process mechanism. It cannot claim a playing-strength or broad performance gain. Keep NWL23 local. No games, official seeds, defaults, or source modifications. Preserve each subprocess output and all per-position rows.
