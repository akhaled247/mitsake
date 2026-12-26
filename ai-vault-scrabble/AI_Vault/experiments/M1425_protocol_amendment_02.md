# M1425 protocol amendment 02 — normalize freeze paths

Before pilot invocation, verification found that source freeze v2 retained the pre-amendment Windows-path key for the runner alongside a POSIX-path key, so the stale runner hash still failed verification. No pilot/main outcomes were opened. Freeze v3 normalizes repository-relative paths, pins the current runner, venv runtime/extension, M1424 model, and successful smoke, and records v2 as its parent. Candidate, seeds, and decision/strength criteria are unchanged.
