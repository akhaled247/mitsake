# M1088 official-table MAGPIE panel closeout

**Integrity pass; exploratory strength evidence only.** All 40 preregistered seat-swapped clusters completed on seeds **20301721–20301760** (80/80 games). Per-game replay and search-provenance audits passed; all 2,054 completed turns have matching durable decision-start public views. Hidden-state fields: zero. Clock forfeits: zero. M1038 remains held.

## Startup and clock reliability

All **80/80** MAGPIE processes reached version `0.2.0` on the first startup attempt. Startup duration averaged **79.637 ms** (p95 **90.158 ms**, max **100.770 ms**); each game has durable attempt-started and ready events, separately logged as setup. No startup retries or live-search retries occurred. The actual no-game startup preflight also exited cleanly (exit code 0); deterministic tests cover delayed readiness, retry only after confirmed process exit, refusal to retry without exit proof, a two-attempt maximum, and no restart after live-search timeout.

The champion completed **1,016** decisions. It had zero exact fallbacks, interrupted root generations, depth-2 cap hits, or deadline overruns above 1 ms; its maximum decision wall was **10,049.876 ms**. There were 27 completed champion exact solves. All side clocks remained below the 60 s per-game allowance; the maximum completed side clock was **17,667.868 ms**. No MAGPIE command timed out. The earlier M1087 stop occurred during a live `simulate` command and is not pooled; M1088 did not retry any live search.

## Frozen panel results

MAGPIE scored **20 wins, 0 draws, 60 losses**: match-point rate **0.250**, paired cluster-bootstrap 95% CI **[0.1625, 0.3500]**; delta from 0.5 **−0.250**, CI **[−0.3375, −0.1500]**. Mean signed spread was **−83.325** from MAGPIE's perspective, CI **[−103.35, −62.2375]**. This is evidence against this pinned MAGPIE build/config on this host; the official table's CSW24 training versus NWL23 play remains a domain limitation. It does not promote or change champion defaults.

Charged choose-wall totals were MAGPIE **764.121 s** and Mitsake **107.850 s** across 80 games, under equal 60 s per-side caps. MAGPIE provenance: 895 native-unseen Monte Carlo turns and 143 finished exact turns; no fallback modes.

Artifacts: `M1088_magpie_summary.json`, `M1088_magpie_progress.jsonl`, `M1088_magpie_cluster_progress.jsonl`, `M1088_magpie_startup_preflight_final.json`, and `M1088_magpie_official_table_panel_preregistration.md`.
