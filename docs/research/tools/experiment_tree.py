#!/usr/bin/env python3
"""Durable branching experiment tree for Astra -> DeepSeek orchestration.

The tree is a local JSON artifact that records experiment nodes, their parent
branch, priority area, status, gate, evidence, and artifacts. It is bookkeeping
and planning support only: it does not edit engine code, run experiments, or
change defaults.

Usage:
    python docs/research/tools/experiment_tree.py summary --json
    python docs/research/tools/experiment_tree.py add --parent ROOT --id E05 \
        --area early_midgame_eval --title "..." --hypothesis "..." --gate "..."
    python docs/research/tools/experiment_tree.py update --id E05 \
        --status fail --summary "..." --artifact docs/research/discovery/...
    python docs/research/tools/experiment_tree.py frontier --json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[2]
TREE_REL = "docs/research/orchestration/experiment_tree.json"
SCHEMA = "mitsake-experiment-tree/v1"

# Priority weights are the fixed planning allocation for experiment ideas.
PRIORITY_TARGETS = [
    {"id": "P1", "area": "early_midgame_eval", "rank": 1, "weight": 0.45,
     "label": "Early/midgame evaluation and policy"},
    {"id": "P2", "area": "opponent_response", "rank": 2, "weight": 0.20,
     "label": "Opponent-response modeling and public-information inference"},
    {"id": "P3", "area": "search_architecture", "rank": 3, "weight": 0.15,
     "label": "Search architecture and clock utilization"},
    {"id": "P4", "area": "opening_policy", "rank": 4, "weight": 0.10,
     "label": "Opening geometry, exchange, leave, and tempo policy"},
    {"id": "P5", "area": "eval_infrastructure", "rank": 5, "weight": 0.075,
     "label": "Evaluation and transfer infrastructure"},
    {"id": "P6", "area": "endgame_exact", "rank": 6, "weight": 0.025,
     "label": "Endgame exact/hybrid/bag-empty refinements"},
]
AREA_RANK = {x["area"]: x["rank"] for x in PRIORITY_TARGETS}
AREA_WEIGHT = {x["area"]: x["weight"] for x in PRIORITY_TARGETS}
AREAS = set(AREA_RANK)
STATUSES = ("proposed", "running", "success", "fail", "inconclusive",
            "stopped", "blocked", "excluded")
KINDS = ("root", "experiment", "audit")
TERMINAL_STATUSES = {"success", "fail", "stopped", "excluded"}


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def default_tree() -> dict[str, Any]:
    now = utc_now()
    return {
        "schema": SCHEMA,
        "root": "ROOT",
        "created_at": now,
        "updated_at": now,
        "priority_targets": PRIORITY_TARGETS,
        "nodes": {
            "ROOT": {
                "id": "ROOT",
                "parent": None,
                "kind": "root",
                "title": "Mitsake competitive strength",
                "area": "meta",
                "status": "running",
                "hypothesis": "Find and validate changes that improve Mitsake full-game strength.",
                "branch_reason": "root",
                "gate": "Full-game fresh-local Macondo evidence; no default/promotion change without the adoption gate.",
                "summary": "",
                "artifacts": [],
                "children": [],
                "created_at": now,
                "updated_at": now,
            }
        },
        "history": [],
    }


def load_tree(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_tree(path: Path, tree: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(tree, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def validate_tree(tree: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    if not isinstance(tree, dict):
        return ["tree must be a JSON object"]
    if tree.get("schema") != SCHEMA:
        issues.append(f"schema must be {SCHEMA}")
    root = tree.get("root")
    nodes = tree.get("nodes")
    if not isinstance(nodes, dict) or not nodes:
        return issues + ["nodes must be a non-empty object"]
    if root not in nodes:
        issues.append(f"root {root!r} missing from nodes")
    for key, node in nodes.items():
        if not isinstance(node, dict):
            issues.append(f"{key}: node must be an object")
            continue
        if node.get("id") != key:
            issues.append(f"{key}: id field does not match key")
        kind = node.get("kind")
        if kind not in KINDS:
            issues.append(f"{key}: invalid kind {kind!r}")
        status = node.get("status")
        if status not in STATUSES:
            issues.append(f"{key}: invalid status {status!r}")
        area = node.get("area")
        if kind == "root":
            if area != "meta":
                issues.append(f"{key}: root area must be meta")
            if node.get("parent") is not None:
                issues.append(f"{key}: root parent must be null")
        elif area not in AREAS:
            issues.append(f"{key}: invalid area {area!r}")
        parent = node.get("parent")
        children = node.get("children")
        if not isinstance(children, list):
            issues.append(f"{key}: children must be a list")
            children = []
        if len(children) != len(set(children)):
            issues.append(f"{key}: duplicate child ids")
        if kind != "root":
            if parent not in nodes:
                issues.append(f"{key}: parent {parent!r} missing")
            elif key not in nodes[parent].get("children", []):
                issues.append(f"{key}: missing from parent {parent} children")
        for child in children:
            if child not in nodes:
                issues.append(f"{key}: child {child!r} missing")
            elif nodes[child].get("parent") != key:
                issues.append(f"{key}: child {child} parent mismatch")
    # Cycle check.
    visited: set[str] = set()
    stack: set[str] = set()

    def walk(nid: str) -> None:
        if nid in stack:
            issues.append(f"cycle involving {nid}")
            return
        if nid in visited:
            return
        stack.add(nid)
        node = nodes.get(nid)
        if isinstance(node, dict):
            parent = node.get("parent")
            if parent in nodes:
                walk(parent)
        stack.remove(nid)
        visited.add(nid)

    for nid in nodes:
        walk(nid)
    return sorted(set(issues))


def _record(tree: dict[str, Any], node_id: str, action: str, detail: str = "") -> None:
    tree.setdefault("history", []).append({
        "at": utc_now(), "node": node_id, "action": action, "detail": detail,
    })


def add_node(tree: dict[str, Any], *, node_id: str, parent: str, title: str,
             area: str, kind: str = "experiment", hypothesis: str = "",
             branch_reason: str = "", gate: str = "", status: str = "proposed",
             summary: str = "", artifacts: list[str] | None = None) -> dict[str, Any]:
    nodes = tree["nodes"]
    if node_id in nodes:
        raise ValueError(f"duplicate node id: {node_id}")
    if parent not in nodes:
        raise ValueError(f"unknown parent: {parent}")
    if kind not in ("experiment", "audit"):
        raise ValueError(f"invalid kind for add: {kind}")
    if area not in AREAS:
        raise ValueError(f"invalid area: {area}")
    if status not in STATUSES:
        raise ValueError(f"invalid status: {status}")
    now = utc_now()
    node = {
        "id": node_id, "parent": parent, "kind": kind, "title": title,
        "area": area, "status": status, "hypothesis": hypothesis,
        "branch_reason": branch_reason, "gate": gate, "summary": summary,
        "artifacts": sorted(set(artifacts or [])), "children": [],
        "created_at": now, "updated_at": now,
    }
    nodes[node_id] = node
    nodes[parent].setdefault("children", []).append(node_id)
    tree["updated_at"] = now
    _record(tree, node_id, "add", f"{kind} under {parent} ({area}, {status})")
    issues = validate_tree(tree)
    if issues:
        raise ValueError("; ".join(issues))
    return node


def update_node(tree: dict[str, Any], node_id: str, *, status: str | None = None,
                summary: str | None = None, title: str | None = None,
                hypothesis: str | None = None, branch_reason: str | None = None,
                gate: str | None = None,
                artifacts: list[str] | None = None) -> dict[str, Any]:
    nodes = tree["nodes"]
    if node_id not in nodes:
        raise ValueError(f"unknown node: {node_id}")
    node = nodes[node_id]
    if status is not None:
        if status not in STATUSES:
            raise ValueError(f"invalid status: {status}")
        node["status"] = status
    for key, val in (("summary", summary), ("title", title),
                     ("hypothesis", hypothesis), ("branch_reason", branch_reason),
                     ("gate", gate)):
        if val is not None:
            node[key] = val
    if artifacts:
        node["artifacts"] = sorted(set(node.get("artifacts", [])) | set(artifacts))
    node["updated_at"] = utc_now()
    tree["updated_at"] = node["updated_at"]
    detail = f"status={node['status']}"
    if summary:
        detail += f"; {summary[:160]}"
    _record(tree, node_id, "update", detail)
    issues = validate_tree(tree)
    if issues:
        raise ValueError("; ".join(issues))
    return node


def tree_summary(tree: dict[str, Any]) -> dict[str, Any]:
    nodes = tree.get("nodes", {})
    experiments = [n for n in nodes.values() if n.get("kind") == "experiment"]
    audits = [n for n in nodes.values() if n.get("kind") == "audit"]
    by_status = {s: 0 for s in STATUSES}
    by_area: dict[str, dict[str, Any]] = {
        area: {"rank": AREA_RANK[area], "weight": AREA_WEIGHT[area],
               "total": 0, "statuses": {s: 0 for s in STATUSES}}
        for area in AREAS
    }
    for node in experiments:
        by_status[node["status"]] = by_status.get(node["status"], 0) + 1
        entry = by_area.setdefault(node["area"], {"total": 0, "statuses": {}})
        entry["total"] += 1
        entry["statuses"][node["status"]] = entry["statuses"].get(node["status"], 0) + 1
    return {
        "schema": tree.get("schema"),
        "root": tree.get("root"),
        "experiment_count": len(experiments),
        "audit_count": len(audits),
        "by_status": by_status,
        "by_area": by_area,
        "priority_targets": tree.get("priority_targets", PRIORITY_TARGETS),
        "open_experiments": sorted(
            n["id"] for n in experiments if n["status"] in ("proposed", "running")
        ),
        "validation_issues": validate_tree(tree),
    }


def frontier(tree: dict[str, Any], statuses: tuple[str, ...]) -> list[dict[str, Any]]:
    nodes = tree.get("nodes", {})
    rows = [n for n in nodes.values()
            if n.get("kind") == "experiment" and n.get("status") in statuses]
    rows.sort(key=lambda n: (AREA_RANK.get(n.get("area"), 99),
                             n.get("created_at", ""), n.get("id", "")))
    return rows


def claim_next(tree: dict[str, Any], *, claim: bool = False) -> tuple[dict[str, Any] | None, str]:
    """Return the single active node, else the highest-priority proposed node.

    With claim=True, a proposed node is atomically marked running. A node that
    is already running is returned unchanged, enforcing one active experiment.
    Returns (node, state) where state is running/claimed/exhausted.
    """
    running = frontier(tree, ("running",))
    if running:
        return running[0], "running"
    proposed = frontier(tree, ("proposed",))
    if not proposed:
        return None, "exhausted"
    node = proposed[0]
    if claim:
        update_node(tree, node["id"], status="running")
        node = tree["nodes"][node["id"]]
        return node, "claimed"
    return node, "proposed"


def format_tree(tree: dict[str, Any]) -> str:
    nodes = tree.get("nodes", {})
    lines: list[str] = []

    def walk(nid: str, depth: int) -> None:
        node = nodes.get(nid)
        if not node:
            return
        indent = "  " * depth
        extra = f" ({node.get('area')})" if node.get("kind") != "root" else ""
        lines.append(f"{indent}- [{node.get('status')}] {nid}{extra}: {node.get('title')}")
        for child in node.get("children", []):
            walk(child, depth + 1)

    walk(tree.get("root", "ROOT"), 0)
    return "\n".join(lines)


def _print_json(obj: Any) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_init(args: argparse.Namespace) -> int:
    path = Path(args.path)
    if path.exists() and not args.force:
        print(f"tree already exists: {path} (use --force to overwrite)", file=sys.stderr)
        return 2
    tree = default_tree()
    save_tree(path, tree)
    out = {"ok": True, "path": str(path), "schema": SCHEMA, "root": "ROOT"}
    _print_json(out) if args.json else print(f"created {path}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    tree = load_tree(Path(args.path))
    try:
        node = add_node(
            tree, node_id=args.id, parent=args.parent, title=args.title,
            area=args.area, kind=args.kind, hypothesis=args.hypothesis,
            branch_reason=args.branch_reason, gate=args.gate,
            status=args.status, summary=args.summary, artifacts=args.artifact,
        )
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}) if args.json else f"error: {exc}",
              file=sys.stderr)
        return 2
    save_tree(Path(args.path), tree)
    out = {"ok": True, "node": node}
    _print_json(out) if args.json else print(f"added {node['id']}")
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    tree = load_tree(Path(args.path))
    try:
        node = update_node(
            tree, args.id, status=args.status, summary=args.summary,
            title=args.title, hypothesis=args.hypothesis,
            branch_reason=args.branch_reason, gate=args.gate,
            artifacts=args.artifact,
        )
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}) if args.json else f"error: {exc}",
              file=sys.stderr)
        return 2
    save_tree(Path(args.path), tree)
    out = {"ok": True, "node": node}
    _print_json(out) if args.json else print(f"updated {node['id']} -> {node['status']}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    tree = load_tree(Path(args.path))
    issues = validate_tree(tree)
    out = {"ok": not issues, "path": str(args.path), "issues": issues}
    if args.json:
        _print_json(out)
    else:
        print("valid" if not issues else "\n".join(f"- {i}" for i in issues))
    return 0 if not issues else 1


def cmd_summary(args: argparse.Namespace) -> int:
    tree = load_tree(Path(args.path))
    summary = tree_summary(tree)
    if args.json:
        _print_json(summary)
    else:
        print(f"experiments={summary['experiment_count']} audits={summary['audit_count']} "
              f"open={','.join(summary['open_experiments']) or '-'}")
        print("status: " + ", ".join(f"{k}={v}" for k, v in summary["by_status"].items() if v))
        for area in sorted(AREAS, key=lambda a: AREA_RANK[a]):
            entry = summary["by_area"].get(area)
            if entry and entry["total"]:
                print(f"  {area}: total={entry['total']} {entry['statuses']}")
    return 0 if not summary["validation_issues"] else 1


def cmd_frontier(args: argparse.Namespace) -> int:
    tree = load_tree(Path(args.path))
    statuses = tuple(args.status or ["proposed", "running"])
    rows = frontier(tree, statuses)
    if args.json:
        _print_json({"ok": True, "statuses": list(statuses),
                     "nodes": [{"id": n["id"], "parent": n["parent"], "area": n["area"],
                                "rank": AREA_RANK.get(n["area"]), "title": n["title"],
                                "status": n["status"]} for n in rows]})
    else:
        if not rows:
            print("frontier empty")
        for n in rows:
            print(f"[{n['status']}] {n['id']} ({n['area']} P{AREA_RANK.get(n['area'])}) "
                  f"parent={n['parent']} {n['title']}")
    return 0


def cmd_next(args: argparse.Namespace) -> int:
    path = Path(args.path)
    tree = load_tree(path)
    node, state = claim_next(tree, claim=args.claim)
    if args.claim and state == "claimed":
        save_tree(path, tree)
    out = {
        "ok": True,
        "path": str(path),
        "state": state,
        "exhausted": state == "exhausted",
        "node": None if node is None else {
            "id": node["id"], "parent": node.get("parent"), "area": node.get("area"),
            "rank": AREA_RANK.get(node.get("area")), "title": node.get("title"),
            "status": node.get("status"), "hypothesis": node.get("hypothesis"),
            "gate": node.get("gate"), "summary": node.get("summary"),
            "artifacts": node.get("artifacts", []),
        },
    }
    if args.json:
        _print_json(out)
    elif node is None:
        print("exhausted: no proposed or running experiment nodes")
    else:
        print(f"{state}: {node['id']} ({node.get('area')}) {node.get('title')}")
    return 0


def cmd_tree(args: argparse.Namespace) -> int:
    tree = load_tree(Path(args.path))
    print(format_tree(tree))
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--path", default=str(ROOT_DEFAULT / TREE_REL),
                    help="path to experiment tree JSON")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="create an empty root tree")
    p.add_argument("--force", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("add", help="add an experiment/audit node under a parent")
    p.add_argument("--id", required=True)
    p.add_argument("--parent", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--area", choices=sorted(AREAS), required=True)
    p.add_argument("--kind", choices=["experiment", "audit"], default="experiment")
    p.add_argument("--status", choices=STATUSES, default="proposed")
    p.add_argument("--hypothesis", default="")
    p.add_argument("--branch-reason", default="")
    p.add_argument("--gate", default="")
    p.add_argument("--summary", default="")
    p.add_argument("--artifact", action="append", default=[])
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("update", help="update node status/evidence/fields")
    p.add_argument("--id", required=True)
    p.add_argument("--status", choices=STATUSES, default=None)
    p.add_argument("--summary", default=None)
    p.add_argument("--title", default=None)
    p.add_argument("--hypothesis", default=None)
    p.add_argument("--branch-reason", default=None)
    p.add_argument("--gate", default=None)
    p.add_argument("--artifact", action="append", default=[])
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("validate", help="validate tree structure and decisions")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("summary", help="count nodes by status and priority area")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("frontier", help="list open candidate nodes in priority order")
    p.add_argument("--status", action="append", choices=STATUSES, default=None)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("next", help="select or claim the next running/proposed experiment")
    p.add_argument("--claim", action="store_true", help="mark the selected proposed node running")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("tree", help="render the tree as text")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "init": return cmd_init(args)
        if args.cmd == "add": return cmd_add(args)
        if args.cmd == "update": return cmd_update(args)
        if args.cmd == "validate": return cmd_validate(args)
        if args.cmd == "summary": return cmd_summary(args)
        if args.cmd == "frontier": return cmd_frontier(args)
        if args.cmd == "next": return cmd_next(args)
        if args.cmd == "tree": return cmd_tree(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}) if getattr(args, "json", False)
              else f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
