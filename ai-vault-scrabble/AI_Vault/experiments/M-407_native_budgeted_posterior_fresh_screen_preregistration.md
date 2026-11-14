# M-407 preregistration: native-budgeted posterior fresh screen

## Hypothesis and scope

M-406 passed the registered compute-feasibility tests on five development transitions: complete 64-particle posterior updates on ordinary states stayed within 9ms of the unbounded path, while the pathological state stopped and fell back within 643ms. **H1:** the new single-native-call deadline-aware posterior can pass the frozen whole-decision compute and non-crushing gates against NWL23 Macondo `SIMMING_BOT` on a fresh paired cohort.

This is a five-game exploratory strength screen only. It cannot clear the Macondo ladder rung, promote a champion, or change defaults/EX-182.

## Arms and settings

- **Control:** `opponent_rack_model="uniform"`.
- **Treatment:** `opponent_rack_model="observed_play_softmax_native_budgeted_posterior"`, 64 public-consistent particles, normalized all-legal-action softmax, tau=3, one native call with a 500ms posterior budget checked between rack evaluations. If incomplete, discard all partial likelihoods and fall back to uniform.
- Both arms: NWL23, Macondo v0.13.8 `macondo-simming` / `SIMMING_BOT` / `cgp_bot`, 6,000ms end-to-end decision deadline with 250ms reserve, depth 2, 12 `equity_score_union` candidates, 48 trials, spread objective, max-score reply, legacy utility and transition, exact endgame threshold 6, uniform depth-2 allocation. All other EX-279/M-402 settings unchanged.
- No source/parameter changes, no changes to thresholds, timeout, opponent, lexicon or compute budget after outcomes are observed.

## Fresh cohort and execution

Use paired fresh base seeds **20267130–20267134**, five games per arm, same seed and alternating starting seat schedule. Run serially: control panel first, then treatment. These seeds are the current authorized next block. Do not recycle any retired seeds. No conditional follow-up is included in M-407; any next screen/confirm requires its own preregistration after the frozen gates are evaluated.

Freeze panel commands/configuration, Mitsake source, native release extension, lexicon, Macondo and CGP helper hashes before the first game. Use `mitsake/.venv`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, `PYTHONUNBUFFERED=1`, and a two-hour cap per panel. Preserve each raw panel JSON and public turn trace. Include acting Mitsake racks only on its own turns for M-310 unseen-tile verification; never export Macondo hidden racks. No retries or game replacements.

Run M-310 independently on both arms. Require five valid games per arm, zero truncations, exclusions and privacy violations, correct opponent/version and all unseen checks passing. If collection/audit integrity fails, stop and classify the screen invalid; do not compute strength advancement or replace games.

## Frozen endpoints and advancement gates

Report paired treatment-minus-control spread by seed and mean with game-level interval, score rate/W-D-L, full Mitsake decision time including posterior work, cap-hit fraction, completed/fallback trials, posterior updates/ESS/fallbacks, deadline overruns, Macondo time, wall time and both M-310 reports.

The screen passes eligibility only if both panels and audits pass, all five games complete without truncation, treatment mean spread is **greater than -40**, treatment score rate is **greater than 0.15**, and weighted mean complete-decision compute differs by **no more than +/-5%**. These are copied unchanged from M-402. Any failed condition is a no-go; retire this five-seed block. A passing result permits a separately preregistered independent confirmation only; it does not itself establish strength or promote.

The paired 95% interval is reported as uncertainty, not an added after-the-fact gate. Do not substitute the 5-game outcome for a general-strength claim. Preserve champion, production default and EX-182 court.

## Contamination and provenance

M-403 through M-406 reused the M-402 control trace for mechanism/compute diagnostics only. No panel outcome, Macondo hidden rack, or development-state strength estimate is used in M-407. Fresh seed block 20267130–20267134 was not used in those diagnostics. Macondo is the same v0.13.8 build/configuration as M-402; no Macondo code is copied. External transfer and Macondo version notes remain in `M-402_paradigm_shift_notes.md`.

## Frozen commands

Run from `mitsake/` with the current `.tools/macondo-v0.13.8` directory:

```powershell
.\.venv\Scripts\python.exe scripts\ex043_macondo_panel.py --base-seed 20267130 --games 5 --macondo-dir ..\.tools\macondo-v0.13.8 --json-out ..\ai-vault-scrabble\AI_Vault\experiments\bench-external\M-407_control_20267130_5games.json --turn-jsonl-out ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-407_control_20267130.jsonl --include-search-rack-in-turns --experiment-id M-407-control-screen --macondo-opponent macondo-simming --lexicon ..\mitsake\lexicons\nwl23.txt --search-trials 48 --search-candidates 12 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-total-decision-deadline-ms 6000 --search-decision-deadline-reserve-ms 250 --search-exact-endgame-tile-threshold 6 --search-depth2-objective spread --search-depth2-transition legacy --search-depth2-rack-sampling uniform --search-clock-policy flat --search-depth2-allocator uniform --search-opponent-rack-model uniform --search-reply-eval max_score --search-rollout-utility legacy --search-candidate-pool equity_score_union
```

The treatment command is identical except output names include `M-407_treatment`, experiment ID is `M-407-treatment-screen`, and `--search-opponent-rack-model observed_play_softmax_native_budgeted_posterior`. Store exact command text, environment limits, source/input hashes and M-310 outputs in the M-407 analysis manifest.


## Precollection command-path correction

The initial control invocation did not launch because the frozen command referenced the parent directory for the virtual environment. No panel process started and no seed/game was consumed. Before collection, correct the command to use `.\\.venv\\Scripts\\python.exe` from the documented `mitsake/` working directory. All panel settings, outputs, seeds and gates are unchanged.
