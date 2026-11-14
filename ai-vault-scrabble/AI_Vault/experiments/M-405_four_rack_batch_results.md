# M-405 four-rack bounded posterior diagnostic

## Outcome

M-405 completed 25 paired searches on five M-403 development states with two excluded warm-ups. Nine focused tests passed before timing, including exact fixed-64 posterior parity when the budget is sufficient, rack public-consistency, and zero-budget fallback. No new seeds were used.

The four-rack treatment completed all 64 particles on all 20 repetitions across states 0, 1, 2, and 4. On state 3 it stopped after four particles and discarded the partial result on all five repetitions. Treatment posterior time there fell from 10,203ms control median to 635ms, below the 1,000ms containment limit, and restored 768 full depth-2 calls per decision. All incomplete results used the explicit uniform fallback.

| State | Median paired full-decision delta (ms) | Control / treatment posterior median (ms) | Treatment complete / fallback | Treatment proposals |
| --- | ---: | ---: | ---: | --- |
| 0 | +97.4 | 233.2 / 406.0 | 5 / 0 | 64 each |
| 1 | +224.3 | 160.2 / 351.5 | 5 / 0 | 64 each |
| 2 | +248.6 | 173.8 / 352.1 | 5 / 0 | 64 each |
| 3 | -6,366.1 | 10,203.2 / 634.9 | 0 / 5 | 4 each |
| 4 | +55.7 | 104.8 / 280.3 | 5 / 0 | 64 each |

The mean of five state-median paired decision deltas was -1,148.0ms; median +97.4ms; descriptive bootstrap 95% [-3,763.6,+208.6]. Median full-decision time was 4,918ms treatment and 6,569ms control; deadline overrun counts were 10/25 and 14/25. These pooled timing results are development-only and largely reflect state 3.

## Interpretation

Four-rack batches recover useful complete posteriors on all ordinary development states while containing the pathological state. The registered containment gate passes. The efficiency gate fails: ordinary-state treatment posterior medians were 175–180ms slower than fixed-64 controls, exceeding the allowed +100ms on every ordinary state. No fresh strength screen is authorized by M-405.

The failure localizes overhead to repeated Python/native calls: 16 calls are still required per full posterior. The next candidate should keep the 64-rack operation inside one native call but check the wall-clock budget between racks inside Rust, then return an incomplete marker so Python discards partial weights. This preserves the cutoff quantum while removing repeated bridge/trie setup. Test exact parity, interruption/fallback semantics, and high-cost containment before any fresh cohort.

## Reproduction and artifacts

From `mitsake/`:

```powershell
.\.venv\Scripts\python.exe scripts\m405_four_rack_batch_diagnostic.py `
  --trace ..\ai-vault-scrabble\AI_Vault\experiments\traces\M-402_control_screen_20267100.jsonl `
  --audit ..\ai-vault-scrabble\AI_Vault\experiments\M-310_live_data_audit_20267100_M402_control.json `
  --output ..\ai-vault-scrabble\AI_Vault\experiments\M-405_four_rack_batch_results.json
```

See the preregistration, `M-405_implementation_freeze.json`, result/progress JSON, and analysis manifest. M-405 is not strength evidence. Do not promote or change defaults/champion/EX-182.
