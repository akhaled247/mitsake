# M671 disposition: panel launch protocol failure

**Date:** 2026-11-16  
**Status:** `INVALID_PANEL_LAUNCH_PROTOCOL_FAILURE`

## Observed event

The one-shot screen runner started and created its run manifest, then invoked the registered `ex043_macondo_panel.py` with `--search-engine rust`. The current panel CLI does not define that option and exited with argparse return code 2 before any game started. The control console is preserved at `M-671_screen_control_console.log` (SHA-256 `f6813a23fc7c58a71c4d3c4420591d43daed77e161ddaf092e528db97ac3c0ee`); run manifest is `M-671_screen_run_manifest.json`. It records control return code 2, 0.326 seconds, and `completed=false`. No control panel JSON, turns, treatment invocation, or game outcomes were produced.

The analyzer was invoked after that failed launch but could not load the absent control panel JSON and exited with `FileNotFoundError`. No score or game labels existed to inspect. Do not treat this analyzer exception as an experiment result. Source freeze verification itself passed before launch. The mismatch is an implementation/protocol integration defect: the runner supplied an unsupported CLI flag even though it had already set `SCRABBLE_ENGINE=rust` in the child environment, which is how the engine selects its backend.

## Disposition and seed policy

M671 provides no evidence for or against E4+S8 playing strength, candidate support, runtime, or adoption. Under the preregistered one-attempt/no-reuse rule, retire screen seeds **20296128-20296132** after the launch attempt. Retire conditional confirmation seeds **20296133-20296152** unused; the screen integrity/activation gate never passed. Next fresh external seed is **20296153**. Preserve all failed-launch artifacts; do not rerun or modify the frozen M671 runner, analyzer, freeze, or seed allocation.

No held-out cohort was opened and no benchmark thresholds or candidate settings changed. Champion/default/EX-182 remain unchanged. M671 is an infrastructure/protocol failure and does not advance the substantive-family streak; Search/endgame remains the last completed substantive family (streak 1).

## Corrective continuation authorization

The same-family protocol-repair exception in `docs/spec/RESEARCH-DIVERSITY-POLICY.md` is invoked before implementation of the corrective continuation: the frozen hypothesis and all statistical/futility criteria remain identical; only the unsupported runner argument is removed; no M671 outcomes were observed; and the entire original seed reservation is retired. A new experiment ID and wholly fresh seed blocks are required. The correction is limited to an executable command smoke, a new source/runtime freeze, and a single fresh panel attempt. The rationale is that the high-value champion-relative question remains wholly untested, while choosing a different playing mechanism would not repair or answer it. See M672 preregistration for exact conditions and limits.
