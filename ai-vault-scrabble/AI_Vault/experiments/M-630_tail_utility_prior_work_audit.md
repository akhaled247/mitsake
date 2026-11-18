# M630 tail-utility prior-work audit

**Status:** pre-preregistration mechanism audit. No M630 code, seeds, or outcomes used.

## Candidate and prior overlap

The M630 reselection slate proposed choosing among rollout samples with lower-tail CVaR while ahead, upper-tail CVaR while behind, and mean spread near parity. This audit checked whether that is already an implemented or tested package.

- EX-253 already implements empirical lower-quartile CVaR (`cvar25`) with a 16-complete-sample eligibility floor and mean fallback. Its 10-game treatment confirm was -29.9 spread (95% CI [-61.7,+1.9]); the matched control was -30.5, and treatment-minus-control was +0.6 (approximate 95% CI [-61,+62]). The result was ambiguous, with no reliable gain. It is not permissible to retune its alpha or sample floor against those outcomes.
- EX-223 tested a distinct depth-2 win-probability objective and had a five-game +93.4 screen followed by an ambiguous 20-game confirm at -10.5 (95% CI [-48.9,+27.9]). Its frozen normal-CDF constants must not be refit from those games.
- EX-198's linear match-margin rollout bias was falsified on its five-game screen (-81.0; 95% CI [-173.2,+11.2]). M630 must not reintroduce a linear spread bias.
- M626's 100-pair independent empirical W/D/L comparison was inconclusive: paired mean -8.46, 99% CI [-38.46,+21.54]. Do not pool it with M630 or use its outcomes to tune thresholds.

The only potentially new mechanism is **state-conditioned tail direction**: select the lower tail in a public state classified as a clear lead, the upper tail in a clear deficit, and mean spread near parity. It is not a fresh CVaR family, and it cannot be described as a first test of CVaR or win-probability selection. Before preregistration, freeze the state variable, normalization, boundaries, tail mass, eligibility/fallback rule, and exact chooser behavior. If that exact rule cannot be distinguished from an EX-253/EX-223 combination without fitting their outcomes, withdraw it and select a different hypothesis from a fresh three-family slate.

## External method limitation

CVaR work in MDPs distinguishes a static terminal-return risk objective from recursively defined risk measures; static CVaR can be time-inconsistent. Mitsake would apply a tail statistic to a truncated, approximate depth-2 sample distribution and then replan next turn, so theoretical guarantees for a full-return or recursively risk-aware MDP do not transfer. This is a testable heuristic, not a theorem-backed strength claim. See Chow et al., [Risk-Sensitive and Robust Decision-Making: a CVaR Optimization Approach](https://proceedings.neurips.cc/paper/2015/hash/64223ccf70bbb65a3a4aceac37e21016-Abstract.html), and [Quantile Markov Decision Processes](https://pmc.ncbi.nlm.nih.gov/articles/PMC9401554/).

No external code or data is copied. Sources and implementation assumptions must be restated in the M630 preregistration.
