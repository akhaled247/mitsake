# M1159: Mitsake bingo availability and selection

**Status:** CLOSED / DESCRIPTIVE DIAGNOSTIC / NO ENGINE CHANGE.

Reconstructed legal plays from each of Mitsake's recorded racks and boards in all 80 M1126 depth-2 games (952 Mitsake turns; 40 independent seed clusters). The exact replay found a legal bingo in 161 turns; Mitsake selected a bingo on 159 (98.8%, cluster-bootstrap 95% CI 96.9%–100%). Only two available-bingo turns chose another action.

Availability differed by final game outcome. In wins, 56/221 early turns (25.3%) and 32/142 middle turns (22.5%) had a legal bingo. In losses, this was 26/176 early turns (14.8%) and 14/100 middle turns (14.0%). Cluster-bootstrap intervals overlap, and outcome stratification is confounded. The trace does not establish that rack quality caused wins or losses.

This substantially weakens the hypothesis that Mitsake commonly sees and declines immediate bingos. The observed loss bingo gap is more consistent with arriving at turns with fewer bingo-capable racks than with failing to select an available bingo. The next useful diagnostic is to compare chosen rack leaves with matched, public-information refill worlds and the alternatives available at those decisions. M1122's failed post-refill outcome model remains closed; this result does not revive that evaluator.

No engine source, policy, default, match seed, or official seed changed. The diagnostic used retrospective M1126 racks only to reconstruct exact legal availability. Script: `M1159_mitsake_available_bingo_diagnostic.py`; full records and cluster intervals: `M1159_mitsake_available_bingo_results.json`.
