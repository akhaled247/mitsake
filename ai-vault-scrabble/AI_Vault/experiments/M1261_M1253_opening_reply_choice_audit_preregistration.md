# M1261: paired opening vs reply choice audit

Date: 2026-12-21

## Question and scope

M1253 showed 22/40 SearchAgent wins when it started and 13/40 when it replied, with initial Search rack, opponent rack and bag fingerprints matched within all 40 seat-swapped clusters. This prompted an exploratory question: does the first SearchAgent reply after a Macondo opening have more root-choice regret than the SearchAgent opening move on the same initial deal?

This is a retrospective mechanism audit on M1253 only. Results cannot establish a causal seat effect, general playing strength, or champion adoption. No engine defaults or official seeds are changed.

## Frozen positions and integrity

- Source: outcome-audited `M1253_panel.json` and `M1253_turns.jsonl`; verify their SHA-256 values.
- For each of 40 pairing keys, select the first completed SearchAgent decision in the game where SearchAgent starts and the first completed SearchAgent decision in the game where Macondo starts.
- Do not use win/loss outcomes for selection or analysis gating. Record the three initial deal fingerprints and require exact equality within every pair; mismatch stops the audit.
- Freeze all 40 start/reply position pairs before any reference evaluation.

## Reference analysis

- For each of 80 positions, generate the 12-root `equity_score_union` pool and include the played action if it falls outside that pool.
- Generate 64 public-consistent opponent racks. Use the first 32 common worlds to select the best pool root and the last 32 to estimate that root's paired value difference from the played action. Values use native depth-2 legacy evaluation.
- Use the same reference seed within each start/reply pair to couple random draws as far as the different unseen-tile distributions permit. Record the limitation; do not describe these as identical rack worlds.
- Primary descriptive estimand: reply-position minus opening-position held-out value delta, paired by initial deal. Report opening and reply means and 20,000 paired-cluster/world-bootstrap 95% intervals (seed `126103221`). Reference seed `126103121`.
- Report candidate support, actual-action inclusion, wall and CPU. Any pair fingerprint mismatch, illegal action, or incomplete reference work stops the audit.

This outcome-informed hypothesis test remains exploratory because the seat W/L pattern was observed in M1253. A positive result only identifies a next hypothesis for an outcome-blind development cohort; it is not a strength result.
