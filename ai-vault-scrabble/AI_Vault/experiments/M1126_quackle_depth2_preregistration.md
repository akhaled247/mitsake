# M1126: Quackle Toronto depth-2 competitive comparison

Preregistered 2026-12-19, before reserving or invoking official seeds. This is an exploratory external strength comparison; it cannot promote a champion default.

## Hypothesis and intervention

On the M1094 loss/control replay cohort, uniform rollout depth 2 changed the selected action on 8/16 early/mid views under the same 6-root × 4-trial, 2,000 ms profile; this is a development signal only. M1126 tests whether that added reply/counter-reply modeling improves actual play against the pinned Quackle Toronto policy under equal cumulative game clocks.

- Control: current champion policy, `SearchAgent` with 6 candidates, 4 trials, rollout depth 1.
- Candidate: the identical policy and resource settings with rollout depth 2.
- Both: `equity` candidate pool, exact endgame enabled through 6 unseen rack tiles, 2,000 ms rollout cap, 2,000 ms cooperative total-decision deadline, 4 Mitsake workers, NWL23.
- Opponent: Quackle Toronto source `35e11bb21a3bf362c533541d0b5fe8ad92a0c08f`, `ComputerParameters{2,false}`, one worker. The thread difference is disclosed; each side receives the same 60,000 ms cumulative `Game::haveComputerPlay` wall per game.
- Hardware: AMD Ryzen 7 PRO 8840HS, Windows 11 Pro; both engines run locally. NWL23 stays local.

## Frozen implementation and preflight

Freeze manifest: `M1126_candidate_freeze_manifest.json`, SHA-256 `8bdb17c5857d0a9cfa712f7e7a8a5bb86461c6d051d94600190526cfea6f2ca3`. It records the dirty-worktree revision, Quackle source, worker/adapter/runner, paired analysis script, archived M1126 source copies, all Mitsake Python modules and native extension, lexicon and generated Quackle lexicons.

Rebuild the adapter in WSL from the pinned source checkout with: `g++ -O3 -DNDEBUG -fPIC -std=gnu++17 -I source -I source/test m1126_adapter.cpp source/test/trademarkedboards.cpp build/quackleio/libquackleio.a build/libquackle/libquackle.a $(pkg-config --cflags --libs Qt5Core) -lpthread -o m1126_adapter`.

Both depth profiles passed the isolated seedless Quackle adapter preflight. The adapter checked the worker-reported depth, 6 candidates, 4 trials and both 2,000 ms settings; returned a legal Mitsake move; validated Quackle ordinary and late moves plus pass/exchange mapping; and wrote a public decision trace that independently replayed legally. Preflight artifacts are `M1126_depth1_seedless_preflight.*` and `M1126_depth2_seedless_preflight.*`.

## Design and analysis

- Fresh paired seed clusters: **40**, seeds **20302171–20302210**. Each seed is used once per seat assignment in each arm; both arms use this same reserved block. Total: 160 games.
- Within each arm, play two games per seed with Mitsake in each seat. The candidate and control are paired by seed cluster.
- Primary: candidate-minus-control cluster match-point rate (win 1, draw 0.5, loss 0). Report each arm W/D/L and the paired mean delta with a two-sided 95% percentile bootstrap over the 40 seed clusters, 10,000 resamples, RNG seed 1126.
- Supporting: candidate-minus-control mean spread, its paired cluster-bootstrap 95% interval, and charged cumulative game decision wall by engine and arm.
- Advance this opt-in candidate for further evaluation only if mean match-point delta is at least +0.025, the paired interval lower bound is above zero, mean spread delta is nonnegative, and all integrity and clock checks pass. No default change or champion-adoption claim follows from this panel.
- Any child error, incomplete game/trace, replay/privacy failure, cumulative clock violation or missing cluster invalidates inference for the panel. Stop without retries, replacements, interim outcome-based stopping, or seed reuse; the invoked block remains `INVOKED_RETIRED`.

## Invocation and completion

After the seedless preflight, source/asset freeze and absent-output check, reserve the block as `RESERVED_NOT_INVOKED`. Immediately before the control arm, mark the full block `INVOKED_RETIRED`. Run the control arm once with `.tools/quackle-35e11bb/m1126_runner.py --panel 20302171 40 M1126_control` and depth 1, then the candidate arm once with `--panel 20302171 40 M1126_depth2` and depth 2. Do not inspect outcomes between arms. Run `M1126_paired_analysis.py` only after both arms and their panel summaries complete. Mark seeds `CONSUMED` only after the independent paired analysis and integrity audit succeed; otherwise retain `INVOKED_RETIRED`.
