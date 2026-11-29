# Checkpoint: M820 stopped before search

M820 captured eight eligible local bagless states, then the first arm failed before search because `SearchAgent`'s frozen M808 guard permits only 12 candidates while M820 treatment requested 24. No candidate action, reference action, or agreement outcome was produced. The runner correctly quarantined the partial cohort; the Macondo helper was never invoked.

Retire attempted local seeds 8200101-8200109, including captured positions. Do not reuse those states. No official seed, full game, cloud transfer or production change. See `experiments/M-820_disposition.md` and `external_runs/M820/`.

Repair the guard only within the existing default-off bagless route: permit candidate widths 12 or 24, retain default 12, reject other widths, and add focused construction tests. Then preregister a new M821 cohort on fresh local seeds before capture. Candidate-width effects remain untested. M794 remains latest valid full competitive screen; M795/M796 host stop and M815 cloud-rights restriction remain. Champion/defaults unchanged.
