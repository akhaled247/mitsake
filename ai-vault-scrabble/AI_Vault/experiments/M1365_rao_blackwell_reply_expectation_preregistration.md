# M1365 preregistration — integrate opponent reply choice at depth one

## Hypothesis

Conditional on each already sampled opponent rack, the T=6 static-equity-softmax expected reply score may rank roots more reliably than one sampled softmax reply. Compute the exact normalized weighted mean reply score over all legal replies on that rack, then retain the same legacy D1 trial value: our score minus this expected reply score plus our leave. This analytically removes the reply-action draw while preserving uncertainty over hidden racks. It is a Rao–Blackwellized estimator over reply choice; conditional expectation has no greater variance than sampling one reply under the same rack distribution ([Rao–Blackwell theorem](https://mathworld.wolfram.com/Rao-BlackwellTheorem.html)).

M1364's sampled T=6 policy changed only 2/20 fresh root decisions, below its frozen advancement gate, and was stopped before outcome evaluation. M1365 is a distinct estimator with fresh roots; it does not reopen M1364 or inherit its outcomes. M1258 also rejects uniform trial multiplication as a strength route.

## Frozen comparison

- Control: native max-score depth-one, 6 roots × 4 independently sampled opponent racks, production equity support, leave function, score guard, and 2,000 ms actor clock.
- Candidate: identical configuration except each rack's opponent reply is integrated exactly over all legal plays with probability proportional to `exp(static_equity / 6.0)`. Stable log-sum-exp normalization; if no legal play exists, expected reply score is zero. No Python path, common-rack pairing, extra roots, or extra rack samples.
- Local development roots: first eligible player-0 public view for seeds 13650101–13650120, bag 20–45, board at least 10 tiles. Public eligibility only. Each root is used once by both arms.

The first root is an activation smoke. Stop if candidate is illegal, not native, fails to complete all 24 rack trials, or either arm exceeds 2,050 ms. Advance to independent terminal-action values only if all 20 roots pass and at least 4/20 actions change. That screen cannot establish strength. Every changed action then receives separate fresh public-consistent worlds and frozen Macondo Zig v1.0.8 continuation before any external match. No official match seeds or default changes.

## Provenance

Runner: `mitsake/scripts/m1365_rao_blackwell_reply_expectation_screen.py`. Output: `M1365_rao_blackwell_reply_expectation_screen.json`. Development seeds only.
