# M787 disposition: panel diagnostics were read from the wrong report level

**Status:** stopped after the first control arm integrity failure; no valid paired cluster or strength inference.

M787 passed exact preflight and launched seed 20297446. The control arm completed both seat-swapped games (49 legal-turn telemetry rows, 24 covered Macondo helper calls) in 1,623.15 seconds. Its paired initial racks/bag were available for comparison. The panel report placed per-game-bank diagnostics under `search_diagnostics`, but the frozen cluster collector checked those fields at the report's top level. It therefore falsely reported missing diagnostics, missing 144,000ms initial allowance, overrun and missing trajectories. Inspection of the saved panel confirms the nested values are present: two game banks, 144,000ms initial total, 0ms bank overrun, and assigned-cap/trial trajectories. This is a collector field-path defect, not an engine clock failure.

The M787 cluster runner had already started the treatment arm before evaluating the completed control arm's integrity result. After detecting the failure, the active treatment process tree was stopped to honor the first-integrity-failure rule. Preserve the completed control panel and partial treatment logs as diagnostics only. Seed 20297446 is exposed; retire the entire 20297446-20297450 block. Do not retry, aggregate, or use the control spread as a comparative outcome.

M788 corrects `_arm_integrity` to read the registered telemetry from `panel["search_diagnostics"]`, and corrects resource analysis to use each game's `full_decision_wall_ms_by_decision` sum. The latter avoids treating end-to-end game wall (which includes Macondo time) as Mitsake thinking time. M788 keeps treatment, control, strength criteria, resource definitions, and 1,800s/arm, 3,700s/cluster, eight-hour limits unchanged, with fresh seeds 20297451-20297455. Its collector stops immediately after an arm fails integrity. No outcomes have informed strategy choices; champion/defaults remain unchanged.

Artifacts: `M-787_source_freeze.json`, preflight logs, `M-787_data/20297446/game_time_fixed/`, and partial `game_time_bank/`. No aggregate is permitted.
