# M1445 protocol amendment 01

Before any MAGPIE profile call, attempt 01 found zero eligible roots because the JSONL line filter assumed a space after the colon in `event_type`. The closed source uses compact JSON separators. Correct the filter to accept optional whitespace, then rerun the same registered selection over the same source file. No outcomes were inspected and no simulation call started. All registered settings and advancement criteria remain unchanged.
