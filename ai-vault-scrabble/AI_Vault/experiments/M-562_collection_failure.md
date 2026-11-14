# M562 collection failure

M562's frozen 20-game cohort stopped on seed 20269764 (game index 6) when Macondo v0.13.9 `SIMMING_BOT` exceeded its six-second context and panicked in `endGameBest` with an empty move list. Six games completed (76 Macondo replies); the seventh game has 23 recorded turns and is excluded. The preregistered minimum was 15 complete games and 200 legal plays, so **no rank or strength metrics were computed**. No retries or replacement seeds were used. The entire reserved block 20269758-20269777 is spent.

All 27 frozen implementation/helper/data files still match. The turn stream is preserved with SHA-256 `edaf70b29d99e5f44d136965a8010acb49c9d59422d52a0ca2ac9d710d8f9e1b`. See `M-562_collection_integrity.json` and `M-562_implementation_freeze.json`.

This is a Macondo runtime feasibility failure, not evidence for or against the static-equity rank hypothesis. The next cohort raises only Macondo's fixed action context to 12 seconds and uses fresh seeds; the resulting claim will apply to that explicitly budgeted Macondo configuration.
