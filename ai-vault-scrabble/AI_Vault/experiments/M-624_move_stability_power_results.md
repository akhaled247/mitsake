# M624 result: move-stability power and compute savings

**Date:** 2026-11-14. **Primary family:** Compute allocation / metareasoning. **Disposition:** usefulness gate failed; one small-gap error regime flagged. Synthetic calibration only.

## Frozen experiment

The simulator matched the opt-in Rust rule: 12 arms, 16 rounds, four samples per arm per round, last-on-tie selection, checks beginning at round 4, three consecutive leader selections, and the strict 1.96 independent-arm standard-error gap. Preflight parity fixtures passed. Each of three bounded IID two-point distributions ran 100,000 independent replicates at its preregistered seed. No Scrabble game seeds, M623 outcomes, or M620 result rows were simulation inputs. No production code changed.

## Results

| True best-arm gap | Early-stop rate | Mean samples / arm (of 64) | Conditional wrong rate among stops, Wilson 95% | Overall wrong final choice | Fixed-budget wrong choice | Registered usefulness |
|---:|---:|---:|---:|---:|---:|---|
| 0.25 | 4.885% | 62.945 | 7.185% [6.494%, 7.944%] | 39.097% | 39.044% | Fail |
| 0.50 | 53.576% | 52.373 | 0.110% [0.085%, 0.142%] | 1.727% | 1.683% | Fail: savings threshold |
| 1.00 | 100.000% | 16.616 | 0.000% [0.000%, 0.00384%] | 0.000% | 0.000% | Pass |

Only one of three gaps met all registered conditions (at least 25% early stops, at most 48 mean samples per arm, and conditional early-stop error Wilson upper endpoint <=5%). The overall gate required two; it **failed**.

At gap 0.25, the rule rarely stopped and its conditional wrong-leader rate exceeded 5%, with the full Monte Carlo interval above that boundary. At gap 0.50, it stopped on about half of runs with a very low conditional error, but mean samples per arm exceeded the registered 48-sample savings threshold. At gap 1.00, it stopped quickly and selected correctly in these simulations. The pointwise iid-null false-clear rates from M620 and these conditional errors under unique-best alternatives answer different questions; the results are not contradictory.

## Interpretation and limits

The registered claim that the rule is usefully power-positive across these three bounded IID separations is rejected. Results support a narrow operating regime: very large gaps yield substantial savings; moderate gaps produce some but insufficient registered savings; small gaps almost never stop and the rare early stops are wrong more often than the conditional 5% criterion. This is not an estimate of engine move-error or game-loss rates: the arm returns are synthetic and the true gap scale may not match Mitsake rollouts.

The next mechanism candidate is a time-uniform, multiple-arm confidence procedure. Howard et al.'s confidence-sequence framework is a primary source for repeated-look validity under its stated assumptions, but a valid bound may be too wide to save compute at 64 trials. Any candidate must be evaluated for both error and power on fresh simulated seeds before native integration. No `move_stability` threshold/default change, official gate change, or strength claim is authorized.

## Reproduction

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m624_move_stability_power.py freeze
.\.venv\Scripts\python.exe scripts\m624_move_stability_power.py run
```

The source audit, preregistration, freeze, script, and full result JSON are adjacent in the AI Vault.
