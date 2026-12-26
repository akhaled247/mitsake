#!/usr/bin/env python3
"""Independent foundational verification checks for Mitsake (harness-owned).

Two layers:
1. Pure independent validators/reference calculations (tile distribution, scoring,
   rollback, information-set equivalence, move-set parity, proof-result schema,
   clock contract, config isolation, quantity perspective) that can reject a
   supplied defective implementation/result. These never modify engine source.
2. Optional read-only live probes against the current Python engine on tiny
   fixtures; results can be recorded as dependency-keyed verification records.

Live probes are not a replacement for the main developer's correction work or
route-required test suites. No engine files are modified; no official seeds.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(HERE))
import foundation_guard as G  # noqa: E402
import contracts as C  # noqa: E402

# Independent literal English tile distribution (standard 100 tiles).
REFERENCE_DISTRIBUTION = {
    "A": 9, "B": 2, "C": 2, "D": 4, "E": 12, "F": 2, "G": 3, "H": 2, "I": 9,
    "J": 1, "K": 1, "L": 4, "M": 2, "N": 6, "O": 8, "P": 2, "Q": 1, "R": 6,
    "S": 4, "T": 6, "U": 4, "V": 2, "W": 2, "X": 1, "Y": 2, "Z": 1, "?": 2,
}
REFERENCE_LETTER_VALUES = {
    "A": 1, "B": 3, "C": 3, "D": 2, "E": 1, "F": 4, "G": 2, "H": 4, "I": 1,
    "J": 8, "K": 5, "L": 1, "M": 3, "N": 1, "O": 1, "P": 3, "Q": 10, "R": 1,
    "S": 1, "T": 1, "U": 1, "V": 4, "W": 4, "X": 8, "Y": 4, "Z": 10,
}


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


# ---------------------------------------------------------------------------
# Pure independent validators/reference checks (used by fixtures/mutations)
# ---------------------------------------------------------------------------

def validate_tile_state(state: dict[str, Any]) -> dict[str, Any]:
    """Count every tile token on board/racks/bag and compare exact distribution."""
    counts: dict[str, int] = {}
    errors = []
    tokens = []
    for row in state.get("board") or []:
        for cell in row:
            if cell is not None:
                tokens.append(cell)
    for rack in state.get("racks") or []:
        tokens.extend(rack)
    tokens.extend(state.get("bag") or [])
    for tok in tokens:
        if not isinstance(tok, str) or len(tok) != 1:
            errors.append(f"invalid tile token {tok!r}")
            continue
        key = "?" if tok == "?" or (tok.isalpha() and tok.islower()) else tok.upper()
        if key not in REFERENCE_DISTRIBUTION:
            errors.append(f"unknown tile token {tok!r}")
            continue
        counts[key] = counts.get(key, 0) + 1
    for key, expected in REFERENCE_DISTRIBUTION.items():
        got = counts.get(key, 0)
        if got != expected:
            errors.append(f"tile {key}: got {got}, expected {expected}")
    total = sum(counts.values())
    if total != 100:
        errors.append(f"tile total {total} != 100")
    return {"ok": not errors, "errors": errors, "counts": counts, "total": total}


def validate_atomic_rollback(before: Any, after: Any, raised: Any) -> dict[str, Any]:
    errors = []
    if not raised:
        errors.append("invalid action did not raise")
    if _canon(before) != _canon(after):
        errors.append("state/RNG changed after rejected action")
    return {"ok": not errors, "errors": errors}


def validate_info_set_views(serialized_views: list[str], unseen_key_orders: list[list[str]] | None = None) -> dict[str, Any]:
    errors = []
    if len(serialized_views) < 2:
        errors.append("need at least two equivalent hidden-allocation views")
    elif len(set(serialized_views)) != 1:
        errors.append("equivalent public states serialized differently across hidden allocations/orders")
    for i, order in enumerate(unseen_key_orders or []):
        if order != sorted(order):
            errors.append(f"view {i}: unseen keys not canonical/sorted: {order[:8]}")
    return {"ok": not errors, "errors": errors}


def validate_movegen_fixture(actual: list[dict], expected: list[dict], *, check_scores: bool = True) -> dict[str, Any]:
    def norm(rows):
        out = {}
        for r in rows:
            key = tuple(sorted((int(p[0]), int(p[1]), str(p[2]), bool(p[3])) for p in r["placements"]))
            out[key] = int(r.get("score", 0))
        return out
    a, e = norm(actual), norm(expected)
    errors = []
    missing = sorted(set(e) - set(a))
    extra = sorted(set(a) - set(e))
    if missing:
        errors.append(f"missing legal placements: {len(missing)}")
    if extra:
        errors.append(f"unexpected/illegal placements: {len(extra)}")
    score_bad = []
    if check_scores:
        for k in set(a) & set(e):
            if a[k] != e[k]:
                score_bad.append({"placement": k, "actual": a[k], "expected": e[k]})
        if score_bad:
            errors.append(f"score mismatch on {len(score_bad)} placements")
    return {"ok": not errors, "errors": errors, "missing": len(missing), "extra": len(extra),
            "score_mismatches": score_bad[:5]}


def validate_blank_score(actual_score: Any, expected_score: int) -> dict[str, Any]:
    if actual_score == expected_score:
        return {"ok": True, "errors": []}
    return {"ok": False, "errors": [f"blank score {actual_score!r} != independent reference {expected_score}"]}


def validate_exact_result_semantics(result: dict[str, Any]) -> dict[str, Any]:
    """A completed exact proof must not hide timeout/interruption/failure skips."""
    errors = []
    if not isinstance(result, dict):
        return {"ok": False, "errors": ["result not object"]}
    exact = bool(result.get("exact"))
    completed = result.get("completed", True)
    interrupted = result.get("interrupted", False) or result.get("timed_out", False)
    skipped = result.get("skipped_failed_actions", 0) or 0
    failed = result.get("failed_actions", 0) or 0
    status = str(result.get("status", "")).lower()
    if exact and (not completed or interrupted or status in ("timeout", "interrupted", "incomplete", "error")):
        errors.append("exact result labeled complete/exact despite interruption/incomplete status")
    if exact and (skipped > 0 or failed > 0):
        errors.append("exact result hides skipped/failed generated actions")
    if result.get("bound") in ("lower", "upper") and exact:
        errors.append("bound result cannot be labeled exact")
    if status in ("timeout", "interrupted", "incomplete") and result.get("exact"):
        errors.append("interrupted search cannot be exact")
    return {"ok": not errors, "errors": errors}


def validate_key_sufficiency(states: list[dict], keys: list[Any], expected_distinct: list[int]) -> dict[str, Any]:
    """Check keys distinguish specified materially distinct states and match equal ones."""
    errors = []
    if len(states) != len(keys) or len(states) != len(expected_distinct):
        return {"ok": False, "errors": ["states/keys distinct-class lists length mismatch"]}
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            same_class = expected_distinct[i] == expected_distinct[j]
            same_key = keys[i] == keys[j]
            if same_class and not same_key:
                errors.append(f"states {i},{j} same class but different keys")
            if not same_class and same_key:
                errors.append(f"states {i},{j} distinct classes collide on key {keys[i]!r}")
    return {"ok": not errors, "errors": errors}


def validate_clock_contract(measurements: list[dict], requested_ms: float, ceiling_ms: float, reserve_ms: float) -> dict[str, Any]:
    errors = []
    if not (0 < requested_ms <= ceiling_ms and 0 <= reserve_ms < requested_ms):
        errors.append("invalid requested/ceiling/reserve contract")
    for i, m in enumerate(measurements):
        if not isinstance(m, dict):
            errors.append(f"measurement[{i}] not object"); continue
        for key in ("internal_ms", "external_ms", "charged_ms", "requested_ms"):
            if key not in m or not isinstance(m[key], (int, float)):
                errors.append(f"measurement[{i}] missing numeric {key}")
        if errors:
            continue
        if m["requested_ms"] != requested_ms:
            errors.append(f"measurement[{i}] requested budget mismatch")
        if m["charged_ms"] < m["internal_ms"] - 1e-9:
            errors.append(f"measurement[{i}] charged < internal")
        if m["external_ms"] + 1e-9 < m["internal_ms"]:
            errors.append(f"measurement[{i}] external elapsed < internal search time")
        if m["charged_ms"] > ceiling_ms:
            errors.append(f"measurement[{i}] exceeds audit ceiling {ceiling_ms}")
    return {"ok": not errors, "errors": errors}


def validate_config_isolation(records: dict[str, list[str]]) -> dict[str, Any]:
    errors = []
    if not records:
        return {"ok": False, "errors": ["no records"]}
    isolated = records.get("isolated")
    interleaved = records.get("interleaved")
    if not isolated or not interleaved:
        return {"ok": False, "errors": ["need isolated and interleaved action/result lists"]}
    if isolated != interleaved:
        errors.append("interleaved/conflicting-config runs differ from isolated runs")
    return {"ok": not errors, "errors": errors}


def validate_native_python_parity(python_rows: list[dict], native_rows: list[dict]) -> dict[str, Any]:
    return validate_movegen_fixture(native_rows, python_rows, check_scores=True)


def validate_evaluation_perspective(record: dict[str, Any]) -> dict[str, Any]:
    return C.check_quantity_value(record)


def validate_artifact_hashes(path_root: Path, expected_hashes: dict[str, str]) -> dict[str, Any]:
    errors = []
    for relp, expected in expected_hashes.items():
        p = path_root / relp
        if not p.is_file():
            errors.append(f"missing artifact {relp}")
        elif G.sha_file(p) != expected:
            errors.append(f"hash mismatch {relp}")
    return {"ok": not errors, "errors": errors}


# ---------------------------------------------------------------------------
# Live read-only probes on small in-memory fixtures (Python engine)
# ---------------------------------------------------------------------------

def _engine_imports():
    root = ROOT_DEFAULT
    if str(root / "mitsake") not in sys.path:
        sys.path.insert(0, str(root / "mitsake"))
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import Lexicon
    from scrabble_engine.board import Board
    from scrabble_engine.moves import Move, generate_plays
    from scrabble_engine.rules import Placement, score_placements, IllegalMove
    from scrabble_engine.tiles import Tile
    return Game, Lexicon, Board, Move, generate_plays, Placement, score_placements, IllegalMove, Tile


def live_tile_conservation() -> tuple[bool, dict]:
    Game, Lexicon, *_ = _engine_imports()
    g = Game.new(Lexicon(["CAT", "AT", "TA"], name="harness_small"), seed=7)
    state = g.to_dict()
    res = validate_tile_state(state)
    return res["ok"], {"errors": res["errors"][:8], "total": res["total"]}


def live_info_set_canonical() -> tuple[bool, dict]:
    Game, Lexicon, *_ = _engine_imports()
    g = Game.new(Lexicon(["CAT", "AT", "TA"], name="harness_small"), seed=11)

    def snap():
        pv = g.public_view(0)
        return {
            "board": [[None if c is None else c.token() for c in row] for row in pv.board.grid],
            "rack": [t.token() for t in pv.rack],
            "unseen": [[k, int(v)] for k, v in pv.unseen.items()],
            "opponent_rack_size": pv.opponent_rack_size, "bag_count": pv.bag_count,
            "scores": list(pv.scores), "player": pv.player,
            "endgame_mode": pv.endgame_mode, "consecutive_zeros": pv.consecutive_zeros,
        }
    s1 = _canon(snap())
    g.racks[1].reverse(); g.bag.reverse()
    s2 = _canon(snap())
    pv = g.public_view(0)
    order = list(pv.unseen.keys())
    res = validate_info_set_views([s1, s2], [order])
    return res["ok"], {"errors": res["errors"], "unseen_key_count": len(order)}


def live_atomic_exchange() -> tuple[bool, dict]:
    Game, Lexicon, Board, Move, generate_plays, Placement, score_placements, IllegalMove, Tile = _engine_imports()
    g = Game.new(Lexicon(["CAT", "AT", "TA"], name="harness_small"), seed=3)
    before = g.to_dict()
    rack_letters = {t.letter for t in g.racks[g.turn] if not t.is_blank}
    missing = next(ch for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if ch not in rack_letters)
    raised = False
    try:
        g.apply(Move(kind="exchange", exchange=(missing,)))
    except Exception:
        raised = True
    after = g.to_dict()
    res = validate_atomic_rollback(before, after, raised)
    return res["ok"], {"errors": res["errors"], "missing_letter": missing, "raised": raised}


def live_blank_scoring() -> tuple[bool, dict]:
    Game, Lexicon, Board, Move, generate_plays, Placement, score_placements, IllegalMove, Tile = _engine_imports()
    board = Board()
    lex = Lexicon(["CAT"], name="harness_small")
    placements = [Placement(7, 6, "C"), Placement(7, 7, "A", True), Placement(7, 8, "T")]
    scored = score_placements(board, placements, lex)
    expected = (REFERENCE_LETTER_VALUES["C"] + 0 + REFERENCE_LETTER_VALUES["T"]) * 2
    res = validate_blank_score(scored.score, expected)
    return res["ok"], {"errors": res["errors"], "actual": scored.score, "expected": expected}


@contextlib.contextmanager
def _temp_env(**kv):
    old = {k: os.environ.get(k) for k in kv}
    os.environ.update({k: str(v) for k, v in kv.items()})
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def live_small_movegen() -> tuple[bool, dict]:
    Game, Lexicon, Board, Move, generate_plays, Placement, score_placements, IllegalMove, Tile = _engine_imports()
    words = ["AT", "TA", "CAT", "ACT", "TAC"]
    lex = Lexicon(words, name="harness_small")
    rack = [Tile("C"), Tile("A"), Tile("T")]
    # Independent expected placements for empty board: every word using rack
    # covering center (7,7), with only center double-word premium in region.
    from collections import Counter
    rc = Counter("CAT")
    expected = []
    for w in words:
        if any(w.count(ch) > rc.get(ch, 0) for ch in set(w)):
            continue
        for direction in ("H", "V"):
            for start in range(0, 15 - len(w) + 1):
                cells = [(7, start + i) if direction == "H" else (start + i, 7) for i in range(len(w))]
                if (7, 7) not in cells:
                    continue
                placements = [(r, c, w[i], False) for i, (r, c) in enumerate(cells)]
                score = sum(REFERENCE_LETTER_VALUES[ch] for ch in w) * 2
                expected.append({"placements": placements, "score": score})
    with _temp_env(SCRABBLE_ENGINE="python", SCRABBLE_NATIVE="0"):
        actual = []
        for m in generate_plays(Board(), rack, lex):
            if m.kind != "play":
                continue
            actual.append({"placements": [(p.row, p.col, p.letter, p.is_blank) for p in m.placements],
                           "score": m.score})
    res = validate_movegen_fixture(actual, expected)
    return res["ok"], {"errors": res["errors"], "actual_count": len(actual), "expected_count": len(expected)}


# Registry of live-executable checks and metadata (item ids from remediation register).
LIVE_CHECKS: dict[str, dict[str, Any]] = {
    "tile_conservation": {"fn": live_tile_conservation, "item_ids": ["FOUND-INV-03"],
                          "depends_on": ["source", "config"],
                          "description": "Exact physical tile multiset at Game state boundary (independent distribution)."},
    "info_set_canonical": {"fn": live_info_set_canonical, "item_ids": ["FOUND-INFO-01"],
                           "depends_on": ["source", "config"],
                           "description": "Equivalent public views under permuted hidden rack/bag order serialize identically with sorted unseen keys."},
    "atomic_exchange": {"fn": live_atomic_exchange, "item_ids": ["FOUND-ATOM-02"],
                        "depends_on": ["source", "config"],
                        "description": "Rejected exchange leaves complete Game state/RNG unchanged."},
    "blank_scoring": {"fn": live_blank_scoring, "item_ids": ["FOUND-EVAL-05", "FOUND-MOVEGEN-09"],
                      "depends_on": ["source", "rules", "config"],
                      "description": "Blank scores 0 but word premium still multiplies (independent score)."},
    "small_movegen_reference": {"fn": live_small_movegen, "item_ids": ["FOUND-MOVEGEN-09"],
                                "depends_on": ["source", "rules", "config"],
                                "description": "Tiny empty-board lexicon/rack placement set and scores match independent enumerator."},
}

PURE_VALIDATORS = {
    "tile_conservation": validate_tile_state,
    "atomic_transition": validate_atomic_rollback,
    "info_set_canonical": validate_info_set_views,
    "legal_action_completeness": validate_movegen_fixture,
    "blank_and_scoring": validate_blank_score,
    "exact_proof_integrity": validate_exact_result_semantics,
    "transposition_key_sufficiency": validate_key_sufficiency,
    "deadline_compliance": validate_clock_contract,
    "config_isolation": validate_config_isolation,
    "native_python_parity": validate_native_python_parity,
    "evaluation_perspective": validate_evaluation_perspective,
    "artifact_provenance": validate_artifact_hashes,
}


def run_live(root: Path, write_records: bool = False, verification_dir: Path | None = None) -> dict[str, Any]:
    snap = G.build_current_snapshot(root)
    vdir = verification_dir or (root / "docs" / "research" / "foundation" / G.VERIFICATION_DIR_NAME)
    results = []
    for check_id, meta in LIVE_CHECKS.items():
        t0 = time.perf_counter()
        try:
            ok, evidence = meta["fn"]()
            status = "pass" if ok else "fail"
        except Exception as exc:
            status = "fail"
            evidence = {"error": f"{type(exc).__name__}: {exc}"}
        duration = round(time.perf_counter() - t0, 4)
        rec = {
            "schema": G.SCHEMA_VERIFICATION, "check_id": check_id, "status": status,
            "method": "live_read_only_small_fixture",
            "item_ids": meta["item_ids"], "depends_on": meta["depends_on"],
            "dependency_hashes": {d: snap["component_hashes"][d] for d in meta["depends_on"]},
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "duration_seconds": duration, "description": meta["description"],
            "evidence": evidence, "worktree_status": snap["worktree_status"],
            "git_head": snap["git"].get("head"),
            "native_source_newer_than_binary": snap["native_source_newer_than_binary"],
            "caveat": "Live small-fixture probe only; not a full engine suite or strength claim.",
        }
        results.append(rec)
        if write_records:
            G.write_json(vdir / f"{check_id}.json", rec)
    return {"schema": "mitsake-foundation-check-run/v1",
            "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "ok": all(r["status"] == "pass" for r in results),
            "fingerprint_sha256": snap["fingerprint_sha256"],
            "worktree_status": snap["worktree_status"],
            "native_source_newer_than_binary": snap["native_source_newer_than_binary"],
            "records": results}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("run")
    p.add_argument("--root", default=os.environ.get("MITSAKE_ROOT", str(ROOT_DEFAULT)))
    p.add_argument("--write-records", action="store_true")
    p.add_argument("--verification-dir", default=None)
    p.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd == "list":
        out = {"live_checks": {k: {kk: vv for kk, vv in v.items() if kk != "fn"} for k, v in LIVE_CHECKS.items()},
               "pure_validators": sorted(PURE_VALIDATORS), "reference_distribution_total": sum(REFERENCE_DISTRIBUTION.values())}
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            for k, v in out["live_checks"].items():
                print(f"{k}: {v['description']} items={v['item_ids']}")
            print("pure validators:", ", ".join(out["pure_validators"]))
        return 0
    root = Path(args.root).resolve()
    out = run_live(root, write_records=args.write_records, verification_dir=Path(args.verification_dir).resolve() if args.verification_dir else None)
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"live checks ok={out['ok']} fingerprint={out['fingerprint_sha256'][:12]} worktree={out['worktree_status']} native_binary_stale={out['native_source_newer_than_binary']}")
        for r in out["records"]:
            print(f"  {r['check_id']:26s} {r['status']:4s} ({r['duration_seconds']}s) {r['evidence']}")
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
