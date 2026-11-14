# Session 257 - M546 collection failure

M545 fresh posterior signal was positive in 5/5 selected M544 states, but context deadlines expired all five calls. M546 attempted an independent ten-game cohort on seeds 20269708-20269717. Pre-run freeze passed (69 inputs). Four games completed; the fifth hit Macondo v0.13.9 `endGameBest` context deadline and panicked indexing an empty move slice. Aggregate panel absent; 10/10 collection gate failed. Retire all seeds, do not replay/select/analyze partial states.

Next fresh seed 20269718. M547 should preserve Macondo bot/runtime but set 6s decision allowance, reserve a new block, preregister, and fail-fast verify freezes before launch. This is data collection, not strength comparison. No production/default/champion changes.
