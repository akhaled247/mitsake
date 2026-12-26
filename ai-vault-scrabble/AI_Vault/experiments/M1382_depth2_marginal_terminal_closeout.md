# M1382 closeout — depth-2 marginal terminal screen failed gate

## Result

The registered 96-root, 4-world paired screen completed after an amendment retired the first failed world-seed block. Depth-2 spread changed 29/96 root actions. Against the frozen static-equity continuation, current depth-1 was 220-1-163 W-D-L and depth-2 was 226-1-157. Mean depth-2-minus-depth-1 terminal match points were +0.015625/root, with a 20,000-resample source-cluster 95% CI [-0.0078125,+0.0416667]. Mean spread delta was +3.0599 points/root (95% CI [-0.5547,+6.9818]). The preregistered +0.02 MP/root and CI-lower>0 requirements both failed. No terminal-value advance or production/default change.

Depth-1 root latency p50/p95/max was 54.7/225.2/692.2ms; depth-2 was 114.0/639.2/898.9ms. At 12.307 decisions/game, projected chooser work was 1.077s vs 2.570s. This is a projection from root decisions, not a measured full-game budget. Depth-2 stayed under the registered 2,000ms p95 / 2,050ms maximum gate.

## Integrity and limitations

All 96 actions were locked and legal in the identical native equity top-six before terminal worlds. Four paired worlds/root completed (384 total); an independent replay reproduced both registered confidence intervals exactly. Root-cluster uniqueness and seed uniqueness passed. Progress records contain only root identifiers, public hashes, seed labels, and paired score deltas; no sampled hidden rack or bag is serialized. The aggregate W-D-L totals are available, but paired transition categories were not persisted, so exact win-to-loss / loss-to-win counts cannot be recovered without spending new worlds; none were rerun.

The first continuation invocation stopped at a pre-existing M1378 `NameError` before any branch completed. World seed 138230000 was retired; the remaining original block was retired conservatively. Amendment 01 changed the block to 138231000–138231383 and bound the already-existing native static-equity rank-one function into the helper. A no-hidden-world static-pick smoke passed before the resumed run. The 96 locked actions did not change. Frozen source hashes and independent data replay passed.

Artifacts: `M1382_depth2_marginal_terminal_preregistration.md`, `M1382_source_freeze.json`, `M1382_actions_locked.json`, `M1382_terminal_progress_attempt02.jsonl`, `M1382_terminal_results.json`, and `mitsake/scripts/m1382_depth2_marginal_terminal.py`.
