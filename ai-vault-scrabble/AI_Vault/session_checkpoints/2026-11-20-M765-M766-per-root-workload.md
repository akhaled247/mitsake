# M765-M766 per-root workload checkpoint

## Authority and route

The active project directive is `docs/plan/mitsake-integration-efficiency-mission.md`; the owner redirect supersedes the earlier open-ended research/QD loop and the research-diversity family rotation for this phase. The requested policy `docs/spec/RESEARCH-DIVERSITY-POLICY.md` is in context; its own current-owner override points to the same integration mission. Current task route is M767 move-generation shadow-bound screen in `AGENT_CURRENT.md`, `tasks/todo.md`, and `tasks/plan.md`.

## Verified implementation

Added opt-in `MITSAKE_SEARCH_TRACE_ROOT_WORK_NS=1` Rust telemetry for elapsed nanoseconds per completed root depth-2 evaluation. It is exposed through the native bridge, `SearchStats`, and decision budget records. Timing is an elapsed worker occupancy proxy; it includes scheduling/descheduling and is not CPU cycles. Tracing is off by default, arrays are empty when disabled, and only completed full evaluations receive samples.

Focused verification passed:

```powershell
cd C:\GitHub\scrabble\mitsake
.\.venv\Scripts\python.exe -m maturin develop --release
.\.venv\Scripts\python.exe -m pytest tests/test_depth2_rollout.py -k 'm765_root_work_trace or m759_fixed12_allocators_share_roots' -q
```

Result: release build passed with existing Rust warnings; three selected tests passed. No full suite was run. Production defaults and champion were not changed. Worktree had substantial preexisting M751-M764 edits; preserve them. No commits/pushes.

## M765 failure

M765's frozen collector crashed while averaging an empty per-root sample row before writing an artifact. This is a collector/instrumentation integrity failure, not evidence for or against the mechanism. Exact state boundary was not durable, so retire the full local diagnostic block 950000-950023; never rerun. See `experiments/M-765_disposition.md`.

## M766 result

New preregistration and source freeze used fresh local seeds 960000-960023. All 24 trajectories reached ply 20 and all raw engine calls were captured. The collector's ordered-vs-sorted visit check marked every cell invalid, despite raw schedule values matching the preregistered multiset. The complete original output is `experiments/M-766_collector_output.json`. `mitsake/scripts/m766_analyze.py` re-applies the frozen integrity rules without changing observations and writes canonical `M-766_measurements.json`.

Corrected integrity: 24/24 valid. Median within-state root-cost CV 0.166; median Pearson cost vs paired-minus-uniform visits -0.025 (positive in 10/24); estimated paired/uniform total task-work geometric ratio 0.990, paired estimate greater in 10/24; mean paired-minus-uniform estimate -4.81 million ns. Registered costly-survivor mechanism is unsupported; do not implement cost-aware allocation based on this evidence. Observed summed worker elapsed ratio 0.976, wall ratio 1.086 (paired slower in 18/24), process CPU ratio 1.307 (paired higher in 14/24, high variability). Worker elapsed did not explain wall/CPU overhead. No strength conclusion.

M766 preregistration, source freeze, measurements, correction, and disposition are under `ai-vault-scrabble/AI_Vault/experiments/`. Seeds 960000-960023 are retired. Next official Macondo panel seed remains 20297208.

## Next action: M767

M-346 already tested the shadow-bound path on development and held-out states; exact parity and node reduction passed, but wall-time gates failed. Do not rerun it unchanged. M767 should preregister an opt-in persistent worker pool for paired halving, motivated by the source-visible fresh thread-scope spawn/join in each elimination phase and M766 task-vs-wall discrepancy. Require identical schedules/actions and measure wall/process CPU on fresh same-position states. Keep defaults unchanged.

Relevant files: `mitsake/scrabble_native/src/movegen.rs` (`generate_plays_best_shadow_audit`, `generate_plays_best_audited`), `mitsake/scrabble_native/src/lib.rs` (`best_play_movegen_audit`), and `docs/plan/mitsake-integration-efficiency-gap-matrix.md`.
