# M1263 protocol amendment 03

Date: 2026-12-21

Seed block 126305 was retired after its first context. Amendment 02 used
`root_legal_moves` as the native root count, but a fresh run showed that field
can be zero while the native search reports 24 completed trials. That field is
therefore not a valid completeness check for this path.

The runner now checks the authoritative completed-trial count. With the
registered maximum of six roots and four trials per root, a complete decision
must report 4, 8, 12, 16, 20, or 24 completed trials. The per-context output
will retain these counts. The requested 6x4 configuration, frozen cohort,
replicates, held-out worlds, statistic, threshold, and interpretation are
unchanged. A fresh full run uses seed block 126306021/126306121/126306221.

This is a technical validation correction, not an outcome-based change. No
aggregate M1263 result exists yet; no strength or champion claim is permitted.
