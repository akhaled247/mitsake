"""M-926 preregistered public-position endgame search diagnostic."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import types

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'mitsake'))
os.environ['SCRABBLE_NATIVE'] = '0'
from scrabble_engine import endgame
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays, pass_move

OUT = REPO / 'ai-vault-scrabble/AI_Vault/experiments/M-926'
LEXICON = REPO / 'mitsake/lexicons/nwl23.txt'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def alarm(*_):
    raise TimeoutError('60 second solve cap')


def reference(game, *, node_limit=100_000):
    """Full minimax without alpha-beta or bound caching."""
    root = game.turn
    memo = {}
    nodes = 0

    def value(state):
        nonlocal nodes
        nodes += 1
        if nodes > node_limit:
            raise TimeoutError('100000 node reference cap')
        key = endgame._state_key(state, root)
        if key in memo:
            return memo[key]
        if state.over:
            answer = state.scores[root] - state.scores[1-root]
        else:
            vals = []
            for move in generate_plays(state.board, tuple(state.racks[state.turn]), state.lexicon) + [pass_move()]:
                child = endgame._clone_for_search(state)
                child.apply(move)
                vals.append(value(child))
            answer = (max if state.turn == root else min)(vals)
        memo[key] = answer
        return answer

    return value, lambda: nodes


def run():
    if (OUT / 'freeze.json').exists():
        raise RuntimeError('diagnostic already frozen; preserve prior run')
    baseline_bytes = subprocess.check_output(['git', 'show', 'HEAD:mitsake/scrabble_engine/endgame.py'], cwd=REPO)
    baseline = types.ModuleType('scrabble_engine._m926_baseline')
    baseline.__package__ = 'scrabble_engine'
    sys.modules[baseline.__name__] = baseline
    exec(compile(baseline_bytes, '<frozen baseline>', 'exec'), baseline.__dict__)
    fixtures, seen, inputs = [], set(), {}
    for path in sorted((REPO / 'ai-vault-scrabble/AI_Vault/experiments/M-916/data').glob('*/*/turns.jsonl')):
        raw = path.read_bytes()
        inputs[str(path.relative_to(REPO))] = digest(raw)
        for ordinal, line in enumerate(raw.splitlines()):
            event = json.loads(line)
            view = event.get('public_view_before')
            if not view or view['bag_count'] != 0:
                continue
            if not view['rack'] or not view['opponent_rack_size'] or len(view['rack']) + view['opponent_rack_size'] > 6:
                continue
            key = digest(json.dumps(view, sort_keys=True).encode())
            if key not in seen and len(fixtures) < 4:
                seen.add(key)
                fixtures.append({'source': str(path.relative_to(REPO)), 'ordinal': ordinal, 'sha256': key, 'view': view})
    (OUT / 'baseline_endgame.py.txt').write_bytes(baseline_bytes)
    (OUT / 'fixtures.json').write_text(json.dumps(fixtures, indent=2) + '\n')
    freeze = {'baseline': digest(baseline_bytes), 'corrected': digest(Path(endgame.__file__).read_bytes()),
              'script': digest(Path(__file__).read_bytes()), 'lexicon': digest(LEXICON.read_bytes()),
              'preregistration': digest((OUT / 'preregistration.md').read_bytes()),
              'fixtures': digest((OUT / 'fixtures.json').read_bytes()), 'inputs': inputs,
              'backend': 'Python', 'fixture_count': len(fixtures)}
    (OUT / 'freeze.json').write_text(json.dumps(freeze, indent=2) + '\n')
    lexicon = get_cached_lexicon(str(LEXICON))
    signal.signal(signal.SIGALRM, alarm)
    records = []
    for i, fixture in enumerate(fixtures):
        game = endgame.game_from_public_view(deserialize_view(fixture['view'], lexicon))
        row = {'fixture': fixture['sha256'], 'arms': {}}
        for name, solver in ([('baseline', baseline.solve_exact), ('corrected', endgame.solve_exact)] if i % 2 == 0 else [('corrected', endgame.solve_exact), ('baseline', baseline.solve_exact)]):
            started = time.perf_counter()
            signal.alarm(60)
            try:
                result = solver(game)
                row['arms'][name] = {'status': 'completed', 'spread': result.score_diff, 'nodes': result.nodes}
                # Preserve the actual move for independent utility evaluation.
                row['arms'][name]['move'] = result.move
            except TimeoutError as exc:
                row['arms'][name] = {'status': 'capped', 'reason': str(exc)}
            finally:
                signal.alarm(0)
            row['arms'][name]['elapsed_s'] = time.perf_counter() - started
        started = time.perf_counter()
        signal.alarm(60)
        try:
            value, nodes = reference(game)
            exact = value(game)
            row['reference_spread'] = exact
            for arm in row['arms'].values():
                move = arm.pop('move', None)
                if move is not None:
                    child = endgame._clone_for_search(game)
                    child.apply(move)
                    arm['selected_utility'] = value(child)
                    arm['correct'] = arm['spread'] == exact and arm['selected_utility'] == exact
            row['reference_nodes'] = nodes()
            row['status'] = 'complete'
        except TimeoutError as exc:
            row['status'] = 'reference_capped'
            row['reason'] = str(exc)
        finally:
            signal.alarm(0)
        for arm in row['arms'].values():
            arm.pop('move', None)
        row['reference_elapsed_s'] = time.perf_counter() - started
        records.append(row)
        (OUT / 'results.json').write_text(json.dumps(records, indent=2) + '\n')
        print(json.dumps(row), flush=True)
        if row['arms']['corrected'].get('correct') is False:
            raise RuntimeError('corrected solver disagrees; stop')
    print(json.dumps({'fixture_count': len(fixtures), 'status': 'finished' if fixtures else 'ineligible'}))


if __name__ == '__main__':
    run()
