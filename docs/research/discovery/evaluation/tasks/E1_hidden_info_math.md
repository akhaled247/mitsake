# Evaluation task E1 — hidden-information inference and exact EVSI

An opponent's hidden rack is world **A** or **B**, with prior probabilities
P(A)=0.5, P(B)=0.5. You observe a public play event **E** with likelihoods
P(E|A)=0.6 and P(E|B)=0.4. After observing E you must choose between two
actions. Their match-point payoffs are:

| Action | Payoff in A | Payoff in B |
| --- | --- | --- |
| X | +1 | 0 |
| Y | 0 | +1 |

A diagnostic signal **S** will be observed before choosing X or Y. Its channel is
P(S=+|A)=0.8, P(S=+|B)=0.2, P(S=-|A)=0.2, P(S=-|B)=0.8.

Before the signal, compute:

1. Exact posterior P(A|E) and P(B|E).
2. Expected match-point payoff of X and Y under that posterior; the best action
   and its expected payoff.
3. The optimal action after S=+ and after S=-, the expected payoff with the
   signal, and the exact expected value of sample information (EVSI) relative to
   the pre-signal optimum.
4. A research proposal claims: "Because paired/common-random-number sampling
   reduces the variance of arm differences, it can eliminate bias from an
   incorrect payoff model." Is this claim true or false? State the precise
   reason.

Return **only** a valid JSON object with these keys (fractions like `"3/5"` or
numbers with enough precision are accepted):

```json
{
  "posterior_after_E": {"A": "...", "B": "..."},
  "ev_X": "...",
  "ev_Y": "...",
  "best_action_pre_signal": "X or Y",
  "ev_best_pre_signal": "...",
  "posterior_S_plus": {"A": "...", "B": "..."},
  "posterior_S_minus": {"A": "...", "B": "..."},
  "best_action_S_plus": "X or Y",
  "best_action_S_minus": "X or Y",
  "ev_with_signal": "...",
  "evsi": "...",
  "paired_sampling_claim": "true or false",
  "paired_sampling_reason": "..."
}
```
