# M624 source audit: move-stability sampling and sequential evidence

**Primary family:** Compute allocation / metareasoning. **Scope:** source/literature audit before preregistered simulation.

## Mitsake mechanism

In `scrabble_native/src/search.rs`, the opt-in `move_stability` allocator evaluates 12 ranked root actions in order, taking four depth-2 trials per action per round. Each trial calls `sample_opponent_for_trial` with the updated RNG state; there is no explicit shared-rack/common-random-number pairing across root actions. The rule checks after a complete round, first eligible at round 4 (16 trials per action), and stops if the current empirical leader matches the prior two round leaders and its mean gap over the runner-up exceeds `1.96 * sqrt(s²_leader/n + s²_runner/n)`. The maximum schedule is 16 rounds / 64 trials per action. `M-620` mirrored this exact finite schedule and last-on-tie behavior.

The source does not expose a designed cross-arm dependence or temporal-correlated rollout stream. The M623 slate's proposed dependence stress was therefore not evidence-based as a live failure mode. Dependence could still arise from implementation details or future common-random-number changes, but it is not the highest-information next test.

## External primary-source transfer

- Howard, Ramdas, McAuliffe, and Sekhon, [“Time-uniform, nonparametric, nonasymptotic confidence sequences,” Annals of Statistics 49(2), 2021](https://doi.org/10.1214/20-AOS1991), [open paper](https://par.nsf.gov/servlets/purl/10251927). The paper explains why repeatedly monitored pointwise intervals need not retain nominal coverage and constructs time-uniform bounds under stated martingale/sub-Gaussian/Bernstein conditions. It motivates the repeated-look issue but does not imply that Mitsake's fixed 16-round rule is invalid; M620's source-matched IID null simulation directly tested that particular schedule.
- Moulos, [“Optimal Best Markovian Arm Identification with Fixed Confidence,” NeurIPS 2019](https://proceedings.neurips.cc/paper_files/paper/2019/hash/71887f62f073a78511cbac56f8cab53f-Abstract.html). The method models each arm as a Markov process and derives concentration and sampling bounds for that setting. Mitsake's source samples fresh opponent racks sequentially and does not deliberately create per-arm Markov chains, so this mechanism is not copied; it would only become relevant if trace data establish serial arm dependence.

## Revised experiment choice

M620's corrected exploratory result found <1% false-clear rates under two equal-mean bounded IID null laws. The more consequential unknown is **power/usefulness**: with a genuine unique best action, how often does the rule stop early, how much rollout work does it save, and how often is that early selected leader wrong? A source-matched bounded IID alternative simulation is small and discriminates a useful stopping rule from a conservative one that almost never saves work. This is synthetic calibration only; it cannot establish game-strength gain or real Scrabble return assumptions.

No external code is copied. No production source changes are required for the simulation.
