# M1377 closeout — terminal value of uniform-union checkpoint

## Result

All 96 fresh registered roots completed with zero errors. The uniform-union checkpoint changed 3/96 root actions (3.125%). Every changed root kept the same terminal W/D/L: the three transitions were win→win, loss→loss, loss→loss. Mean paired match-point delta was exactly 0.000/root with a degenerate 95% bootstrap interval [0,0]. Mean paired spread delta was +0.1146/root (total +11 points; 95% interval [-1.4063,+1.4896]).

Root-call latency p50/p95/max was 986.7/1,279.4/1,338.3 ms, meeting the registered 2,000/2,050 ms root limits. Measured full simulated game chooser time (static M1122 continuation) averaged 1,106.1 ms control and 1,086.1 ms checkpoint; p95 1,523.8/1,494.9 ms. This is a local paired continuation result, not an external-opponent strength claim.

The advance gate failed on both action count (3 vs >=8) and MP gain (0 vs >=0.05). No external test or default promotion follows. The M1376 checkpoint source changes are removed from production because this fresh terminal screen found no W/D/L changes and very low activation. Registered artifacts and raw progress remain for reproducibility.

## Artifacts

`M1377_uniform_checkpoint_terminal_preregistration.md`, `M1377_source_freeze.json`, `M1377_run.ps1`, `mitsake/scripts/m1377_uniform_checkpoint_terminal.py`, `M1377_results.json`, and `M1377_progress_137710000.jsonl`.
