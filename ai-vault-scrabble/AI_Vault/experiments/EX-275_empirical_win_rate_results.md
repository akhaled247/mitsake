# EX-275 — direct empirical win-rate objective

**Disposition:** ambiguous exploration result; no promotion. **Date:** 2026-11-06.  
**Rung:** 13, `macondo-simming`. **Panel revision:** `24f491e0f00b1419b2217c6eb2da1fdd974bd466`; the working tree was dirty, so this revision does not contain the uncommitted EX-275 implementation.

## Hypothesis and outcome

EX-275 replaced the root selection criterion for depth-2 rollouts with the empirical win rate of the same completed rollout samples. A candidate's rate was `(wins + 0.5 * draws) / completed_trials`, where each trial outcome used the sign of `initial_spread + trial_value`; mean spread broke exact probability ties. The implementation did not draw additional samples and did not modify EX-223's conversion objective.

The paired 5-game screen showed treatment mean spread **−10.0** (95% CI **[−136.28, +116.28]**, score rate **0.40**) and control **−53.0** (95% CI **[−83.37, −22.63]**, score rate **0.00**). The paired treatment-minus-control mean was **+43.0** (95% paired t CI **[−95.36, +181.36]**). Treatment search time was 6,840.54 ms/decision versus 6,595.39 ms/decision for control, a 3.72% difference. The screen was not crushed and met its preregistered compute gate, so the confirm was run.

On the replacement 20-game confirm, treatment mean spread was **−5.70** (95% CI **[−58.98, +47.58]**, score rate **0.40**, 8–0–12 WDL). Control mean spread was **−35.35** (95% CI **[−89.80, +19.10]**, score rate **0.40**, 8–0–12 WDL). The paired treatment-minus-control mean was **+29.65** (95% paired t CI **[−25.21, +84.51]**). Both arm intervals include zero.

The confirm failed the matched-compute gate: treatment averaged **6,203.35 ms/decision**, control **5,497.10 ms/decision**, a **12.85%** treatment increase. Treatment had 139/234 cap-hit decisions (**0.594**) and control 128/241 (**0.531**). Because compute differed by more than the preregistered 5%, the paired contrast is exploratory only. Treatment itself was not crushed, but it did not clear the rung and does not justify changing the champion. Mean spread and CI are reported for both arms; the official promotion court remains frozen at EX-182.

The 5-game hasty guardrail was non-collapsing: mean spread **+53.20** (95% CI **[−49.49, +155.89]**, score rate **0.80**, 4–0–1 WDL). It is not strength evidence for rung 13.

## Forensics

- Paired screen spreads (treatment minus control) were **[+181, −39, +1, −69, +141]**. The positive mean is driven by two large wins and is not precise.
- In the confirm, treatment lost 12/20 games. From the live game logs, those losses averaged 2.67 opponent rack bingos per game versus 1.88 in treatment wins; control losses averaged 2.50 versus 2.12 in control wins. This is a descriptive association, not a causal estimate. Both arms still faced frequent early bingo exposure.
- The replacement confirm included severe single-game losses in both arms (treatment seed 20266061: −225; control seed 20266065: −323). Across paired seeds, outcomes often differed sharply, while some were identical. Both seats use timed search, so replay and panel trajectories are not reproducible enough to attribute every paired swing to this objective.
- Search time remained near or above the 6,000 ms target, and cap hits were common. The confirm's 12.85% compute mismatch prevents interpreting its +29.65 paired mean as a matched-budget gain.

### Replay audit

All replacement-confirm games and all screen/guardrail games completed in the replay runner. Turn totals were 478 for confirm control, 479 for confirm treatment, 120 for screen treatment, 122 for screen control, and 122 for the hasty guardrail. Replay outputs are in `experiments/traces/`.

Move comparisons keyed by `(seed, game_index, turn_index, player)` found substantial divergence between the timed panel and replay: confirm treatment differed on 159/226 common Mitsake decisions; confirm control on 152/228; screen treatment on 32/57; screen control on 46/57. These replays support timeline inspection but are not repeatable strength results. No seed block was reused for another panel.

## Exact panel commands

