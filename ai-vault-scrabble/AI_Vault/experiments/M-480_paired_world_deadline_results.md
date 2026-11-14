# M480 results: paired-world deadline containment

## Outcome

**Mechanism gate passed.** On the same 25 frozen M479 state/seed pairs, the cap-boundary treatment reduced depth-1 fallback evaluations from 7,725 to 226, deadline overruns from 18/25 to 2/25, and maximum overrun from 5,386.2ms to 193.4ms. Every treatment's full-plus-fallback candidate evaluation count divided evenly by its frozen candidate count, confirming equal observations per admitted shared world. All 25 posterior updates completed with 64 particles and no posterior fallback; every returned move was a play.

Treatment wall-time medians were below the 6s deadline in all five states. The two remaining overruns were state 1 and state 4. This meets the preregistered criteria (fewer fallback evaluations and strictly lower maximum overrun). It does not establish equal-compute strategic benefit or validate the CRN regret hypothesis.

## Interpretation

The M479 overrun was caused by continuing to dispatch all remaining paired rack worlds after the cap. The fix stops after the current shared world, so each admitted world still contributes one observation to every root candidate. The large reduction in fallback calls and overrun confirms that deadline amplification was an implementation defect. M479's apparent state-4 regret gain remains confounded and must not be used as evidence for common random numbers.

M481 should rerun the M479 paired-versus-independent action-regret comparison with this fixed paired loop, using the same public states, search seeds, frozen candidate sets, and independent reference racks. A favorable result would remain development-only because the five states are reused.

## Reproduction and artifacts

```powershell
$env:SCRABBLE_ENGINE = "rust"
.\mitsake\.venv\Scripts\python.exe -m pytest --override-ini addopts= .\mitsake\tests\test_m479_paired_posterior_worlds.py .\mitsake\tests\test_paired_trial_samples.py .\mitsake\tests\test_rust_depth2_parity.py -q
.\mitsake\.venv\Scripts\python.exe .\mitsake\scripts\m480_paired_world_deadline_diagnostic.py --output .\ai-vault-scrabble\AI_Vault\experiments\M-480_paired_world_deadline_results.json
```

Focused tests: **6 passed, 1 skipped**; release Rust extension rebuilt successfully. The completed diagnostic took 168.5s. Raw JSON SHA-256: `65206a94cf26a3609c1897287bac3b7bea8ad640151a044ba31edbf3b83dc433`. The decision journal is `M-480_paired_world_deadline_results.json.progress.jsonl`; source and input hashes are in `M-480_implementation_freeze.json`.

No production default, champion, or promotion setting changed. The paired-world option remains opt-in.
