# M568 analysis amendment

The initial analysis freeze was created after the complete 40-game collection and before any replay or metric evaluation. The first analyzer invocation stopped immediately with FileNotFoundError because its turn-stream filename retained the 20-game suffix from the cloned M567 script. No replay or posterior metrics were computed.

Correction: point the analyzer at the frozen 40-game turn JSONL and freeze the amended analyzer before rerun. The preregistered cohort, 40-game requirement, 30-state minimum, selector, posterior, treatment, metric, threshold, and bootstrap are unchanged. Preserve the initial analysis freeze and this note; use the new amendment freeze for the corrected execution.
