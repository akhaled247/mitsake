# M-431 results: preserve the best completed root action on timeout

## Disposition

The registered diagnostic prediction passed on the three frozen bag-empty train/validation positions. The incumbent treatment's exact continuation regret was 0, 5, and 0 points by state, compared with baseline regret 20, 9, and 0. Across nine repeated decisions, mean regret changed from 9.67 to 1.67 points (paired treatment-minus-baseline mean: -8.0). The first state improved by 20 points, the second by 4, and the third was unchanged.

All nine treatment calls returned legal actions. Each bounded solve remained incomplete at its 5.75s limit, and total decision times were 5,782–5,792ms, below the preregistered 6,250ms ceiling. The treatment selected the same action across repetitions within each position. The exact incumbent mechanism therefore changed decisions without increasing the configured compute budget. In the raw JSON, `fallback=true` is the legacy flag meaning the exact solve was incomplete; it does not indicate that the max-score fallback move was returned. The action-difference field is a comparison with the frozen baseline, not a direct root-incumbent counter.

## Limits and interpretation

This is a useful mechanism signal, not a playing-strength result. The cohort contains only three reused positions from two training games and one validation game; the nine calls are not nine independent samples. The result is descriptive and has no inferential confidence interval. Completed-root-action counts were not exposed by the solver, so that preregistered secondary diagnostic is unavailable. The exact continuation oracle was independently checked from the actual side to move, following M429's correction.

The candidate is now exposed as `exact_endgame_keep_completed_action` and remains opt-in. `SearchAgent` defaults it to false; no champion/default, EX-182, seed policy, or promotion status changed. The replay used the equivalent always-on candidate build before this post-replay opt-in wrapper was added; the selection logic and returned actions are unchanged. Focused Rust tests and Python exact/parity tests passed after wiring the candidate flag.

## Reproduction and artifacts

- Preregistration: `M-431_anytime_exact_endgame_incumbent_preregistration.md`
- Pre-replay freeze: `M-431_implementation_freeze.json` (records the executable build and source/trace hashes used for the replay)
- Raw paired observations: `M-431_anytime_exact_endgame_results.json`
- Post-replay opt-in/default-off source and test verification: `M-431_opt-in_gate_verification.json`
- Runner: `mitsake/scripts/m431_anytime_endgame_replay.py`
- Run from `mitsake` with `PYTHONPATH=.`: `.venv/Scripts/python.exe scripts/m431_anytime_endgame_replay.py`
- M417 test traces were not opened. No new game seeds were consumed.
