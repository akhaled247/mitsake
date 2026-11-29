# M851 amendment 02: absolute test interpreter path

The direct-child supervisor failed before process creation with Windows `FileNotFoundError`: the child working directory was `mitsake/`, but `CreateProcess` did not resolve the relative `.venv/Scripts/python.exe` executable. No test process launched. Preserve source freeze 02 and the supervisor error. Freeze the verified absolute virtual-environment interpreter path in v03; no source, test, or criterion changes.
