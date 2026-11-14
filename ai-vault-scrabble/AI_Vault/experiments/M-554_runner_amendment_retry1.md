# M554 runner amendment retry1

The preregistered implementation freeze was written and its eight input hashes passed, but the launch command failed before opening the script because it supplied `mitsake/scripts/...` while setting `cwd=mitsake`. Source checks: zero. Retry1 corrects the launch path to `scripts/...` and explicitly inserts the engine root on `sys.path`; no transcript, expected scores, source payoff matrix, equilibrium equations, or gates change. A separate retry1 freeze is required before execution.
