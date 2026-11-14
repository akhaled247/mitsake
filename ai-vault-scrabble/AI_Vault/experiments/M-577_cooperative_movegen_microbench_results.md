# M577 results: cooperative movegen capped-work microbench

**Disposition:** registered mechanism falsified on the selected development states. Cooperative movegen does interrupt, but it yields fewer completed trials under the fixed cap. No strength or policy inference.

All 8 states and 40 paired decisions per condition completed. All 80 measured actions matched the legal root move set; there were zero 1,200 ms decision overruns, and maximum full-decision time was 997.997 ms. Cooperative movegen interrupted in all 8 states and all 40 treatment repetitions.

The registered work gain appeared in 0/8 states. Completed depth-2 trials fell by more than 10% in 7/8 states and improved by more than 10% in none. Median per-state trial count changed from 71.5 control to 56.0 treatment; median paired-state relative change was -21.8%. Median wall time was 16.1 ms lower with cooperative movegen, so the lower work was not caused by a longer call. The feature appears to terminate in-progress move generation near its cap, returning less evaluated work. The registered falsification criterion was met.

This rejects cooperative movegen as a general way to increase work completed per decision at this 1,200 ms/300 ms-reserve configuration. The cohort does not estimate playing strength or determine whether the feature prevents rare overruns like M575's. No production default changed.

Reproduction: `mitsake/.venv/Scripts/python.exe scripts/m577_cooperative_movegen_microbench.py --output-json ../ai-vault-scrabble/AI_Vault/experiments/M-577_cooperative_movegen_microbench.json` from `mitsake/`.

