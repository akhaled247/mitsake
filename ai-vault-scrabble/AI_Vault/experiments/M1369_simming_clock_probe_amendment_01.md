# M1369 amendment 01 — natural-end gate implementation

The first M1369 probe used the registered fresh development seed 13690001 and completed a Macondo self-play game naturally after 25 legal turns. The source gate incorrectly required exactly 40 turns even though the preregistration says **at most** 40 and explicitly stops at natural game end. The saved output was not persisted as an artifact and its aggregate was not interpreted. This is an implementation mismatch, not a change to the registered gate or budget.

For the next fresh development seed 13690002, pass means zero search/parse/play errors, every observed turn is legal, every observed wall is <=2,050ms, and either 40 plies complete or the game ends naturally earlier. No game outcomes or spreads are computed. Seed 13690001 will not be reused.
