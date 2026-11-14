# M561 collection amendment: complete-prefix handling

During seed 20269755 late endgame, Macondo v0.13.9 SIMMING_BOT exceeded the frozen 6-second context and panicked in `endGameBest` on an empty move list. The collector exited after 17 complete games and ten opponent turns in the partial 18th game. No retries or replacement seeds were used.

The preregistered feasibility floor is 15 complete games and 200 legal Macondo replies. The saved turn stream contains 17 complete games and 215 Macondo replies, so this floor is met. Before calculating score-regret statistics, analysis is amended to use only the completed contiguous prefix (indices 0-16, seeds 20269738-20269754) and discard every turn from partial game index 17. No metrics, thresholds, seed selection, or promotion criteria change. The panel JSON was not written because the collector terminated before its final aggregation; a manifest built only from turn indices, terminal markers, and rack-field presence records completion. It contains no score outcomes.

The partial game and failure are preserved. This diagnostic is labeled as a partial collection with its preregistered minimum met, not a 20-game complete collection. If the integrity audit finds fewer than 200 replies after restricting to complete games, report feasibility failure and stop without replacement.


## Analyzer correction before metric evaluation

The first amended analyzer invocation stopped before reading any reply rows because a stale variable reference expected the absent final panel JSON. No score-regret output was computed or inspected. The corrected analyzer uses completion from the collection-integrity manifest and filters the incomplete game. The analysis amendment freeze is regenerated with the corrected script hash before retry; registered metrics, thresholds, and cohort are unchanged.
