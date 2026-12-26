# M1440 result: branch-adaptive rackout witness

**Registered gate failed.** On 15 threat roots disjoint from M1439's main and smoke cohorts, the branch-adaptive witness method proved no nonterminal win. It tested 55 root actions and 788 candidate own rackouts. It checked 243 opponent replies across candidate branches; 189 replies had at least one immediate winning rackout response for the root player. Two roots hit the 250 ms cap; median/p95 root time was 22.23/250.37 ms. The advancement gate required at least one complete certificate within the cap.

Allowing a different rackout witness on each opponent branch did not recover a certificate. The branch counts are conditional on early rejection of candidate actions and are not an estimate of universal coverage. Together with M1439, these screens do not support the witness-based route; stop it without source integration. The inputs were public bag-zero states only. No game outcomes, match seeds, shared engine source, or native rebuild were used.

Artifacts: `M1440_branch_adaptive_rackout_witness_preregistration.md`, `M1440_source_freeze.json`, `M1440_smoke.json`, `M1440_results.json`, stdout/stderr logs, and `mitsake/scripts/m1440_branch_adaptive_rackout_witness_screen.py`.
