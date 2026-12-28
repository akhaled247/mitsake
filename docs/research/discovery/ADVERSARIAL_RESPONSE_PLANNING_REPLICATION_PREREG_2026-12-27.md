# Adversarial bagless response planning: larger fresh-local replication (predeclared)

**Status:** exploration/development replication protocol, fixed before outcome
inspection; no official seeds, default change, or strength claim.

## Question

The 20-cluster bag-empty-only adversarial response-planning panel gave paired
ΔMP +0.075 `[-0.025,+0.175]` and Δspread +11.625 `[-13.175,+34.675]` with zero
clock overruns. Does the same mechanism produce a clearly positive paired MP
interval on a larger independent fresh-local Macondo cohort?

## Fixed protocol

- Candidate: bag-empty-only adversarial response planning, same committed
  engine configuration:
  `--search-terminal-rollout-eval --search-terminal-rollout-max-bag 0
  --search-terminal-rollout-bagless-min-tiles 7
  --search-terminal-rollout-bagless-max-tiles 14
  --search-terminal-rollout-bagless-candidates 6
  --search-terminal-rollout-bagless-opponent-replies 3
  --search-terminal-rollout-bagless-opponent-reply-aggregate min`.
  Normal champion search handles all other decisions; bag 1–6 rollout disabled.
- Control: champion `SearchAgent` configuration.
- Opponent/protocol: pinned Macondo Zig v1.0.8 + NWL23 `macondo-zig-auto`
  with `macondo-tf` movetime 2,000 ms; 2,000 ms Search deadline, 20 ms reserve,
  seat-swap pairs, preserved racks, two panel workers, 10-cluster batches each
  under the 600 s command timeout.
- Fresh local clusters: `60` clusters, seeds `951000001–951000060`, split into
  six 10-cluster batches (`951000001–10`, `...11–20`, ..., `...51–60`).
  These seeds were not used in any earlier discovery artifact.
- Analysis: paired cluster MP and spread differences (candidate minus control),
  20,000-resample cluster bootstrap 95% CI, aggregate operational metrics
  (activation decisions/worlds, fallbacks, deadline overruns, search time).
- Advancement criterion for considering any later confirmation route:
  **95% bootstrap CI lower bound > 0 for paired ΔMP** on the pooled
  60-cluster fresh-local cohort, with zero decision-deadline overruns. Secondary
  descriptive endpoints: Δspread CI, activation, clock overhead. No criterion
  changes after outcomes; no official seed block is reserved or consumed here.

## Artifacts

- Six batch output directories under
  `C:/Users/abdul/AppData/Local/Temp/opencode/adversarial_response_repl_b{1..6}_10/`
- Combined summary JSON and disposition record to be written after all batches.
