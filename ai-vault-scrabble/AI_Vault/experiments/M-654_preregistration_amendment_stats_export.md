# M654 preregistration amendment: export telemetry

The first focused test run exposed that `SearchStats.to_dict()` explicitly lists exported counters; adding the dataclass field alone did not export the new timer. Before any follow-up test, amend the implementation to add `depth2_cap_meter_elapsed_ms` to that mapping and extend the focused fixture test to assert exact serialization of the in-memory value. This is a schema-completeness repair within M654's original instrumentation objective; no search behavior, acceptance gate, or fixture changes.
