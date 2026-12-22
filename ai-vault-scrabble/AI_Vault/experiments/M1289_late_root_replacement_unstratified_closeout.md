# M1289 closeout: no late root replacement gain

The unstratified cohort preflight selected all 12 eligible M1284 control clusters disjoint from M1286/M1287. All bag counts were 10-18. Outcome labels were not used for selection or analysis. The run completed 16 matched choices per arm per position at exactly 24 trials each, four workers, and 2,000 ms decision caps.

Candidate-minus-control regret improvement against the D2 legacy reference was +0.0365 points/position (20,000-resample cluster-bootstrap 95% CI [-0.1828,+0.3286]); the registered +0.50/lower-bound-positive gate failed. Candidate choices changed 2.60% of calls. Mean decision wall was 64.03 ms candidate vs 58.12 ms control. A separate deterministic replay audit verified all 12 selected clusters, Python/Rust root parity, root/reference identities, 32-world D1/D2 matrices, the 16 schedules per arm, completed work, regrets, and the bootstrap interval.

Decision: close this late score-root replacement rule for this evidence line and revert its engine implementation. No official seeds or strength claims. These are M1284 development positions and a policy-dependent D2 proxy; a serious-opponent panel was not warranted by the failed gate.

Evidence: `M1289_late_root_replacement_unstratified.json`, `M1289_late_root_replacement_unstratified_audit.json`, and preregistration.