All ran from `mitsake/` with `SCRABBLE_ENGINE=rust`, `MACONDO_CGP_BOT_TIMEOUT_SIM=1200`, and `PYTHONUNBUFFERED=1`. The five commands differ only by opponent, seed, game count, objective, and output paths:

```powershell
..ai-vault-scrabble.venvScriptspython.exe scriptsex043_macondo_panel.py --experiment-id EX-275 --macondo-opponent macondo-simming --base-seed 20266024 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-objective empirical_win_prob --json-out ..ai-vault-scrabbleAI_Vaultexperimentsench-externalEX-275_empirical_screen_treatment_20266024_5games.json --overwrite --turn-jsonl-out ..ai-vault-scrabbleAI_Vaultexperiments	racesEX-275_empirical_screen_treatment_20266024_5games.jsonl
..ai-vault-scrabble.venvScriptspython.exe scriptsex043_macondo_panel.py --experiment-id EX-275 --macondo-opponent macondo-simming --base-seed 20266024 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-objective spread --json-out ..ai-vault-scrabbleAI_Vaultexperimentsench-externalEX-275_empirical_screen_control_20266024_5games.json --overwrite --turn-jsonl-out ..ai-vault-scrabbleAI_Vaultexperiments	racesEX-275_empirical_screen_control_20266024_5games.jsonl
..ai-vault-scrabble.venvScriptspython.exe scriptsex043_macondo_panel.py --experiment-id EX-275 --macondo-opponent macondo-simming --base-seed 20266054 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-objective empirical_win_prob --json-out ..ai-vault-scrabbleAI_Vaultexperimentsench-externalEX-275_empirical_confirm_treatment_retry_20266054_20games.json --overwrite --turn-jsonl-out ..ai-vault-scrabbleAI_Vaultexperiments	racesEX-275_empirical_confirm_treatment_retry_20266054_20games.jsonl
..ai-vault-scrabble.venvScriptspython.exe scriptsex043_macondo_panel.py --experiment-id EX-275 --macondo-opponent macondo-simming --base-seed 20266054 --games 20 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-objective spread --json-out ..ai-vault-scrabbleAI_Vaultexperimentsench-externalEX-275_empirical_confirm_control_retry_20266054_20games.json --overwrite --turn-jsonl-out ..ai-vault-scrabbleAI_Vaultexperiments	racesEX-275_empirical_confirm_control_retry_20266054_20games.jsonl
..ai-vault-scrabble.venvScriptspython.exe scriptsex043_macondo_panel.py --experiment-id EX-275 --macondo-opponent macondo-hasty-cgp --base-seed 20266074 --games 5 --search-rollout-depth 2 --search-rollout-depth-ms-cap 6000 --search-candidates 12 --search-trials 64 --search-candidate-pool equity_score_union --search-depth2-objective empirical_win_prob --json-out ..ai-vault-scrabbleAI_Vaultexperimentsench-externalEX-275_hasty_guardrail_20266074_5games.json --overwrite --turn-jsonl-out ..ai-vault-scrabbleAI_Vaultexperiments	racesEX-275_hasty_guardrail_20266074_5games.jsonl
```

The first attempted confirm block `20266029`–`20266048` was retired by the preregistration amendment after the panel process disappeared; guardrail `20266049`–`20266053` was retired. All registrations and amendments are in `docs/plan/benchmark-seeds.md` and the preregistration.

## Checks, provenance, and decision

Focused Rust tests passed (2 empirical-win-rate tests), focused Python tests passed (6 objective/configuration tests), and `maturin develop --release` completed after the final Rust change. The tree remained dirty throughout; panel JSON records HEAD `24f491e`, not the uncommitted code. EX-223's win-probability conversion parameters were unchanged.

This mechanism is adapted from Macondo's documented win-probability move selection and Go Monte Carlo win-rate root selection (Research Index R-48). No GPL source code or data tables were copied. The exact objective and tie handling are implemented independently in Mitsake.

**Decision:** keep `empirical_win_prob` optional and default-off. EX-275 is ambiguous, and its confirm treatment/control compute mismatch invalidates a matched-compute strength claim. Do not advance rung 13. Next, survey and preregister a distinct mechanism under the post-EX-239 exploration policy; keep EX-182 as the only promotion court.
