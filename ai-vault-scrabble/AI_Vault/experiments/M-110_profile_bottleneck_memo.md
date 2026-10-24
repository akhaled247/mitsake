# M-110 — EX-182-class court bottleneck memo

**Session:** S-ENGINE-CORE-V2 / M-110 (2026-10-23)  
**Git:** `4a22c28` (dirty tree)  
**Frozen court:** rust, depth-2, ms cap **1200**, k=**12**, trials=**8**, `equity_score_union`, `max_score` reply, `legacy` utility.

## Commands (evidence)

```text
cd ai-vault-scrabble
$env:SCRABBLE_ENGINE='rust'
.\.venv\Scripts\python.exe scripts/profile_union_court_cap_hits.py
# → AI_Vault/experiments/M-110_profile_union_cap_hits_stdout.json

.\.venv\Scripts\python.exe scripts/profile_search_three_positions.py ^
  --rollout-depth 2 --rollout-depth-ms-cap 1200 --candidates 12 --trials 8 ^
  --search-candidate-pool equity_score_union ^
  --json-out AI_Vault/experiments/M-110_profile_three_positions_ex182.json --overwrite
```

**Panel reference (no re-run):** `bench-external/EX-182_nwl23_rust_union_cand12_confirm_20263411_10games.json` — `search_diagnostics.mean_search_ms_per_decision` **1032.3**; `total_wall_seconds` **2017.9**; `search_rollout_elapsed_ms_total` **119748** (~**5.9%** of panel wall).

## Binding bottleneck (declared)

| Context | Binding limiter | Evidence |
| --- | --- | --- |
| **In-process search** (self-play / fixtures) | **Rollout under ms cap** (depth-2 trials + cap-hit fallback) | Self-play 24 decisions: **depth2_cap_hit_fraction 0.7083** (17/24); rust path on all decisions. Fixtures: 2/3 one-shot cap-hit; opening `rollout_elapsed_ms` **2799** with cap hit vs cap **1200**. |
| **Root movegen** | **Secondary** (material on opening, not panel wall) | `opening_seed7`: `root_gen_seconds` **1.74** / `wall_seconds` **3.17** (~55%). `after_one_greedy_opening`: gen **1.31** / wall **1.34** before depth-2 attribution overlap. |
| **External Macondo panels** | **Macondo / CGP subprocess wall** | EX-182 10g: search rollout **~120 s** vs total bench wall **~2018 s**; per-game `wall_seconds` **57–136** vs ~**10–11** search decisions/game. |
| **Cap-hit** | **Mechanism of rollout binding**, not a separate subsystem | High cap-hit rate drives `depth2_trials_fallback_depth1` (e.g. opening fixture **84** fallbacks, **92** full trials). |

**Single label for M-111 / M-112:** optimize **depth-2 rollout efficiency and cap utilization** first; treat **Macondo wall** as the binding limiter for **bench throughput** (parallelism / protocol), not for move-quality search budget. **GADDAG** is only justified if profiling shows **root gen** dominates *rollout-inclusive* decision time on representative midgame positions (D-003/D-008) — current EX-182 fixtures show rollout/cap-hit dominates self-play.

## Implications

- **Throughput slice A (M-112):** prefer Rust depth-2 trial scheduling, candidate pruning, or ms-cap-aware early exit — not panel JSON churn.
- **M-115 panels:** expect long wall clocks regardless of small engine wins until Macondo-side cost is addressed.
- **No champion default changes** (this session).

## Artifacts

| File | Role |
| --- | --- |
| `M-110_profile_union_cap_hits_stdout.json` | Cap-hit + self-play |
| `M-110_profile_three_positions_ex182.json` | Gen vs wall split on 3 fixtures |
