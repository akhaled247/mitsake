# M1172 closeout: board-scored expected bingo value

**NO ADVANCE.** Replacing static leave ranking with discovery-world expected next-turn bingo score changed **5/12** roots (2 early, 3 middle). Held-out paired utility gain was **+0.6328 points/view**, hierarchical 95% CI **[-2.2122, +4.3411]**. Early mean was **-0.3203** and middle **+1.5859**. The registered +1.0 mean and positive lower-bound gates failed. Do not integrate or retune on these views.

Preflight passed on 12 distinct M1126 depth2 clusters (six early, six middle), with six legal roots per view. Candidate actions were selected on 32 public common worlds and evaluated on 64 disjoint held-out worlds/view. All 4,608 held-out root/world values were saved; tile conservation, seven-tile refills, legal action generation, and recorded-action legality checks passed. Runtime was **553.42 s**.

This was an archived-position, six-root one-refill proxy that omits the opponent's intervening move and non-bingo next-turn value. It does not establish win probability, competitive strength, or production latency. No engine source/default, game, or match seed changed. The preceding M1171 run is a separate integrity stop with no inferential result; its two partial rows were excluded entirely.

The initial result serialization omitted the 32 discovery-world root-value matrices. `M1172_discovery_world_replay.py` replayed only the already frozen discovery world IDs; all **2,304** raw values were restored, and every recorded discovery mean and selected root reproduced exactly. This data-completeness repair did not alter the screen's actions, held-out outcomes, or gates.

Artifacts: `M1172_board_scored_bingo_value_preregistration.md`, `M1172_board_scored_bingo_value_screen.py`, `M1172_frozen_fixtures.json`, `M1172_progress.jsonl`, `M1172_board_scored_bingo_value_results.json`, `M1172_discovery_world_replay.py`, and `M1172_discovery_world_values.json`.
