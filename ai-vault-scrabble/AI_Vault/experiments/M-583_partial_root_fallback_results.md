# M583 results: root-specific interruption and complete-list fallback

**Disposition:** registered functional and timing screen passed. No strength inference.

The focused native movegen test passed, and the release extension rebuilt with the new diagnostic field. All eight frozen states completed in both arms at both budgets; all 32 measured actions were legal. Stress controls matched M581 exactly. At the 1 ms cap, cooperative root generation was interrupted in 8/8 states; every interrupted root was replaced by the complete Python legal list and selected the independently computed static-equity/score-union top.

At the 1,200 ms cap with a 300 ms reserve, root generation was interrupted in 0/8 treatment states, while aggregate movegen interruption occurred in 8/8. No root fallback fired from those reply-stage interruptions. Maximum live-budget decision time across arms was 1,046.640 ms, with no overrun.

This verifies that root-stage interruption is distinguished from later reply/response interruption, and that the opt-in fallback repairs incomplete root slates in the selected stress fixtures. The live-budget arm did not exercise root fallback and estimates no strength or overrun-prevention effect. Cooperative movegen and all new recovery behavior remain opt-in; EX-182/champion/defaults unchanged.

Reproduction: `mitsake/.venv/Scripts/python.exe scripts/m583_partial_root_fallback.py --output-json ../ai-vault-scrabble/AI_Vault/experiments/M-583_partial_root_fallback.json` from `mitsake/`. The native extension was rebuilt with `python -m maturin develop --release`.

