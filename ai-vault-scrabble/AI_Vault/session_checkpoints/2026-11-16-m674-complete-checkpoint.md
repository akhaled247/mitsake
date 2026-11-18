# M674 complete checkpoint / M675 continuation

## Verified M674 state

- M674 complete, **EVIDENCE AGAINST the registered adaptive racing rule**. Heldout treatment-minus-control worst-case regret +0.5296028632; 95% stratified source-game bootstrap CI [+0.0565304686,+1.1372138027], 10,000 replicates, seed 13313746048718448713; 5/15 selector choices differed. All profile means were harmful to treatment: HASTY +0.489313, SIMMING +0.794406, ELITE +0.305089.
- Development mean -0.330277, 95% CI [-1.19618,+0.38060], descriptive; three selector disagreements.
- Integrity and exact call accounting passed. Each stage used 17,280 control, 17,280 treatment, and 138,240 reference calls. Total evaluation 4,128.407 seconds under 10,800 seconds.
- Implementation freeze SHA `e4009ef2c068d2eb1b7926e79207f63ad9b0dfcfadfb0eac56ad1ab64c162920`; cohort freeze SHA `1a6228842d01b6f43f48b2f86ae0b2d14e679556172af937a328da18b78355f1`; cohort SHA `805babb395b1321ad1649baa535f47a8bd1bf2d3d45dd653ace5771aaf1f43d2`.
- Retire seeds 20296208-20296237; next fresh seed 20296238. No full competitive-strength result, champion/default/EX-182 change, or promotion. No M674 retune or cohort reuse.
- Family: Compute allocation streak 1. Next Search structure streak 1, selected from a fresh three-family slate.

## M675 selected question

Can exact observation-consistent search on a tiny reachable NWL23 state with a nonempty unseen bag produce a different decision/value from clairvoyant determinization, under independent exact verification? A gap would be a concrete strategy-fusion counterexample for this tested search decomposition. A null result only covers the fixture. Prior M618 found no fusion on its tested empty-bag path; M670's broader exact-oracle overlap was infeasible.

## Next steps

1. Inspect legal state constructors, tile accounting, hidden-rack determinization, and exact search interfaces. Build the smallest reachable nonempty-bag public state with at least two hidden-rack worlds and a shared public decision history.
2. Before implementation, write down observability constraints, chance ordering, terminal/spread utility, action legality per world, and exact enumeration bounds. Independently verify the full finite game tree by a second implementation or disjoint oracle path.
3. Preregister M675 with a hard work/memory cap and feasibility stop; do not reserve Macondo seeds unless the question truly requires a sampled competitive stage. Do not access/reuse M673/M674 heldout utilities.
4. If a fixture is feasible, freeze it and compare clairvoyant and observation-consistent policies exactly. If infeasible, archive a feasibility result and use the information to reduce the state; no claim that the hypothesis is falsified.

## Key artifacts

- `experiments/M-674_disposition.md`
- `experiments/M-674_post_disposition_three_family_slate.md`
- `experiments/M-674_heldout_analysis.json`
- `AGENT_CURRENT.md`, `EXPERIMENT_REGISTRY.md`, `RESEARCH_INDEX.md`, `HYPOTHESIS_BACKLOG.md`, `DECISION_LOG.md`, `SESSION_LOG.md`
- M674 implementation, cohort, development freezes and evaluation manifest in `experiments/`

Reproduction: in `mitsake`, frozen analysis only: `python scripts/m674_analyze.py development` and `python scripts/m674_analyze.py heldout`. Never recollect or rerun evaluation on retired seeds.
