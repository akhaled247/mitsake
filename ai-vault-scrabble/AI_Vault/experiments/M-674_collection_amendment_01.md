# M674 pre-data collection and seed amendment 01

**Date:** 2026-11-16, before M674 source freeze, seed reservation, source games, positions, or outcomes.

Clarify collection to match the successful M673 public-root procedure while keeping every M674 root and split newly sampled. Run the pinned EX043 Macondo v0.13.9 NWL23 one-game source trajectories with Mitsake's frozen champion in the opposing seat, alternating seats by the existing runner rule. Capture turn JSONL with the acting Mitsake rack only; do not inspect source panel outcome JSON or Macondo racks.

Reserve 10 seeds/profile only after the M674 code and executable source freeze passes: HASTY 20296208-20296217, SIMMING 20296218-20296227, ELITE 20296228-20296237. Validate with the repository's `validate_panel_seeds` before launch. The pre-data validation returned OK for all three blocks. Next fresh seed after this conditional reservation is 20296238.

Select at most one state/game using the M673 label-free legality and public tile-inventory checks: acting Mitsake rack size 7, consistent unseen-tile counts, and at least 12 legal plays. Deterministically order candidate turns by SHA-256 of `M674|candidate|<profile>|<seed>|<turn_index>`. Within profile, sort eligible source seeds by SHA-256 of `M674|split|<profile>|<seed>`; first five development, last five heldout. No score, root utility, opponent rack, or game result may affect eligibility or split. If any profile has fewer than eight eligible games, stop as infeasible; target remains 30 with 15/15 split and 5/profile/half. Do not replace seeds or profiles.

Collection cap is 2,700 seconds total. Any launch, data-integrity, or executable-freeze failure retires all 30 seeds. This amendment preserves the registered evaluator, estimator/allocation rule, equal call budget, reference, primary metric, bootstrap, pass/evidence-against gates, and three-hour combined evaluation cap. It adds no production or strength authorization.
