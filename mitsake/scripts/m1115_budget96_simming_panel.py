"""Paired external screen of clock-safe budget96 versus the depth-one champion."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import statistics
from pathlib import Path

import m1099_simming_competitive_panel as previous
import scrabble_native


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = previous.EXP
LEDGER = previous.LEDGER
SEEDS = tuple(range(20301847, 20301859))
ARMS = ("champion", "budget96")
ID = "M1115"
PREFIX = EXP / ID
PREREG = EXP / "M1115_budget96_simming_preregistration.md"
FREEZE = EXP / "M1115_source_freeze.json"
SMOKE = EXP / "M1115_dev_summary.json"


class ClockedSearch(previous.M1099ClockedAgent):
    def choose(self, view):
        inner = self._inner_agent()
        if getattr(inner, "rollout_depth", None) != 2 or not hasattr(inner, "last_stats"):
            return super().choose(view)
        remaining = self.state["remaining"][self.player]
        inner.total_decision_deadline_ms = min(2500.0, max(100.0, remaining - 200.0))
        move = super().choose(view)
        stats = inner.last_stats
        if stats is not None:
            self.last_charge.update({
                "budget96_completed_trials": int(stats.depth2_trials_full),
                "budget96_fallback_trials": int(stats.depth2_trials_fallback_depth1),
                "budget96_root_visits": list(stats.depth2_candidate_visits),
                "budget96_decision_cap_ms": inner.total_decision_deadline_ms,
            })
        return move


def configure():
    panel = previous.panel
    panel._set_helper_env()
    panel._verify_assets()
    original = panel.play_search_vs_macondo

    def play(*args, **kwargs):
        if kwargs.get("search_rollout_depth") == 2:
            kwargs.update(total_decision_deadline_ms=2500.0,
                          search_decision_deadline_reserve_ms=100.0,
                          search_cooperative_movegen_deadline=True)
        return original(*args, **kwargs)

    panel.play_search_vs_macondo = play
    panel._ClockedAgent = ClockedSearch


def digest_file(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_manifest():
    panel = previous.panel
    paths = [Path(__file__), Path(previous.__file__), previous.PANEL_SCRIPT, PREREG]
    paths.extend(sorted((ROOT / "scrabble_engine").rglob("*.py")))
    paths.extend(sorted((ROOT / "scrabble_native" / "src").rglob("*.rs")))
    paths.extend([ROOT / "scrabble_native" / "Cargo.toml", ROOT / "scrabble_native" / "Cargo.lock"])
    paths.extend([panel.HELPER, panel.MACONDO_EXE, panel.NWL_KWG, panel.NWL_KLV2,
                  panel.MACONDO_DIR / "data" / "letterdistributions" / "english"])
    from scrabble_engine.lexicon import default_lexicon_path
    paths.append(default_lexicon_path())
    native_dir = Path(scrabble_native.__file__).parent
    native_binary = next(native_dir.glob("*.pyd"))
    paths.append(native_binary)
    return {str(path.resolve()): {"sha256": digest_file(path), "bytes": path.stat().st_size}
            for path in paths}


def seed_status(status: str):
    text = LEDGER.read_text(encoding="utf-8")
    pattern = re.compile(r"^\| 20301847 \| 12 \| 20301858 \| ([A-Z_]+) \| M1115 .*$", re.M)
    match = pattern.search(text)
    if not match:
        raise RuntimeError("registered M1115 block missing")
    expected = {"INVOKED_RETIRED": "RESERVED_NOT_INVOKED", "CONSUMED": "INVOKED_RETIRED"}[status]
    if match.group(1) != expected:
        raise RuntimeError(f"unexpected seed state {match.group(1)}")
    LEDGER.write_text(text[:match.start(1)] + status + text[match.end(1):], encoding="utf-8")


def summarize(rows, seeds):
    by_seed = {seed: {arm: [r for r in rows if r["seed"] == seed and r["arm"] == arm]
                      for arm in ARMS} for seed in seeds}
    for arms in by_seed.values():
        if any(len(games) != 2 or {r["search_seat"] for r in games} != {0, 1}
               for games in arms.values()):
            raise RuntimeError("incomplete paired cluster")
    delta = [statistics.mean(r["candidate_points"] for r in arms["budget96"])
             - statistics.mean(r["candidate_points"] for r in arms["champion"])
             for arms in by_seed.values()]
    rng = random.Random(11150001)
    bootstrap = sorted(statistics.mean(rng.choices(delta, k=len(delta))) for _ in range(20000))
    arm_results = {}
    for arm in ARMS:
        games = [r for r in rows if r["arm"] == arm]
        spreads = [r["spread_for_strength"] for r in games if r["spread_for_strength"] is not None]
        arm_results[arm] = {
            "wdl": {code: sum(r["result"] == code for r in games) for code in "WDL"},
            "score_rate": statistics.mean(r["candidate_points"] for r in games),
            "mean_spread_nonforfeit": statistics.mean(spreads) if spreads else None,
            "spread_games": len(spreads), "forfeits": sum(bool(r["forfeit"]) for r in games),
            "search_wall_ms": sum(r["clock_used_search_ms"] for r in games),
            "opponent_wall_ms": sum(r["clock_used_macondo_ms"] for r in games),
            "completed_depth2_trials": sum(r["budget96_completed_trials"] for r in games),
        }
    return {"status": "complete", "clusters": len(seeds), "games": len(rows), "arms": arm_results,
            "paired_score_rate_delta": statistics.mean(delta), "cluster_deltas": delta,
            "cluster_bootstrap_95_ci": [bootstrap[500], bootstrap[19500]]}


def run(seeds, label, formal: bool):
    game_path = EXP / f"{ID}_{label}_games.jsonl"
    turn_path = EXP / f"{ID}_{label}_turns.jsonl"
    summary_path = EXP / f"{ID}_{label}_summary.json"
    if any(path.exists() for path in (game_path, turn_path, summary_path)):
        raise RuntimeError("one-shot output already exists")
    configure()
    if formal:
        freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
        if (freeze["manifest"] != source_manifest() or freeze["seeds"] != list(SEEDS)
                or freeze["smoke_sha256"] != digest_file(SMOKE)):
            raise RuntimeError("source, seed or development smoke freeze mismatch")
        seed_status("INVOKED_RETIRED")
    results = []
    with game_path.open("x", encoding="utf-8") as games, turn_path.open("x", encoding="utf-8") as turns:
        for cluster_index, seed in enumerate(seeds):
            order = ARMS if cluster_index % 2 == 0 else tuple(reversed(ARMS))
            for seat in (cluster_index % 2, 1 - cluster_index % 2):
                for arm in order:
                    events = []
                    previous._progress_write(games, {"record_type": "game_started", "seed": seed, "seat": seat, "arm": arm})

                    def persist(event):
                        record = dict(event, experiment_id=ID, seed=seed, arm=arm, game_index=seat)
                        previous._progress_write(turns, record)
                        events.append(record)

                    row = previous.panel._play_game(arm, seed, seat, persist)
                    row.update(seed=seed, arm=arm, experiment_id=ID, turn_event_count=len(events),
                               turn_event_digest=hashlib.sha256("\n".join(json.dumps(e, sort_keys=True)
                                                                     for e in events).encode()).hexdigest(),
                               budget96_completed_trials=sum(e.get("budget96_completed_trials", 0) for e in events))
                    row.pop("turns", None)
                    audit = previous._audit_game(seed, row, events)
                    row["integrity_audit"] = audit
                    previous._progress_write(games, {"record_type": "game_completed", "row": row})
                    failed = [name for name, value in audit["checks"].items() if not value]
                    if failed:
                        raise RuntimeError(f"game {seed}/{seat}/{arm} integrity failed: {failed}")
                    results.append(row)
                    print(json.dumps({"games": len(results), "target": 4 * len(seeds), "seed": seed,
                                      "arm": arm, "result": row["result"], "trials": row["budget96_completed_trials"]}), flush=True)
    summary = summarize(results, seeds)
    if summary["arms"]["budget96"]["completed_depth2_trials"] <= 0:
        raise RuntimeError("budget96 failed activation gate")
    with summary_path.open("x", encoding="utf-8") as out:
        json.dump(summary, out, indent=2, allow_nan=False)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    if formal:
        seed_status("CONSUMED")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("smoke", "register", "formal"))
    args = parser.parse_args()
    if args.mode == "smoke":
        print(json.dumps(run((11159001,), "dev", False), indent=2))
    elif args.mode == "register":
        smoke = json.loads(SMOKE.read_text(encoding="utf-8"))
        if smoke["status"] != "complete" or smoke["arms"]["budget96"]["completed_depth2_trials"] <= 0:
            raise RuntimeError("invalid smoke result")
        text = LEDGER.read_text(encoding="utf-8")
        ranges = [(int(first), int(last)) for first, last in
                  re.findall(r"^\| (\d+) \| \d+ \| (\d+) \| [A-Z_]+ \|", text, re.M)]
        if any(first <= SEEDS[-1] and last >= SEEDS[0] for first, last in ranges):
            raise RuntimeError("seed block overlaps a registered range")
        if any(str(seed) in text for seed in SEEDS):
            raise RuntimeError("seed block is not fresh")
        table_end = re.search(r"^\| 20301827 \| 20 \| 20301846 \| CONSUMED \| M1099 .*$", text, re.M)
        if table_end is None:
            raise RuntimeError("current lifecycle table anchor missing")
        with FREEZE.open("x", encoding="utf-8") as out:
            json.dump({"seeds": SEEDS, "manifest": source_manifest(), "smoke_sha256": digest_file(SMOKE)}, out, indent=2)
            out.write("\n")
        row = "\n| 20301847 | 12 | 20301858 | RESERVED_NOT_INVOKED | M1115 clock-safe budget96 and champion vs pinned SIMMING phase-aware, 12 paired clusters / 48 games, W/D primary, 60s cumulative cap, M1038 held; M1115_budget96_simming_preregistration.md |"
        LEDGER.write_text(text[:table_end.end()] + row + text[table_end.end():], encoding="utf-8")
        print("M1115 registered; formal seeds remain sealed.")
    else:
        print(json.dumps(run(SEEDS, "formal", True), indent=2))


if __name__ == "__main__":
    main()
