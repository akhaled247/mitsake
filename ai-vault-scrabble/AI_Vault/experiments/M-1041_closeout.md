# M-1041 closeout ? deadline origin diagnostic

**COMPARATOR INVALID / NO INFERENCE for the registered equal-effective-deadline question.** The complete profile used fresh local fixtures **10402007/17/27** and randomized four repeats across C1200, C1185, and T1200. All actions were legal, support matched, allocated ceilings equaled support ? 64, work counters stayed within ceilings, and T1200 wall was at most **1200.22 ms**. T1200 reduced C1200 wall by **12?28 ms**, while completed trials were lower.

The C1185 comparator did not share T1200's effective absolute deadline: source inspection showed T1200's deadline began at `call_started`, while ordinary depth-2 cap timing began after root generation and ranking. Thus T1200 lost **23?93** full trials per paired call against the purported matched comparator. This supports a clock-origin correction, but M1041 is not evidence for the corrected equal-deadline work cost. M1041 artifacts are immutable; no criteria changed.

Evidence: `M-1041_profile.json`, append-only `M-1041_progress.jsonl`, preregistration, and runner `mitsake/scripts/m1041_parallel_deadline_work_clock_screen.py`. Fresh M1042 was preregistered to use the actual depth-2 cap start.
