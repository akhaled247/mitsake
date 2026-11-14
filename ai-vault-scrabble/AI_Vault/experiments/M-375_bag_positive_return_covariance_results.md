# M-375 result: root eligibility infeasible

The fresh 40-game cohort on seeds `20266599-20266638` completed within the four-hour cap and passed M-310: 40/40 valid games, balanced seats, 983 trace rows, 485 search turns, 485/485 unseen-multiset checks, and zero privacy violations.

The frozen bag-positive root filter also required combined rack sizes 7 or 8. It yielded **zero eligible roots**. No candidate worlds or covariance values were evaluated, so M-375 provides no evidence for or against common-random-number variance reduction.

To diagnose support only, I counted public search-turn telemetry after the failed gate: 107 turns had bag count 1-20 and combined rack size 14 (7+7), with at least one such turn in all 40 games. These counts do not use hidden opponent racks or move-return values. They motivated M-376's corrected full-rack eligibility on fresh seeds `20266639-20266678`. M-375 panel outcomes, roots, and covariance data are not reused.

Artifacts: [integrity audit](M-310_live_data_audit_20266599_M375.json), [panel](bench-external/M-375_paired_covariance_observation_20266599_40games.json), [trace](traces/M-375_paired_covariance_observation_20266599.jsonl), [preregistration](M-375_bag_positive_return_covariance_preregistration.md). Champion, defaults, M-301, and EX-182 are unchanged.
