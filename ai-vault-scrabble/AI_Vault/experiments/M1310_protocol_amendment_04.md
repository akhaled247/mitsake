# M1310 protocol amendment 04

**Before any game started:** the runner completed configuration and pinned-engine checks, then rejected the smoke before `Game.new` because SIU movetime remained at its 1,000 ms default while Mitsake's registered decision clock was 2,000 ms. No game or panel JSON was produced. Seed 20302946 is retired. Set `--siu-movetime-ms 2000` to match the SearchAgent deadline, as required by `macondo_match.py`. All other settings remain fixed. Use fresh smoke cluster 20302947; the main block 20302936-20302943 remains reserved and uninvoked.
