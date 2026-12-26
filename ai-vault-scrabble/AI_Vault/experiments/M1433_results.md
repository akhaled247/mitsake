# M1433 — public reply-threat calibration

**Development screen passed its registered predictor gate.** On 231 every-fourth Search→Macondo pairs from the audited M1372 panel, a public-unseen rack sampler with 64 racks per root predicted whether Macondo's actual next reply scored at least 50. AUC was **0.788** (pairing-cluster bootstrap 95% CI **[0.717,0.853]**). Brier improvement over leave-one-cluster-out reply prevalence was **+0.0171**, but its CI **[−0.0029,+0.0378]** includes zero. The registered point-estimate threshold passed; independent validation was required before using the signal.

The analysis sampled only the actor's public board/rack/unseen counts and did not inspect hidden racks. Winner/spread was used only for a descriptive outcome-group summary after predictive metrics were fixed. No strength inference or policy change.

Evidence: `M1433_results.json`, preregistration, runner `mitsake/scripts/m1433_public_reply_threat_calibration.py`.
