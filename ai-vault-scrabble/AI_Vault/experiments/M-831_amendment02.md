# M831 amendment 02: repository package import path

The first frozen runner invocation validated its source freeze and finite-bag preflight, then stopped before opening the progress file or generating an experimental rack because the script could not import the local `scrabble_engine` package when invoked by repository-relative path from `mitsake/`. No synthetic outcomes or result artifacts were produced.

Add the repository's local `mitsake/` directory to `sys.path` before importing engine tile distribution data, and create a new source freeze that includes this amendment. The sampling design, seed, families, gates, and budget remain unchanged. This is an execution-environment fix before outcome generation.
