# M-403 identical-state posterior compute diagnostic

## Outcome

Complete timing diagnostic on five public M-402 control transitions, 25 interleaved pairs, and two excluded warm-ups. The initial runner attempt is retained separately; it consumed the control warm-up and failed before any measured pair because an allocator-specific optional stats field was empty. The preregistered amendment corrected the metadata path before measured data, retained the consumed warm-up, and resumed with a treatment warm-up. No pair was repeated or replaced.

The preregistered primary is each state's median of five treatment-minus-control full-decision times. Mean of those five medians was **+1,523.7 ms**, median **+678.2 ms**, with descriptive five-game bootstrap 95% interval **[-198.4, +4,345.6] ms**. Treatment was slower on three states and faster on two. This is a small, heterogeneous timing sample, not strength evidence.

| State (seed, turn) | Median paired delta (ms) | Treatment posterior median (ms) | Paired full depth-2 call deltas | Control / treatment cap hits | Control / treatment deadline overruns |
| --- | ---: | ---: | --- | ---: | ---: |
| 0 (20267100, 2) | +773.5 | 233.7 | 0, -139, -354, -13, -169 | 3 / 4 | 2 / 4 |
| 1 (20267101, 3) | +678.2 | 172.6 | 0, 0, 0, 0, 0 | 0 / 0 | 0 / 0 |
| 2 (20267102, 2) | -783.5 | 168.6 | 0, 0, 0, 0, 0 | 0 / 0 | 0 / 0 |
| 3 (20267103, 3) | +7,002.1 | 10,242.0 | -768 on every pair | 0 / 5 | 0 / 5 |
| 4 (20267104, 2) | -51.6 | 105.1 | +48, +2, -60, -86, +21 | 5 / 5 | 5 / 5 |

State 3 is a clear compute anomaly: all five treatment posterior updates took 9,694.8–10,510.5 ms, leaving 0–6.8 ms for native search, while its paired controls completed 768 full depth-2 calls in about 3.2 seconds. The treatment therefore exceeded the six-second decision target by 3,723–4,539 ms and completed zero full depth-2 calls on that state. There were no posterior fallbacks. Across the other four states, posterior medians ranged 105–234 ms. State 0 also showed frequent cap/deadline effects; state 4 exceeded the deadline in both arms.

Across all 25 decisions, median treatment posterior time was 174.7 ms and median native search time was 4,488 ms versus 4,566 ms control. Median full depth-2 calls were 671 treatment versus 816 control; fallback calls totaled 2,550 versus 1,800. These pooled counters are descriptive and heavily influenced by deadline censoring and the state-3 outlier. They do not support a uniform average compute adjustment.

## Interpretation and decision

The added-cost component of H1 is observed, but highly state-dependent; the preregistered falsification condition is not met. The result explains how an arm-level average can hide a severe state-specific mismatch: normalized all-legal action likelihood evaluation can dominate the entire decision on at least one transition, while being a modest cost on others. This is consistent with posterior compute contributing to M-402's mismatch, but the five held states do not establish how often this occurs in competitive play.

The next experiment should isolate a **hard-budget posterior update**: evaluate the existing likelihood in bounded batches, stop before consuming the search reserve, and use a preregistered safe fallback when the budget expires. First test budget accounting and posterior validity on deterministic transitions, then compare bounded-update behavior and full decision compute on a fresh public cohort. Do not tune against M-403 states for confirmatory claims. Keep the posterior opt-in and defaults/champion unchanged.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m403_identical_state_compute_diagnostic.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-402_control_screen_20267100.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267100_M402_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-403_identical_state_compute_results_amended.json `
  --failed-attempt ..\ai-vault-scrabble\AI_Vault\experiments\M-403_identical_state_compute_results.json
```

The amended implementation/source/input freeze is `M-403_implementation_freeze_amended.json`. The amended result and incremental progress are `M-403_identical_state_compute_results_amended.json` and its `.progress.jsonl`. The original no-pair progress is preserved at `M-403_identical_state_compute_results.json.progress.jsonl`. The complete input/output hash manifest is `M-403_analysis_manifest.json`.

No strength, move-quality, opponent-rack calibration, or promotion claim is made. No new game seeds were used; pointer remains 20267130.
