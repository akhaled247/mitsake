# M754 disposition: CPU sampler follow-up

## Outcome

Seed 20297184 completed both seat-swapped games (no truncation; 48 durable turn records). The frozen M754 cohort is stopped after this first cluster because the source-frozen collector undercounted Mitsake CPU. Seeds 20297185?20297187 are retired unused. The next fresh seed is 20297188. This is feasibility evidence only; no strength claim is supported.

| Game | Mitsake | Macondo v0.13.9 | Spread | Wall |
|---|---:|---:|---:|---:|
| 1 | 422 | 438 | -16 | 110.40 s |
| 2 | 414 | 399 | +15 | 403.30 s |

Observed mean spread was -0.5 (95% descriptive interval -30.88 to +29.88); W/D/L 1/0/1. One cluster is too small for a competitive conclusion.

## Feasibility and telemetry

- Both games completed normally. Mitsake used 22 decisions total, with 0 registered cap hits and 3192 full depth-2 trials.
- Collector wall was 518.30 s; game walls were 110.40 s and 403.30 s.
- Macondo helper telemetry passed its internal coverage check: 24 observed helper processes for 24 opponent turns; summed helper CPU was 6079.27 s.
- Mitsake CPU telemetry is invalid. The process record reports 0.03125 s because the sampler recorded only the Python launcher PID; the launcher delegated work to its `python3.13.exe` child, whose CPU samples were cached but not included in the reported field. It is a measurement undercount, not Mitsake's actual CPU use. The preregistered all-player CPU comparison therefore failed.

## Follow-up

Do not use this cluster for CPU-ratio or strength conclusions. The Macondo CPU count can be retained as a measurement diagnostic only. M755 must sum cached CPU across the collector process and all non-helper recursive descendants, separately sum all helper descendants, expose process counts, and gate validity on positive coverage before consuming fresh seeds. Keep the M752 worker override opt-in; no champion/default change.

## Artifacts

- `M-754_parallel_simming_cpu_telemetry_preregistration.md`
- `M-754_source_freeze.json`
- `M-754_sampler_preflight.json`
- `M-754_data/20297184/process_record.json`, `panel.json`, `turns.jsonl`
