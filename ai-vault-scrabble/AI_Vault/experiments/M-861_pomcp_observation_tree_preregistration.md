# M861 preregistration: particle history-tree planning under noisy observations

**Primary family:** Belief-state planning. **Stage:** seed-free Tier 1 finite mechanism experiment. No Scrabble corpus, lexicon, position, game seed, Macondo, cloud, or production code.

## Hypothesis and falsifiable mechanism

In a finite partially observable game with a hidden three-state type, a noisy action-contingent observation, and a later guess, a POMCP-style online tree keyed by observable action-observation history will select the exact Bayesian-optimal root action at a fixed trajectory budget. A determinization control that keys the later decision by the sampled hidden type will overvalue the information-gathering action in the noisy channel because it leaks the latent state. With a perfect observation the treatment should choose the information-gathering action; with an uninformative observation it should choose the safe action. This tests history-conditioned particle planning, not rack inference quality or Scrabble strength.

## Frozen game family and exact oracle

Chance selects hidden state `H in {0,1,2}` uniformly. At the root the player chooses `SAFE` for terminal utility 0.72, or `SAMPLE` for cost 0.10 followed by an observation and a guess `G in {0,1,2}`. A correct guess yields 1 before the cost; an incorrect guess yields 0 before the cost. For the primary noisy channel, `O in {A,B,C}` and the symmetric observation matrix has `P(O=H|H)=0.8` and each of the other two observations with probability 0.1. The posterior probability of the matching state is 0.8 after every observation, so `SAMPLE` value is 0.70 and the exact root action is `SAFE` (margin 0.02). The perfect-channel control reports `O=H`, giving `SAMPLE` value 0.90 and optimal action `SAMPLE`. The null-channel control emits each of A/B/C with probability 1/3 independent of H, giving `SAMPLE` value 1/3-0.10 and optimal action `SAFE`.

The independent oracle must derive posterior probabilities and expected action values by explicit enumeration over H and O without importing treatment tree, sampler, or node-key code. It must verify all channel rows normalize and all terminal utilities are finite. The determinization control is separately implemented and intentionally allows its second action to condition on H; it is a failure witness, not a fair information-set policy.

## Treatment, comparator, and fixed budget

- Treatment: POMCP-style UCT over root action and later action nodes. Each trajectory samples H from the root prior and O from the registered channel. Later-node identity is only `(root_action=SAMPLE, observation=O)`; it must never contain H. A newly reached history chooses an unvisited action first, then UCB1 with `c=sqrt(2)`. Root choice is highest empirical mean with deterministic action-order tie-breaking.
- Comparator: same UCT implementation and trajectory count, but its later-node key includes H. The key leakage must be explicit in the test-only control and must not be accessible to treatment.
- Scenarios: noisy primary, perfect-channel positive control, null-channel negative control.
- Budgets: 20,000 complete trajectories per arm, scenario, and stream; 16 preregistered synthetic RNG seeds 8610001-8610016. Same seed pairs the two arms; no adaptive tuning.
- Stop cap: 30 seconds combined for focused tests and one runner. Hash mismatch, correctness failure, absent durable output, or timeout stops the run; no retry on these streams.

## Primary metrics and gates

Report action selection counts, root action means, observation-child visit counts, key contents, exact oracle values, per-run wall time, and total wall time.

1. Independent oracle returns noisy `SAFE` with values 0.72 vs 0.70; perfect `SAMPLE` with 0.90 vs 0.72; null `SAFE` with 0.72 vs 7/30.
2. Treatment keys contain only public/action-observation history; `H` is absent from treatment code's node-key path. Both channel distributions normalize exactly and sampled trajectories match the frozen simulator.
3. At 20,000 trajectories, treatment selects the exact root action in at least 14/16 streams in each of all three scenarios.
4. In the noisy channel, the leaked-H control selects `SAMPLE` in at least 14/16 streams, demonstrating the intended failure mode. If it does not, classify the control as inconclusive and do not claim the witness.
5. All finite-state probabilities, rewards, and action values match the independent exact enumerator. Any source-key leakage, zero-support observation, or oracle mismatch invalidates the algorithmic result.

These are mechanism gates only. No Scrabble transfer or strength claim is authorized. A future transfer needs a separate preregistration, a validated generative transition model, legal action support in every hidden rack, and compute-matched decision-regret evaluation on fresh reachable NWL23 states.

## Prior-art distinction and references

- M838 tested shared information-set UCT on a binary hidden guess with no noisy observation update. M861 adds a stochastic observation channel and requires the posterior after that observation to drive a later guess; M838 streams, game values, and outputs are not reused.
- M840 tested exact posterior calibration for a persistent exchange-policy/rack model and missed its Brier gate. M861 tests how particles are consumed by sequential planning, not calibration of a learned opponent likelihood.
- M839/M842 exact hidden-world searches hit resource limits; POMCP samples worlds rather than enumerating the support.
- Silver & Veness (2010), https://www.davidsilver.uk/wp-content/uploads/2020/03/pomcp.pdf. Mechanism and assumptions are summarized in `M-861_three-family_slate.md`; no source code copied.

## Freeze-first rule

Implement only an isolated finite-game treatment, explicit leaked-state control, independent exact oracle, tests, and runner. Record the interpreter, exact commands, all source hashes, and output locations before any fixture/test/runner execution. Run the focused suite and the one frozen runner once under the 30-second parent cap. Preserve all outcomes; no threshold changes or same-stream retries.
