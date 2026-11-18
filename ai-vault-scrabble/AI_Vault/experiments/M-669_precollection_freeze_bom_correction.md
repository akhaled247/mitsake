# M669 pre-collection freeze-format correction

The first collection launch stopped before any game or seed was processed because PowerShell's UTF-8 JSON writer emitted a byte-order mark, which Python's strict UTF-8 JSON read rejected. The runner now reads the source-freeze JSON using UTF-8-with-signature support. No data, labels, or outcomes were generated or inspected. The preregistered cohort, source list, filters, thresholds, and budgets are unchanged. Regenerate and verify the source freeze after this source correction, then launch the one registered collection.
