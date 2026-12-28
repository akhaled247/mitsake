# Owner experiment-tree queue progress (2026-12-28)

Exclusive queue directive `MSG-20261228T141649Z-52f7e4` (OWNER-tree-queue-2026-12-28).
Working on `develop`; all research artifacts are fresh-local, nonofficial,
default-off; no official seed blocks, defaults, panels/promotion unless a
node's gates require and pass. One tree node is running at a time.

Order completed during this queue segment (all recorded in
`docs/research/orchestration/experiment_tree.json` with artifacts):
- `VALUE-102` fail (Brier passed 5.2%; within-root ranking/MP CI failed).
- `SLATE` fail after census: collapsed-with-omission 50/512=9.77% <10%.
- `SLATE-PRICE` fail: 8/194 veto fallback activation 4.12% <5%, static spread
  -0.218 CI [-0.620,+0.117].
- `RENEW` fail census: qualifying pairs 10/512=1.95% <10%.
- `RENEW-RENT` blocked (parent RENEW persistence failed); `RENEW-RESET` blocked.
- `RENEW-TURN` fail policy: supply interaction +2.95 CI [-2.68,+8.64], MP
  candidate-baseline +0.344 CI [-0.728,+1.446].
- `A102` fail: Brier reduction 5.62% pass, policy vs baseline +0.0117 CI
  [-0.0105,+0.0348], vs native -0.0004 fail.
- `A103` **success**: quantile CRPS proxy 41.627->39.167 (-5.91%), policy MP
  0.44883 vs baseline 0.41211 (+0.03672 CI [+0.01641,+0.05781]) and native
  0.43711. Default-off `SearchAgent(a103_quantile_forecast=True)` integrated;
  focused tests and matched-clock static check (max overrun 0.0 ms) passed.
- `A104, A105, A106, A107, A108, A109, A110, A111, A112, A113, A114, A115,
  A116, A117, A118, A119, A120, A121, A122, A123, A124, A125, A126, A127,
  A128, A129, A130, A131, A132, A133, A134, A135, A136, A137, A138, A139,
  A140` all fail/closed with individual prereg/evidence/closeout artifacts
  under `docs/research/discovery/` and tree summaries. No option integrated
  from failed nodes; no defaults changed.
- `A141` currently background run (bingo opportunity-cost follow-up after
  census 42/1000 opportunities >=20 trigger; script
  `docs/research/discovery/tools/a141_bingo.py`). Wait for completion then
  update tree and continue queue.

Unrelated dirty worktree state (persistence/runtime/M1472 etc plus paused
earlier G01 uncommitted experiment code) is preserved; no staging/reset.
Committed state before this queue segment: `5b009faf` on `develop` plus
uncommitted prior experiment artifacts/changes. A103 integration and related
new VALUE/SLATE/RENEW/A files remain uncommitted unless explicitly staged in
a later atomic commit; do not `git add -A`/reset. Official seed ledger next
free remains `20304557` (no official blocks consumed).
