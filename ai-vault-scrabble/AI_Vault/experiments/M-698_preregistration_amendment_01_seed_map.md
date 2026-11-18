# M698 preregistration amendment 01: fresh source-seed frames

**Date:** 2026-11-17. **Timing:** before collector implementation freeze and any local seed use.

Use local NWL23 RandomAgent source frames **6980201-6980500** for development and **6981001-6981300** for heldout. Attempt each seed at most once and select no more than one state per game. Stop when the registered split minimum is met or the 300-seed frame is exhausted. Retire the entire block after one attempt, including unused IDs. If heldout coverage is inadequate or any frozen integrity/resource gate fails, do not expand or replace the frames under M698.

This amendment only fixes the source-seed mapping; it changes no eligibility, quotas, agent settings, solver, value definition, statistical diagnostic, or resource threshold. Heldout exact values and hidden-world labels stay closed until development feasibility passes and both frozen agent arms complete on the public cohort.
