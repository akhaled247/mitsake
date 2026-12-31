# M1486: zero-shot M1373 WDL validation on audited M1476 Macondo games

**Status: preregistered before execution; retrospective validation diagnostic;
no official seeds or engine changes.**

## Question and evidence

T10 lists compact learned static evaluators as a high-upside external
direction. Mitsake's frozen M1373 candidate passed held-out self-play WDL
validation (mean logloss 0.4807) but failed downstream action transfer
(M1379/M1424/M1425/M1426). This diagnostic tests whether the frozen M1373
candidate transfers zero-shot to independent Macondo v1.0.8 public states from
the audited M1476 control arm (200 games).

## Frozen model and state construction

- Frozen model: `ai-vault-scrabble/AI_Vault/experiments/M1373_models/candidate.pt`
  (`OutcomeSpatialValueNet`, hash verified against `M1373_models/fit.json` and
  the previously recorded M1379 hash). No retraining or weight changes.
- State rows: all Search decisions in `M1476_main_control_turns.jsonl` with a
  subsequent Search decision in the same game (so the Search player's post-
  action, post-refill rack is exactly the next Search decision's public rack;
  no hidden opponent data is read). For each such row use the actor's
  post-action board (`board_after`), post-action scores (`scores_after`),
  post-action bag count, next-Search-turn rack, owner map reconstructed from
  observable board transitions, and move kind. Labels are final `outcome_a`
  from the audited control panel (Search perspective: loss/draw/win ->
  0/1/2), used only for evaluation. Skip rows without a subsequent Search
  decision; report inclusion counts and all schema/identity assertions.
- All feature construction mirrors `training/m1243_spatial_value.py` and
  `training/m1373_spatial_outcome.py`; no model-feature changes.

## Metrics and gate

Report mean WDL logloss, accuracy, Brier score (sum of squared probability
error against one-hot outcome), class distribution, nested logloss/Brier by
game cluster, and baseline constant-prior logloss/Brier computed from the
evaluated label distribution. Gate for considering this frozen model as an
evaluator component: mean WDL logloss <0.60, accuracy >0.65, and mean Brier
<0.22 on the eligible rows. Otherwise record that the frozen M1373 model does
not transfer zero-shot to this Macondo cohort; no retraining, default change,
engine edit, official seed reservation, or strength claim follows.
