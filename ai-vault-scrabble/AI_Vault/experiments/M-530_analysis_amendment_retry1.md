# M530 analysis amendment: terminal-state attribute correction

The initial analyzer execution replayed the games and formed per-turn predictions, then aborted at its terminal-state check because it referenced `Game.game_over`; the repository's `Game` class exposes this field as `Game.over`. The exception occurred before any result JSON/Markdown was written or any aggregate calibration statistics were produced. No engine choice, seed, trace, posterior setting, prediction method, metric, bootstrap, or decision gate changed.

Retry 1 changes only that terminal attribute reference, adds the corrected analyzer source hash to `M-530_retry1_implementation_freeze.json`, and reruns the same fixed analysis over the same 20 immutable traces. This is an implementation repair, not a repeated evaluation or a new hypothesis. The initial freeze is preserved as the pre-run freeze; both the correction and the failure are retained.
