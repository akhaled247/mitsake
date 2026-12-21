# M-1001 — depth-2 imm_backup local screen closeout

**Status:** **GATES_FAILED / NO ADVANCE.** Not Macondo strength; champion defaults unchanged.

## Hypothesis

Depth-2 `depth2_objective=imm_backup` (EX-256 court) changes root actions vs `spread` on fresh greedy midbag fixtures motivated by M-995/M-996 costly-play telemetry, without unacceptable wall cost.

## Evidence

- Prereg: `M-1001_depth2_imm_backup_local_screen_preregistration.md`
- Profile: `M-1001_profile.json` / `M-1001_profile.md`
- Runner: `mitsake/scripts/m1001_depth2_imm_backup_local_screen.py --execute` (~747 s host wall)

## Metrics (n=12 positions)

| Gate | Result |
| --- | --- |
| Repeatable actions | **pass** |
| `imm_backup_active` ≥ 6/12 | **12/12 pass** |
| Action change ≥ 3/12 | **2/12 fail** |
| Wall geomean ratio ≤ 1.35 | **1.2802 pass** |
| Worst wall ratio ≤ 2.0 | **2.5019 fail** |
| All moves legal | **pass** |

## Disposition

No new Mitsake implementation (machinery pre-existed). Do **not** retune on fixture seeds **100110007–100110117**. Macondo `score_exch` / 10 s blocks remain integrity-stopped (M-1000).

## Next action

Select a **distinct** source-backed mechanism from the integration-efficiency gap matrix with a new preregistered seedless or frozen-position route (e.g. inner-eval or rack-model change other than imm_backup/`score_exch` Macondo retry). Optional: enrich costly-position reconstruction (M-995-style) with **new** turn JSONL on a future exploratory Macondo-smoke protocol once context-deadline integrity is independently fixed.