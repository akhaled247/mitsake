# M514 result: fixed-four-world exploration confirmation

**Disposition: not confirmed.** The 20-pair point estimate favored four-world response selection, but the 95% CI crossed zero, so the registered confirmation criterion failed. No strength or promotion claim follows.

## Integrity

- All 20 common fresh seeds (20269593-20269612) completed legally in both arms: 40/40 games, zero truncations, helper failures, or Mitsake deadline overruns.
- Macondo v0.13.9 `SIMMING_BOT`, one thread, explicit NWL23 and 3,000ms context were identical across arms. Both Mitsake arms used the frozen EX-182 configuration and 1,200ms total decision budget.
- Combined wall time was 1,819.5 seconds (control 885.8s; treatment 933.7s), within 14,400s.

## Preregistered result

- Paired mean treatment-minus-control spread: **+42.5 points**.
- Two-sided paired t 95% CI (df=19): **-18.7 to +103.7**.
- Positive/negative/tied seed pairs: **12/8/0**.
- Control: **+11.2** mean spread (95% CI **-44.2 to +66.6**, 10-0-10 W-D-L).
- Treatment: **+53.7** mean spread (95% CI **+7.9 to +99.5**, 15-0-5 W-D-L).

The registered confirmation needed a positive paired mean and CI lower endpoint above zero. The mean condition passed, but the CI condition failed. The treatment arm's unpaired interval is descriptive; it does not substitute for the paired comparison.

## Compute observations

Treatment completed **8,733** full depth-2 trials versus **26,945** in control, with 220 versus 116 cap hits. Median Mitsake decision time was 929ms treatment and 895ms control; Macondo medians were 3,094ms and 3,100ms. Treatment remained within the fixed decision deadline, but its trial throughput was about 68% lower than control. That opportunity cost remains a likely limitation of applying expected-response evaluation to every root trial.

M513 had a positive five-pair screen, and M514's independent 20-pair cohort also has a positive point estimate, but M514 does **not** confirm a general improvement under the frozen criterion. The fixed-four-world implementation remains opt-in. A single separately preregistered fresh replication may clarify the directional evidence; do not pool the cohorts or tune on these seeds. If it also fails to put the paired interval above zero, stop repeating this configuration and pursue a materially different compute-allocation mechanism.

## Artifacts

Preregistration/freeze: `M-514_four_world_response_20pair_confirmation_preregistration.md`, `M-514_implementation_freeze.json`. Raw panels/turns: `M-514_control.json`, `M-514_control.jsonl`, `M-514_treatment.json`, `M-514_treatment.jsonl`. Paired analysis: `M-514_paired_analysis.json`; supervisor: `M-514_supervisor.json`. Reproduce from `mitsake/` with `python scripts/m514_analyze.py`.

Production defaults, champion, and official EX-182 court remain unchanged.
