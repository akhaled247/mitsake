---
name: engine-performance
description: >-
  Internal heuristic keep/revert pre-screen and descriptive root harness.
  Use for paired_engine_benchmark.py, benchmarks/benchmark.py, Moves/Sec,
  heuristic score_rate, native-only zip diffs, and AGENTS.md seed lifecycle
  for those runners. Do not use as Win Rate vs Macondo or to change champion
  defaults.
---

# Engine performance (heuristic pre-screen)

Keep/revert performance cycles exist so a native change does not silently regress legal-play throughput or heuristic score-rate. They are **not** the leadership court. A paired frozen-heuristic KEEP does **not** claim Macondo strength and does **not** promote `CHAMPION_REGISTRY` defaults.

Use these runners only when `TASK.md` / `AGENT_CURRENT.md` ask a keep/revert or descriptive heuristic question. Frozen-position diagnostics use `search-diagnostics` instead. Do not reserve **20299175** unless a separate prereg names it.

## Runners

| Script | Role |
| --- | --- |
| `benchmarks/paired_engine_benchmark.py` | Required keep/revert court: two pinned zips, same fresh seed block, isolated subprocesses, `n >= 40` |
| `benchmarks/benchmark.py` | Single-bundle descriptive Moves/Sec + `score_rate` vs **frozen heuristic**. Insufficient for keep/revert |

From repo root (scripts reinvoke `mitsake/.venv`):

```text
python benchmarks/paired_engine_benchmark.py --baseline-bundle <zip> --candidate-bundle <zip> --base-seed <seed> --games <n>
python benchmarks/benchmark.py --base-seed <seed> --games <n>
python benchmarks/paired_engine_benchmark.py --validate-only --baseline-bundle <zip> --candidate-bundle <zip> --base-seed <seed> --games <n>
```

`--validate-only` does not mutate the registry. `--overwrite` never reuses consumed / invoked-retired / retired seeds.

## Seed lifecycle (`docs/plan/benchmark-seeds.md` § Root AGENTS.md harness)

1. Add the exact `base_seed` / `games>=40` row as `RESERVED_NOT_INVOKED` **before** any match.
2. Runner sets the row `INVOKED_RETIRED` before the first arm; `CONSUMED` only after **both** arms and the summary JSON succeed. Failed arms stay `INVOKED_RETIRED` (never rolled back).
3. Both arms share one block (same game seeds and starter schedule).
4. Native-only zips: members/hashes identical except the declared `.pyd`/`.so`. Python engine files must not differ.
5. Do not hand-edit a row back to `RESERVED_NOT_INVOKED`. Do not name the next unused seed as a pointer inside the lifecycle table (TASK/checkpoint only).

Never reuse P0 `20261601–20261640`, M952 `20298111–20298150`, M956 `20298271–20298310`, `20298311–20299094` table rows, `20298935–20298974` (`INVOKED_RETIRED`), or TASK-named M-958 `20299095–20299134` / M-959 `20299135–20299174` (`RETIRED_STOP`).

## Decision rule (AGENTS.md keep/revert)

After the route-required correctness checks in `CONSTRAINTS.md` (full suite or disclosed baseline-failure exception): KEEP if legal-play `Moves/Sec` **or** paired heuristic score-rate/spread improved **without regressing the other**. Missing metric ≠ improvement. CI that includes the no-gain side fails a “confirmed gain” gate. Do not shrink `n>=40` or CI bars.

Do **not** emit Win Rate vs Macondo from these screens. First recorded 4-game root (`20298311–20298314`, Moves/Sec **243327.23**, `score_rate` 0.5) is **preliminary only**, not keep/revert court. Freeze zip `BENCH-root-harness-20298311-engine-snapshot.zip` is a correctness-gate snapshot; **baseline match identity unproven**.

Follow root `AGENTS.md`: commit only after the relevant fully verified gate and stage explicit cycle-owned files; never `git reset --hard`, `git clean`, amend, or `git add -A`; failure uses scoped revert. No NASPA; no NWL23 cloud transfer.

External strength: `engine-strength` / `match-experiment`. Defaults: `champion-promotion`.
