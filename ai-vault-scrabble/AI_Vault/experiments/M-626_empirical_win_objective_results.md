# M626 results: independent 100-pair empirical W/D/L objective replication

**Status:** completed; integrity passed; research gate inconclusive. **Primary family:** Evaluation / utility (family streak 1). **No production, default, champion, or official benchmark change.**

## Frozen comparison

M626 compared EX-182 spread-objective control A with the same search using `empirical_win_prob` for B, against Macondo v0.13.9 `SIMMING_BOT`. It used paired NWL23 seeds 20270573-20270672, 100 games per arm, Rust depth 2, a 1,200ms rollout cap, 12 candidates, 8 requested trials, and the preregistered 12-second helper context. M616 and M623 outcomes were not pooled.

## Primary endpoint

For each seed, `d = spread_B - spread_A`. The paired mean was **-8.46 points**. The two-sided paired t interval with df=99 was:

- **99% CI:** [-38.46, +21.54]
- 95% CI (secondary): [-31.13, +14.21]

The preregistered advancement gate (mean at least +8 and 99% lower endpoint above zero) failed. Since the 99% upper endpoint is above zero, this is **inconclusive**, not evidence that the objective can never help. The point estimate favors spread selection on this block.

## Secondary observations

| Arm | W-D-L | Mean spread | 95% spread CI | Full rollout trials | Cap hits | Panel seconds |
|---|---:|---:|---:|---:|---:|---:|
| A: spread | 79-0-21 | +90.49 | [71.54, 109.44] | 149,949 | 456 | 3,087.96 |
| B: empirical W/D/L | 73-0-27 | +82.03 | [60.45, 103.61] | 147,781 | 487 | 3,056.19 |

W/D/L and absolute intervals are descriptive secondary summaries. The arms used similar rollout work and had no detected court-field mismatch.

## Integrity and provenance

Both arms completed in 6,155.93 seconds combined, below the four-hour cap. Each had 100/100 scheduled games, exact paired seed coverage, zero truncated games, and terminal `playout` endings. Turn telemetry covered all 100 game indices and ended every game; no search-rack telemetry was present. Frozen input hashes and all panel, turn-stream, and log hashes passed. Both subprocesses returned successfully; the analyzer ran only after the complete two-arm manifest.

The source audit found that M616/M623 collection-script copies set a 24-second helper timeout even though their preregistrations specified 12 seconds. M626 followed its explicit 12-second preregistration and froze the timeout implementation; thus it is not an exact runtime reproduction of the earlier executed panels. This does not invalidate M626's within-block paired comparison.

## Reproduction

From `mitsake/`:

```powershell
& '.venv/Scripts/python.exe' scripts/m626_freeze_inputs.py
& '.venv/Scripts/python.exe' scripts/m626_collect_objective_panel.py
& '.venv/Scripts/python.exe' scripts/m626_analyze_objective_panel.py
```

Freeze SHA-256: `0617c72bce6d213c18586ea2bd977a8489d7baae371030c557e9a10f9272789e`.

The paired analysis JSON contains every seed-level difference and the collection manifest records artifact hashes. No candidate is promoted.
