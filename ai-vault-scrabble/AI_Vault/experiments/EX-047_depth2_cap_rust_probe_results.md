# EX-047 — Runtime probe results (rust)

## Disposition

**STOP_AT_RUNTIME_GATE** — prefix and main **not run**. **NO_ADOPT**.

| Field | Value |
| --- | --- |
| Artifact | `EX-047_depth2_cap_rust_probe_20261801_4games.json` |
| Control wall (4 games) | 66.2 s (artifact) |
| Treatment wall (4 games) | 79.8 s (artifact) |
| Point estimate ×10 | **1435.3 s** |
| Conservative estimate | **2089.3 s** (CV **0.456**) |
| Ceiling | 1200 s |
| Paired Δspread (timing sample only) | **−18.25** |

Lower cap reduced treatment wall vs EX-045 but paired study still exceeds SC-RUN; depth-2 @ 1200 ms also **underperformed** depth-1 control on probe spreads.
