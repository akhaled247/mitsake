# M1331 protocol amendment 01 — runner flag mapping

The panel runner exposes the registered `skip_sole_feasible_guard` SearchAgent option as `--search-skip-sole-feasible-guard`. It also writes the historical audit field `search_skip_sole_feasible_guarded_rollout` with the same boolean solely for compatibility with the already-reviewed M1322 blind audit. No behavior, arm, seed, clock, or analysis criterion changes.
