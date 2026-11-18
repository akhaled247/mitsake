# M655 root-audit launcher correction

The first root-freeze audit stopped before validating or writing any root results because `generate_plays` is exported by `scrabble_engine.moves`, not a `scrabble_engine.movegen` module. Correct only that import, refresh the implementation freeze, then rerun the root audit. The already-collected root cohort is unchanged; this failure accessed no arm outcomes and consumes no replacement seeds.
