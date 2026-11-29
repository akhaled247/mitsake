# M843 preregistration: decision value versus information entropy

**Date:** 2026-11-22. **Primary family:** Evaluation, utility, and learned value/policy models. **Secondary:** Belief state / hidden information. **Substantive-family streak:** 1, then reset on completion. **Stage:** exact synthetic mechanism diagnostic; no Scrabble strength claim.

## Hypothesis

For a fixed downstream action set, ranking hidden-state signals by expected decision value will distinguish decision-relevant evidence from equally informative but strategically irrelevant evidence. Shannon information gain alone can rank a signal highly even when every posterior induces the same optimal response. An exact finite-belief evaluator will compute expected value of information (VOI) and select the signal that maximizes decision value net of a fixed observation cost.

## Frozen mechanism and cases

The treatment computes prior Bayes value, the exact signal-outcome probabilities, each posterior, posterior-optimal action value, expected value with the signal, VOI, and VOI minus signal cost. All probability/payoff arithmetic uses `Fraction`; entropy is reported in bits using `log2` and is descriptive. The independent oracle enumerates joint `(hidden_state, signal)` mass directly and computes conditional action values without calling the treatment helper.

Three four-state/equal-prior fixtures use two actions and payoffs in score units:

1. **Relevant perfect signal:** action A payoff `(10,10,0,0)`, B `(0,0,10,10)`; signal reveals the high/low payoff class. Signal cost 0. Expected VOI is 5.
2. **Irrelevant one-bit signal:** same payoff table; signal reveals an independent state bit, with equal likelihood under the two payoff classes. Signal cost 0. Expected VOI is 0 despite one bit of information.
3. **Lower-entropy relevant signal versus higher-entropy irrelevant signal:** the relevant signal reports the correct payoff class with probability 3/4; the irrelevant signal reveals the independent state bit perfectly. Both cost 0. The relevant signal must have positive VOI and the irrelevant signal zero VOI, so VOI ranking must choose relevant despite its lower entropy.

No random seeds or empirical game records are used. Inputs are defined directly in the preregistration and frozen source. The signal models are designed counterexamples to entropy-as-utility; they are not claimed to represent actual Scrabble opponent behavior.

## Gates

1. Focused tests verify normalized exact priors/likelihoods and the independent oracle.
2. Null signal gives exact VOI 0; perfect relevant signal gives exact VOI 5; irrelevant one-bit signal gives exact VOI 0 and entropy gain 1 bit.
3. On case 3, exact VOI ranking selects the relevant noisy signal while entropy ranking selects the irrelevant perfect signal.
4. Treatment VOI equals the independent joint-mass oracle exactly for all cases; no negative VOI below zero is permitted beyond exact equality (free information cannot reduce optimal value).
5. Execution completes within 10 seconds; no external process or game assets.

Any exact mismatch, invalid probability mass, wrong fixture gate, or runtime over 10 seconds is a correctness/feasibility failure. Passing validates the calculation and demonstrates an objective mismatch between entropy and decision utility on the frozen examples; it does not validate the hypothesis on Scrabble states, prove a search-strength improvement, or authorize production integration.

## Falsification and next step

If entropy and VOI rank all frozen signals identically, this counterexample fails and the proposed distinction needs revision. If exact gates pass, the next experiment must transfer the decision-focused score to a small legal Scrabble continuation with frozen candidate moves and a physical-world oracle; it must preserve public observations and compare action regret under equal computation. Do not claim general playing strength from M843 alone.

## External transfer and provenance

Kaelbling, Littman & Cassandra (1998), [Planning and Acting in Partially Observable Stochastic Domains](https://people.csail.mit.edu/lpk/papers/aij98-pomdp.pdf), formalizes belief states and policy value in POMDPs. The transfer tested here is to evaluate information by its effect on downstream reward; this experiment does not implement their large POMDP algorithms. No code is copied. Source URL and implementation note are recorded here.

## Reproduction

Run from `mitsake/`: `.venv/Scripts/python.exe -m pytest tests/test_m843_decision_voi.py -q`, then `.venv/Scripts/python.exe scripts/m843_decision_voi.py`. Freeze source hashes and this preregistration before the formal run. Keep result, oracle audit, freeze, and disposition in the AI Vault. No lexicon, seed, Macondo, cloud, or champion/default change.
