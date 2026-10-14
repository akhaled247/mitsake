# Resource budget

Mode: **balanced**. Updated 2026-10-13 session 21 from this machine. Do not invent a second machine.

## Hardware (measured)

| Resource | Value |
| --- | --- |
| CPU | AMD Ryzen 7 PRO 8840HS, 8 cores, 16 threads |
| RAM | 27.7 GB total, 9.3 GB free at session start |
| Disk C: | 199.7 GB free (repo lives here) |
| Disk G: | 5.9 GB free — do not put match artifacts there |

No NVIDIA GPU in the 2026-10-10 session log. Not rechecked this session.

## Caps for one session

| Stage | Cap |
| --- | --- |
| Unit tests | One Python suite and one native suite |
| Profile | The preregistered fixtures only, one process |
| Exploratory match | Not used this session |
| Confirmatory match | Only if the preregistered estimate is ≤ its ceiling. EX-017 ceiling is 1200 s combined and was missed |
| Parallel workers | 1 |
| Commit / push | Off unless a human asks |

Session 21 spent about 58 s Python pytest, 60 s native pytest, 44 s for four profiles. No match.

Session 23 spent about 94 s Python pytest, 108 s native pytest, EX-019 control 485 s, EX-019 treatment 876 s, EX-020 prefix 52 s + 99 s. No further match. Parallel workers stayed at 1.

## Stop

Stop a match before launch when the written estimate exceeds the preregistered ceiling. EX-017 stopped here. Do not spawn extra agents to retry it.
