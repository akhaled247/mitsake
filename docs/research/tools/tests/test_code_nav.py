#!/usr/bin/env python3
"""Isolated tests for lightweight structural source navigation."""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
sys.path.insert(0, str(TOOLS))
import code_nav as cn  # noqa: E402


def make_root() -> Path:
    root = Path(tempfile.mkdtemp(prefix="mitsake-code-nav-test-"))
    (root / "mitsake" / "scrabble_engine").mkdir(parents=True)
    (root / "mitsake" / "scrabble_native" / "src").mkdir(parents=True)
    (root / "mitsake" / "scrabble_engine" / "sample.py").write_text(
        "class Engine:\n"
        "    def choose(self):\n"
        "        return helper()\n\n"
        "def helper():\n"
        "    return 1\n\n"
        "VALUE = Engine().choose()\n",
        encoding="utf-8",
    )
    (root / "mitsake" / "scrabble_native" / "src" / "lib.rs").write_text(
        "pub struct Foo {\n    x: i32,\n}\n\n"
        "impl Foo {\n"
        "    pub fn new() -> Self {\n        Foo { x: 0 }\n    }\n"
        "    fn helper(&self) -> i32 {\n        self.x\n    }\n}\n\n"
        "pub fn top() -> i32 {\n    let f = Foo::new();\n    f.helper()\n}\n",
        encoding="utf-8",
    )
    return root


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = cn.main(argv)
    return rc, out.getvalue(), err.getvalue()


class CodeNavTests(unittest.TestCase):
    def test_python_and_rust_symbols_and_qualified_parents(self):
        root = make_root()
        idx = cn.build_index(root, "engine")
        names = {(s["name"], s["kind"], s["lang"], s["parent"]) for s in idx["symbols"]}
        self.assertIn(("Engine", "class", "python", None), names)
        self.assertIn(("choose", "function", "python", "Engine"), names)
        self.assertIn(("helper", "function", "python", None), names)
        self.assertIn(("Foo", "struct", "rust", None), names)
        self.assertIn(("new", "function", "rust", "Foo"), names)
        self.assertIn(("helper", "function", "rust", "Foo"), names)
        self.assertIn(("top", "function", "rust", None), names)
        engine_choose = next(s for s in idx["symbols"] if s["name"] == "choose")
        self.assertEqual(engine_choose["qualname"], "Engine.choose")
        foo_new = next(s for s in idx["symbols"] if s["lang"] == "rust" and s["name"] == "new")
        self.assertEqual(foo_new["qualname"], "Foo::new")
        self.assertGreaterEqual(foo_new["end_line"], foo_new["line"])

    def test_refs_and_context_are_bounded_and_include_originals(self):
        root = make_root()
        rc, out, err = run_cli(["--root", str(root), "refs", "helper", "--scope", "engine", "--json"])
        self.assertEqual(rc, 0, err)
        refs = json.loads(out)["references"]
        self.assertTrue(any(r["definition"] and r["path"].endswith("sample.py") for r in refs))
        self.assertTrue(any(r["path"].endswith("lib.rs") for r in refs))
        rc2, out2, _ = run_cli(["--root", str(root), "context", "choose", "--scope", "engine",
                                "--limit", "1", "--before", "1", "--after", "2", "--refs", "2"])
        self.assertEqual(rc2, 0)
        self.assertIn("mitsake/scrabble_engine/sample.py", out2)
        self.assertIn("def choose", out2)
        self.assertIn("class Engine", out2)

    def test_rev_and_changed_symbols_on_git_fixture(self):
        root = make_root()
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.email=test@example.invalid",
                        "-c", "user.name=Test", "commit", "-q", "-m", "init"], check=True)
        rc, out, err = run_cli(["--root", str(root), "symbol", "helper", "--scope", "engine",
                                "--rev", "HEAD", "--json"])
        self.assertEqual(rc, 0, err)
        syms = json.loads(out)["symbols"]
        self.assertTrue(any(s["path"].endswith("sample.py") and s["line"] == 5 for s in syms))
        (root / "mitsake" / "scrabble_engine" / "sample.py").write_text(
            "def helper():\n    return 2\n\ndef extra():\n    return helper()\n", encoding="utf-8")
        rc2, out2, err2 = run_cli(["--root", str(root), "changed", "--scope", "engine", "--json"])
        self.assertEqual(rc2, 0, err2)
        data = json.loads(out2)
        names = [s["name"] for f in data["files"] for s in f["symbols"]]
        self.assertIn("extra", names)
        rc3, _, _ = run_cli(["--root", str(root), "symbol", "does_not_exist", "--scope", "engine"])
        self.assertEqual(rc3, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
