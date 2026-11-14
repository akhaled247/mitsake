# M513 result: fixed four-world response screen

**Disposition: preregistered screen continuation rule passed; proceed to an independent 20-pair exploration confirmation.** The paired point estimate favored fixed four worlds, but its interval crosses zero. This is not a confirmed strength gain or promotion result.

## Integrity

- Five common fresh seeds (20269588-20269592), one legal terminal game per arm and seed: 10/10 games completed.
- No truncations, helper failures, or Mitsake decision-deadline overruns. Both arms used Macondo v0.13.9 `SIMMING_BOT`, one thread, explicit NWL23, and identical 3,000ms decision contexts.
- Mitsake control was EX-182 inner `score`; treatment was `counter_search_expected4`. Both used the same Rust EX-182 settings and 1,200ms total decision budget.
- Combined wall time: 441.5s (control 208.2s; treatment 233.3s), within 7,200s.

## Preregistered result

Treatment-minus-control paired spread by seed:

| Seed | Control | Four worlds | Difference |
|---:|---:|---:|---:|
| 20269588 | +66 | +345 | +279 |
| 20269589 | -80 | -13 | +67 |
| 20269590 | -22 | +66 | +88 |
| 20269591 | +121 | +132 | +11 |
| 20269592 | -79 | -82 | -3 |

Paired mean: **+88.4 points**; two-sided t 95% CI (df=4): **-52.0 to +228.8**. Four of five pairs were positive. The positive-mean screen rule passed, which authorizes the separately preregistered 20-pair exploration confirmation. The interval still includes zero, so the screen does not confirm an improvement.

Control averaged **+1.2** spread (2-0-3 W-D-L); treatment averaged **+89.6** (3-0-2). The five-game arm estimates are highly uncertain and do not establish advantage over Macondo.

## Compute diagnosis

At roughly similar decision times (median 871ms control; 930ms treatment), the treatment completed **2,046** full depth-2 trials and had 54 cap hits; control completed **6,506** full trials and had 24 cap hits. Four worlds improved throughput by **43% versus the eight-world M511 treatment** (1,433 full trials), while remaining about 69% below score-only control throughput. No deadline overruns occurred. The correction and lower world count may help, but this five-pair cohort cannot separate that mechanism from game variance.

## Artifacts

- Preregistration/freeze: `M-513_four_world_response_screen_preregistration.md`, `M-513_implementation_freeze.json`.
- Raw panels/turns: `M-513_control.json`, `M-513_control.jsonl`, `M-513_treatment.json`, `M-513_treatment.jsonl`.
- Supervisor and paired analysis: `M-513_supervisor.json`, `M-513_paired_analysis.json`.
- Reproduce analysis from repository root: `mitsake/.venv/Scripts/python.exe mitsake/scripts/m513_analyze.py`.

The mode remains opt-in. The official EX-182 court, champion registry, and production defaults are unchanged.
