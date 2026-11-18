# M687 exact-oracle feasibility checkpoint

**Checkpoint date:** 2026-11-16  
**Mission:** Continue making Mitsake stronger against Macondo. Active; not complete.  
**User communication preference:** No routine chat progress updates; communicate at major milestones only. Research and status belong in repository artifacts.  
**Git:** Do not commit, push, reset, or clean. Preserve all preexisting modified/untracked work.

## Current verified state

- Champion remains guarded legacy Rust depth-1 6x4. No production defaults, EX-182, ladder, or champion changed.
- M683 public-observation MCTS is implemented in `mitsake/scrabble_engine/m683_information_mcts.py`, `m683_rollout.py`, and related modules. Focused Tier 1 passed 10 tests; exact physical/multiset tiny fixture values agreed. Timing-only fixture completed 512 simulations per arm in 5.44s and 5.39s. No M683 strength or regret claim.
- M683 ordinary RandomAgent cohort: 2 eligible public roots in 40 games (one per split). No algorithm values; seed block retired. See `experiments/M-683_disposition.md`.
- M684 tested rack-preserving low-bag generation: 7/40 roots versus 8/40 ordinary random, with large split variation. Intervention was not supported as a yield improvement. See `experiments/M-684_disposition.md`.
- M685 fixed 100-game development/heldout splits yielded 8 and 17 eligible roots, failing its 10-per-split floor. No action or exact values. See `experiments/M-685_disposition.md`.
- M686 preregistered first-ten quota sampling succeeded: 10 development roots in 38 games and 10 heldout roots in 65. Public cohort file SHA-256 `e6a75cc5ddae0dfdec4664f3d40bfba2e96219e933e790dfb2313b1ac171762e`. Embedded cohort digest `7ec600ca6332a13a82aa325a94bad1fe19b8a7ff6b0990cb698139fcbe121288`. Cohort data has public observations only.
- M687 froze first-ten roots and top-four action supports per split. Development exact physical-index reference completed 7/10; seeds 6860004, 6860031, and 6860034 timed out at the 60s parent cap. All workers were killed/reaped; no integrity failures. Gate required 8/10, so heldout exact work was not started. Worker discards exact values; output contains only status, expansions/time, and process cleanup. Result SHA-256 `17402d90a82c894e31c6ff3b2d8b6490a4e764bfdd0d638df757e18aabd1f64e`; gate SHA-256 `e8a46e07094e4841d853bdc849476507710c81348ec9c3f73e3392baaf73249a`.
- M683's algorithm hypothesis remains untested. Exact-reference feasibility is the current bottleneck; do not repeat the same local exact-reference attempt with higher caps or replace timed-out roots.

## M687 reproduction

From `C:\GitHub\scrabble\mitsake`:

```powershell
.\.venv\Scripts\python.exe scripts\m687_run_exact_feasibility.py development
.\.venv\Scripts\python.exe scripts\m687_analyze_feasibility.py
```

Do not run heldout. The 7/10 result fails its preregistered gate.

## Research selection and next action

`experiments/M-687_post_disposition_research_slate.md` compares Search, Belief, and Opponent-policy families. It selects a direct, fresh, compute-matched Macondo evaluation of bounded public-information search against the guarded legacy Rust depth-1 6x4 champion. This avoids dependence on the now-infeasible exact local oracle and directly measures the project objective. Before implementation, inspect current `CONSTRAINTS.md`, frozen EX-182 court, Macondo harness, current opponent ladder, current source state, and the applicable research-diversity policy. Profile the candidate under the actual per-decision budget before reserving external seeds. Keep EX-182 thresholds and seed policies unchanged; no production/default/champion change without the established promotion process.

The next substantive route is M688 Search and would advance the substantive Search-family streak to 2 (M684-M687 are infrastructure-only). After M688, the next substantive hypothesis must use a different family. Do not reuse any M683-M687 roots or outcomes as a confirmatory match panel. Start with a new source/runner freeze and fresh Macondo seeds. At interruption, preserve all command logs, worker statuses, and hashes.

## Source and seed ledger

- `M-683_disposition.md/json`; local seeds 6830201-6830240 retired.
- `M-684_disposition.md/json`; local seeds 6840201-6840280 retired.
- `M-685_disposition.md/json`; local seeds 6850001-6850200 retired.
- `M-686_public_cohort.json`; complete reserved frames 6860001-6860250 and 6861001-6861250 retired after quota sample.
- `M-687_root_freeze.json`, `M-687_implementation_freeze.json`, `M-687_development_feasibility.json`, `M-687_development_gate.json`; heldout exact feasibility unopened.
- Next fresh Macondo seed remains 20296418.
