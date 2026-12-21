# M1134 actor-specific bingo opportunity in M1126 depth-2 games

**Finding: Quackle had more bingoable racks and board opportunities; Mitsake converted available opportunities more consistently.** Retrospectively analyzed all 1,919 actor decision-start views from M1126 depth-2 games (952 Mitsake, 967 Quackle). Each actor's own rack from its own trace view was tested for legal all-seven plays on the actual board and bingoability on an empty board. These private racks were used only for offline diagnostics, never as Mitsake policy inputs.

| Actor | Decisions | Rack-intrinsic bingoability | Legal board opportunity | Conversion when available | Missed opportunities |
|---|---:|---:|---:|---:|---:|
| Mitsake | 952 | 136 (14.3%) | 161 (16.9%) | 159/161 (98.8%) | 2 |
| Quackle Toronto | 967 | 180 (18.6%) | 184 (19.0%) | 168/184 (91.3%) | 16 |

Raw selected bingo rates were close (16.7% Mitsake, 17.4% Quackle), despite the opportunity difference. Outcome-conditioned, Quackle's wins had 24.9% board opportunity vs Mitsake's 11.8% in those same losses; the retrospective split is confounded. The overall pattern favors an opportunity/rack-composition bottleneck over Mitsake overlooking immediate bingos, while Quackle itself leaves some visible bingo opportunities unused.

This does not prove which engine causes better racks or whether a leave change would improve wins. Next diagnostic: compare each actor's selected KLV leave and static-equity alternatives by phase to identify concrete differences in rack-retention decisions. Runtime was 343.54 s. No engine sources/defaults or match seeds changed.

Artifacts: `M1134_actor_bingo_opportunity_diagnostic.py`, `M1134_actor_bingo_opportunity_progress.jsonl`, and `M1134_actor_bingo_opportunity_results.json`.
