# M788 disposition: valid checks, incomplete panel at arm watchdog

**Status:** stopped at the first arm integrity failure; no paired cluster, no aggregate, no strength inference.

M788 passed the exact zero-game preflight. On the first fresh seed, 20297451, the corrected checker read bank telemetry from `search_diagnostics`. The fixed control arm reached the frozen 1,800-second outer watchdog with 41 legal-turn telemetry rows and 20 directly traced Macondo helper calls. Helper CPU totaled 1,664.547 seconds; every expected helper call had one valid process record, and no helper timed out. The two-game panel did not finish, so no panel report or complete cluster was produced. The corrected runner stopped immediately after this first arm failed and did not start the treatment arm.

This is an operational bound failure, not a strategy result. Retire all seeds 20297451-20297455 under the no-retry rule. Do not aggregate or treat partial scores as competitive evidence.

M789 keeps the same clock policies, opponent, strength criteria, resource metrics, corrected diagnostic parser and immediate arm-failure stop. It uses fresh seeds 20297456-20297460, a 2,700-second arm watchdog and 5,500-second cluster bound, retaining the eight-hour total. This prospective runtime limit follows the observed 20 covered helper calls/41 turns in 1,800 seconds; no strength data inform it. Mitsake decision wall is measured from per-game full decision timing arrays. Champion and production defaults remain unchanged.

Artifacts: `M-788_source_freeze.json`, `M-788_collection_progress.jsonl`, startup logs, and partial `M-788_data/20297451/game_time_fixed/`. No aggregate is permitted.
