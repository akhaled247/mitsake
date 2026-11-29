# M851 amendment 01: test working directory

Before test invocation, inspect of the frozen command showed that the repository's Python package is importable when tests run from `mitsake/`, while the original manifest omitted the child working directory. No tests or result calls occurred. Preserve source freeze 01; define the frozen working directory as `mitsake/` and the test path as `tests/test_m851_information_set.py`. The source files and test criteria are unchanged.
