# M625 preregistration: look-adjusted leader certification

**Status:** preregistered before implementation/simulation. **Primary family:** Compute allocation / metareasoning. This is the second consecutive substantive experiment in this family after M624; after disposition, the next family must differ. **Scope:** synthetic bounded-return diagnostic only; no production integration.

## Hypothesis and algorithm

H1: A finite-horizon simultaneous Hoeffding leader certificate can replace the current empirical leader-stability plus pointwise 1.96-SE test, avoid declaring a wrong best arm with probability above 5%, and still save meaningful compute on at least two of three preregistered unique-best gaps within 64 samples/arm.

At each eligible round (16, 20, ..., 64 observations/arm), calculate every arm's sample mean and radius

`r(n) = sqrt(2 * ln(2*K*L/alpha) / n)`,

where K=12 arms, L=13 eligible looks, and alpha=0.025. Returns are in [-1,+1]. The two-sided Hoeffding inequality gives per-arm/per-look tail probability at most `2 exp(-n*r^2/2)`; a union bound over both tails, all arms, and all eligible looks bounds any interval miss by alpha. Stop when the empirical leader's lower endpoint exceeds every other arm's upper endpoint. No three-round leader-stability requirement is added: simultaneous coverage already protects selection at every registered look. If no certificate appears, choose the final empirical leader at 64 samples/arm.

This differs structurally from M624's current rule: it uses a predeclared simultaneous finite-horizon coverage bound and direct interval separation, rather than a pointwise sample-variance gap plus leader persistence.

## Frozen comparison

Use 100,000 independent replicates at each of three two-point IID laws in [-1,+1]: arm 0 has mean Δ, all other 11 arms mean 0, with P(+1)=(1+mean)/2. Gaps Δ={0.25,0.50,1.00}; fresh seeds 62514001, 62514002, 62514003; fixed batches of 2,000. On each same replicate compare:

1. M625 simultaneous Hoeffding certificate.
2. Current M624 source-matched `move_stability` rule (12 arms, 16 rounds, four trials/arm/round, last-on-tie, three stable leaders, pointwise 1.96 SE).
3. Fixed 64-sample empirical-mean selection baseline.

No M624 simulation outcomes, M623 game outcomes, or M620 outputs are inputs. Reuse the distribution definitions only; PRNG seeds are new and frozen before simulation.

## Endpoints and gate

Per gap report early-stop frequency, samples/arm, compute fraction, wrong early certificates and Wilson interval (conditional on stop and unconditional), final selection errors, and stop-round distribution for all methods. Monte Carlo intervals are simulation precision checks; the Hoeffding union-bound derivation is the candidate's analytic error guarantee under the preregistered independent bounded-arm model.

Candidate advancement requires at least two of three gaps to have early-stop rate >=25%, mean samples/arm <=48, and empirical conditional wrong-certificate Wilson 95% upper endpoint <=5%. Also report whether unconditional wrong-certificate Wilson upper endpoints are <=5%; any discrepancy with the analytic <=2.5% bound must be diagnosed as an implementation/Monte Carlo issue before proceeding. If fewer than two gaps pass, classify the safe rule as insufficiently useful at this budget and do not integrate it.

## Correctness and limits

Before simulation, test the radius formula and interval separation on exact fixtures: equal means do not certify; a deterministic unique best cannot certify before the first eligible round; once intervals strictly separate, it certifies; ties use the same last-arm selection convention. Verify the union-bound algebra from the stated range and alpha. Freeze script, M624 comparator source, Rust `search.rs`, source audit, preregistration, runtime, and fresh seeds before outcomes.

The candidate's guarantee applies to independent bounded arms and this finite set of looks. It is not a claim about live engine values, strategy quality, cross-arm dependence, or match strength. No defaults, thresholds, champion, official benchmark, or promotion gate change.
