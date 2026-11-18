"""Seed-free one-root feasibility gate for the complete M726 evaluation path."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT, WORK = EXP / "M-726_retry1_runtime_probe.json", EXP / "M-726_retry1_runtime_probe.worker.json"
FRAME = range(7260101, 7260121)
SCAN_CAP, ROOT_CAP, RSS_CAP = 600.0, 180.0, 512 * 1024 * 1024
CONFIG = {"candidates": 6, "trials": 4, "exact_endgame": True, "rollout_depth": 1,
    "rollout_utility": "legacy", "reply_eval": "max_score",
    "reject_score_sacrifice_override": True, "candidate_pool": "equity"}
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))


class Captured(Exception):
    pass


class Capture:
    def __init__(self, game, search, profile): self.game, self.search, self.profile = game, search, profile
    def choose(self, view):
        from scrabble_engine.moves import generate_plays
        turn = len(self.game.history)
        if not self.game.over and 8 <= turn <= 40:
            legal = generate_plays(view.board, view.rack, view.lexicon)
            if 1 <= view.bag_count <= 80 and len(view.rack) == 7 and view.opponent_rack_size > 0 and 12 <= len(legal) <= 300:
                self.game.assert_tile_invariant()
                raise Captured({"source_seed": int(self.game.seed), "turn_index": turn,
                    "player": int(view.player), "search_seat": int(view.player), "opponent_profile": self.profile,
                    "scores": list(map(int, view.scores)), "consecutive_zeros": int(self.game.consecutive_zeros),
                    "board": [[None if c is None else c.token() for c in row] for row in self.game.board.grid],
                    "rack": sorted(t.token() for t in view.rack),
                    "unseen": {str(k): int(v) for k,v in sorted(view.unseen.items()) if v},
                    "opponent_rack_size": int(view.opponent_rack_size), "bag_count": int(view.bag_count),
                    "legal_count": len(legal)})
        return self.search.choose(view)


def worker():
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import GreedyAgent, RandomAgent, SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from m726_eval_root import evaluate_root
    lexicon = get_cached_lexicon(str(default_lexicon_path())); started = time.perf_counter()
    root = None; scanned = 0
    for seed in FRAME:
        ordinal = seed - FRAME.start; seat = ordinal % 2
        profile = "greedy" if ordinal // 2 % 2 == 0 else "random"
        game = Game.new(lexicon, seed=seed)
        search = SearchAgent(seed=seed, **CONFIG)
        opponent = GreedyAgent() if profile == "greedy" else RandomAgent(seed=seed*2+1)
        agents = [None, None]; agents[seat] = Capture(game, search, profile); agents[1-seat] = opponent
        try:
            while not game.over and len(game.history) < 120:
                game.apply(agents[game.turn].choose(game.public_view())); game.assert_tile_invariant()
        except Captured as hit:
            root = hit.args[0]; break
        scanned += 1
        if time.perf_counter()-started > SCAN_CAP: raise TimeoutError("M726 fixture scan exceeded 600 sec")
    if root is None: raise RuntimeError("M726 seed-free fixture frame had no eligible root")
    eval_start = time.perf_counter(); row = evaluate_root(root, lexicon); elapsed = time.perf_counter()-eval_start
    if row["calls"] != 640 or elapsed > ROOT_CAP: raise RuntimeError("M726 runtime/call gate failed")
    WORK.write_text(json.dumps({"status":"PASS", "fixture_seed":root["source_seed"],
        "turn":root["turn_index"], "search_seat":root["search_seat"],
        "opponent_profile":root["opponent_profile"], "games_scanned":scanned,
        "legal_count":root["legal_count"], "control_count":row["support_checks"]["control_action_count"],
        "treatment_count":row["support_checks"]["treatment_action_count"],
        "overlap_count":row["overlap_count"], "calls":row["calls"],
        "validation_worlds":len(row["validation_world_ids"]), "support_checks":row["support_checks"],
        "board_immutable":row["board_immutable"], "numeric_values_persisted":False,
        "root_seconds":elapsed, "fixture_scan_seconds":time.perf_counter()-started-elapsed},indent=2)+"\n",encoding="utf-8")


def main():
    if OUT.exists() or WORK.exists(): raise FileExistsError("refusing to overwrite M726 runtime artifacts")
    p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker"],cwd=ROOT)
    start=time.monotonic(); peak=0; failure=None
    try:
        import psutil
        proc=psutil.Process(p.pid)
        while p.poll() is None:
            try: peak=max(peak,proc.memory_info().rss)
            except psutil.Error: pass
            if peak>RSS_CAP: p.kill(); failure=f"worker RSS cap exceeded ({peak})"; break
            if time.monotonic()-start>SCAN_CAP+ROOT_CAP: p.kill(); failure="fixture plus root cap exceeded"; break
            time.sleep(.05)
        p.wait()
    except Exception:
        p.kill(); p.wait(); raise
    if failure is None and (p.returncode != 0 or not WORK.is_file()): failure=f"worker failed (exit={p.returncode})"
    if failure:
        report={"experiment":"M726","status":"FAIL_STOP","reason":failure,
            "elapsed_seconds":time.monotonic()-start,"peak_worker_rss_bytes":peak,
            "numeric_values_persisted":False,"target_seeds_reserved":False}
    else:
        report=json.loads(WORK.read_text(encoding="utf-8")); report.update({
            "peak_worker_rss_bytes":peak,"fixture_scan_cap_seconds":SCAN_CAP,
            "root_cap_seconds":ROOT_CAP,"rss_cap_bytes":RSS_CAP,"registered_total_calls_per_root":640})
    report["probe_sha256"]=hashlib.sha256(json.dumps(report,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    if failure: raise RuntimeError(f"M726 stops before source reservation: {failure}")


if __name__=="__main__":
    if "--worker" in sys.argv: worker()
    else: main()
