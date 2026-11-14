# M581 results: cooperative deadline empty-root fallback

**Disposition:** mechanism demonstrated under the deliberately tight 1 ms native cap; no ordinary-play frequency or strength inference.

The eight held-out states excluded the M576/M580 set and had 903-7,942 legal root plays each. All eight control calls returned legal plays. Cooperative movegen interrupted in all eight treatment calls; in 3/8 it returned exchange despite thousands of legal plays being available. All returned exchanges were legal under the bag/rack rules. The other five treatment calls returned legal plays. No action values were analyzed.

This isolates a real fallback path: native interruption can leave no root play, and `SearchAgent.choose` then calls `_fallback_exchange` even though the reconstructed position has legal plays. The 1 ms cap is a diagnostic stress setting, far below the live 1,200 ms decision budget. The result does not establish occurrence under the live clock. See M581 JSON and implementation freeze.

Reproduction: `mitsake/.venv/Scripts/python.exe scripts/m581_cooperative_empty_root_fallback.py --output-json ../ai-vault-scrabble/AI_Vault/experiments/M-581_cooperative_empty_root_fallback.json` from `mitsake/`.

