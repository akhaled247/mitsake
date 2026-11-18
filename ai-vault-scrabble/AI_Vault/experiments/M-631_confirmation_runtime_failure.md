# M631 confirmation runtime failure

**Disposition:** incomplete implementation/runtime failure; no strength inference. Recorded 2026-11-14.

The confirmation freeze passed before launch, but its Python executable was the global Windows launcher rather than `mitsake/.venv/Scripts/python.exe`. That launcher imported the user-site `scrabble_native` package, whose extension lacked the required `last_depth2_root_movegen_ms` export. Arm A stopped on the first Mitsake search turn with `AttributeError`; the collector returned nonzero and did not launch Arm B. The paired analyzer was not run and no panel JSON was produced.

The failure is independently reproduced by importing the global interpreter's native package and checking for the required exports. The prescribed repository virtualenv was subsequently rebuilt with `maturin develop --release`; its extension exposes both `last_depth2_root_movegen_ms` and `last_depth2_cvar_diagnostics`. This repairs the local runtime for future work but does not repair or authorize rerunning M631.

## Integrity and preserved outputs

- Confirmation freeze: `M-631_confirmation_freeze.json`, SHA-256 `71bc9a18494649c4f1c0ba100f235abaa460b01efb63c25d9203cbad8f68fe06`.
- Incomplete collection manifest: `M-631_confirmation_collection_manifest.json`, SHA-256 `1f28fb2a556073ceff8ed85c65eabe714b90b7211d93d5e8af3019e17a451418`.
- Arm A log: `bench-external/M-631_confirmation_spread_20270793_10games.log`, 1,417 bytes, SHA-256 `8115fc78c1897ebf25f4d274e972f63f2b37121f3860b112119fc602f1ee595a`.
- Arm A turn stream: `bench-external/M-631_confirmation_spread_20270793_10games_turns.jsonl`, empty, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- Arm A panel JSON: absent. The traceback identifies the missing native export; no game outcome exists to analyze.
- The screen that authorized this block remains valid and descriptive only. Its data were not pooled with this incomplete confirmation.

The full conditional seed block **20270793-20270802 is retired** under the preregistered failure rule. Do not rerun, replace, pool, or infer from it. No default, champion, EX-182, or official rung changes. Next fresh seed is 20270803.

## Protocol lesson

The freeze recorded the wrong interpreter and checked the extension hash without asserting required API availability. Future collectors must run the repository virtualenv explicitly, freeze that executable, and preflight required extension exports before writing a collection manifest or starting an arm. Keep process-tree cleanup and output withholding.

## Reproduction of diagnosis

From the repository root, the formerly selected global interpreter reports the user-site extension without the two exports, while `mitsake/.venv/Scripts/python.exe` imports the rebuilt extension with both exports. Do not rerun the frozen M631 collector: its seed block is retired.
