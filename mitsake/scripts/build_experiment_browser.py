"""Build a static HTML index of AI_Vault experiment markdown (newest EX ids first)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import html
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = AI_VAULT_ROOT
EXPERIMENTS_DIR = VAULT / "experiments"
OUT_HTML = ROOT / "docs" / "experiment-browser.html"
EX_ID_RE = re.compile(r"^(EX-\d+)", re.IGNORECASE)


def _ex_id(path: Path) -> str:
    if path.name == "EXPERIMENT_REGISTRY.md":
        return "REGISTRY"
    m = EX_ID_RE.match(path.name)
    return m.group(1).upper() if m else "OTHER"


def _ex_num(eid: str) -> int:
    m = re.search(r"(\d+)", eid)
    return int(m.group(1)) if m else -1


def _collect_files() -> list[Path]:
    paths = list(EXPERIMENTS_DIR.glob("EX-*.md")) if EXPERIMENTS_DIR.is_dir() else []
    registry = VAULT / "EXPERIMENT_REGISTRY.md"
    if registry.is_file():
        paths.append(registry)
    return paths


def build() -> Path:
    by_id: dict[str, list[Path]] = {}
    for path in _collect_files():
        by_id.setdefault(_ex_id(path), []).append(path)

    def sort_key(eid: str) -> tuple:
        if eid == "REGISTRY":
            return (10**9, eid)
        return (_ex_num(eid), eid)

    ordered = sorted(by_id.keys(), key=sort_key, reverse=True)

    nav: list[str] = []
    body: list[str] = []
    for eid in ordered:
        nav.append(f'<a href="#{eid}">{html.escape(eid)}</a>')
        blocks: list[str] = []
        for path in sorted(by_id[eid], key=lambda p: p.name, reverse=True):
            rel = path.relative_to(ROOT).as_posix()
            text = html.escape(path.read_text(encoding="utf-8"))
            blocks.append(
                f"<section><h3><code>{html.escape(rel)}</code></h3>"
                f'<pre class="md">{text}</pre></section>'
            )
        body.append(f'<article id="{eid}"><h2>{html.escape(eid)}</h2>{"".join(blocks)}</article>')

    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Experiment browser</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 0; line-height: 1.45; }}
    header {{ padding: 1rem; border-bottom: 1px solid #ccc; }}
    .layout {{ display: grid; grid-template-columns: 12rem 1fr; }}
    nav {{ padding: 0.75rem; border-right: 1px solid #ccc; font-family: monospace; font-size: 0.85rem; }}
    nav a {{ display: block; margin: 0.15rem 0; }}
    main {{ padding: 1rem 1.5rem 3rem; max-width: 56rem; }}
    article {{ margin-bottom: 2rem; padding-bottom: 1rem; border-bottom: 1px solid #eee; }}
    pre.md {{ white-space: pre-wrap; background: #f6f8fa; padding: 0.75rem; overflow-x: auto; font-size: 0.85rem; }}
  </style>
</head>
<body>
  <header>
    <h1>Experiment browser</h1>
    <p>{len(_collect_files())} files · {generated} · <code>python scripts/build_experiment_browser.py</code></p>
  </header>
  <div class="layout">
    <nav>{"".join(nav)}</nav>
    <main>{"".join(body)}</main>
  </div>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(page, encoding="utf-8")
    return OUT_HTML


if __name__ == "__main__":
    print(build())
