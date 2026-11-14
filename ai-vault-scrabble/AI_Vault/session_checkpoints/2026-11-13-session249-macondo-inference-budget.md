# Session 249 checkpoint - Macondo source and inference-budget feasibility (2026-11-13)

## Authority and status

- Active objective remains NWL23 general strength under EX-182 promotion rules. Champion/default unchanged; rung 13 remains blocked.
- M530 seeds 20269678-20269697 were spent on calibration. Next fresh benchmark seed is 20269698; do not use it for feasibility diagnostics. M531-M533 used only the fixed M530-derived state and consumed no competitive seeds.
- Broad existing repository modifications predate this checkpoint; do not revert or clean them. No commit/push.

## Findings

- M530 tau6 calibration failed versus uniform: 0.39% worse, game-cluster CI crossed zero, 5/20 games favored tau6. Temperature-only recalibration closed. See M530 results and integrity audit; source-level helper rebuild provenance limitation is documented.
- M531 source audit: `SIMMING_INFER_BOT` exists but defaults to a 20s inference timeout created from Background context; the helper previously did not expose inference budget. `FAST_ML_BOT` failed ONNX API 29 vs runtime 1.17.1. `SIMMING_WITH_ML_EVAL_BOT` is not a simming type in pinned source. Strongest opponent is unresolved.
- M532 added optional inference budget/tau/iteration controls in isolated source and passed Go/parser/Python checks. All nine fixed-budget calls exceeded the registered 3s process-wall threshold in CGO-disabled build. No strength inference.
- M533 built the same isolated helper with CGO_ENABLED=1 using installed MSYS2 UCRT64 GCC and repeated the exact state/seed/settings. Budget 50/100/200 medians were 3.093/3.101/3.099s; all nine budget calls exceeded 3s, while repeat-agreement gates passed. This rejects CGO-disabled mode as the sole cause on this fixture. Freeze hash audit passed (10/10). The copied runner's raw cgo metadata is stale; correction is documented without altering raw observations.

## Artifacts

- M530: `ai-vault-scrabble/AI_Vault/experiments/M-530_*`
- M531: `.../M-531_macondo_bot_inventory_audit_results.md`, source audit and freeze
- M532: `.../M-532_macondo_inference_budget_probe_results.md`, prereg, isolated helper source/tests, runner, freeze/audit
- M533: `.../M-533_macondo_inference_budget_probe_results.md`, prereg, runner, freeze/audit/raw JSON
- External Macondo source: Go module cache `github.com/domino14/macondo@v0.13.9`, tag commit `8a2a24b89445e52162b37ff850e2c1f944fca797`.

## Exact continuation

1. Read current constraints/AGENT_CURRENT and M533 report.
2. Preregister M534 as a fixed-state instrumentation diagnostic. Add isolated helper output for elapsed time around `BestPlay`, whether the supplied move context was done on return, and available `BestPlayDetails`/inference count. Preserve helper defaults and raw M532/M533 files.
3. Freeze source/build/runtime/state; run only a small predeclared set of deterministic budgets on the same fixed diagnostic position. Separate subprocess total wall from internal BestPlay time. No strength inference.
4. If internal inference/decision work consumes the context, inspect pinned Macondo control flow and design a safe, separately tested global-deadline integration. Before any strength panel, establish phase tail safety and a fair, runnable strongest opponent configuration.
5. Update registry/hypotheses/decision log and retain negative results. Do not reserve fresh competitive seeds or change promotion gates until a bounded configuration is preregistered.

Exact prior checks: `mitsake/.venv/Scripts/python.exe -m py_compile mitsake/scripts/m532_macondo_inference_budget_probe.py`; from `mitsake/cmd/macondo-cgp-bot-v0.13.9-budgeted`, Go tests passed (`go test ./...`). CGO build: set `CGO_ENABLED=1`, `CC=C:\msys64\ucrt64\bin\gcc.exe`, prepend `C:\msys64\ucrt64\bin` to PATH, then `go build -o ../../../.tools/macondo-cgp-bot-v0.13.9-budgeted-cgo.exe .`.
