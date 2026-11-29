#!/usr/bin/env python3
"""SEAFOAM ISLANDS end to end: the FireRed boulder puzzle, solved for real.

Fresh state (Route 20's transition resets the boulders), STRENGTH and SURF
keys only, wild encounters off. Every step is a real walk, push, fall or
surf in mGBA; nothing teleports inside the cave:

  ROUTE 20 (72,14), the CINNABAR-side door -> 1F west entrance (6,21)
  1F   push both boulders into their holes
  B1F  drop through (30,8), push that boulder on; ladder (31,4) up, round to
       (21,8), drop, push the other one on
  B2F  follow it down (23,8) and push it into the B3F hole; ladders round to
       B1F's (28,8) hole for the east one: both land on B3F and stop its current
  B3F  drop through (27,8) onto calm water, land at the stairs (20,10), push
       two of the four south-west boulders into the holes above B4F's current
  B4F  drop after them, surf to the ladder island, (15,9) back up to B3F
  B3F  surf the stopped channel to the east shore, ladder up (31,16)
  B2F/B1F/1F east ladders -> 1F east entrance (32,21) -> ROUTE 20 (60,8)

Fixture notes: the playtest save boots with SS TIDAL's cruise flag set (its
step budget would soft-lock a long walk), and the lead is given SURF.

Before the fix the CINNABAR door opened on 1F's east entrance, whose only
way on is B3F's running current with every boulder out of reach.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_seafoam_puzzle.py
"""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plastic_ox/demo'))

import test_warps_v1 as T  # noqa: E402
from walklib import K  # noqa: E402
from walk_leg1 import navigate  # noqa: E402
import walk_demo as W  # noqa: E402

GROUPS = json.loads((ROOT / 'data/maps/map_groups.json').read_text())
NAMES = {(i, j): n for i, k in enumerate(GROUPS['group_order']) for j, n in enumerate(GROUPS[k])}
ITEMS = (ROOT / 'include/constants/items.h').read_text()
DIRS = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}
KEYS = {'UP': K.KEY_UP, 'DOWN': K.KEY_DOWN, 'LEFT': K.KEY_LEFT, 'RIGHT': K.KEY_RIGHT}

g = None


def item_id(name):
    return int(re.search(rf'{name} = (\d+)', ITEMS)[1])


def where():
    s = g.state()
    return NAMES.get((s['group'], s['num'])), (s['x'], s['y'])


def expect(name, xy=None, what=''):
    m, p = where()
    if m != name or (xy is not None and p != tuple(xy)):
        g.shot('seafoam_puzzle_fail')
        raise AssertionError(f'{what}: expected {name} {xy}, at {m} {p}')


def settle(frames=150):
    g.frame(frames)


def face(direction):
    g.tap(KEYS[direction], hold=1, wait=8)


def idle(limit=60):
    """Advance text until no script runs and the field is unlocked."""
    for _ in range(limit):
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2 and not g.u8(g.syms['sLockFieldControls']):
            g.frame(10)
            return
        g.tap(K.KEY_B, hold=2, wait=20)
    raise AssertionError(('script never finished', where()))


def strength(direction):
    """Face the boulder and use STRENGTH on it (A, then YES)."""
    face(direction)
    for _ in range(30):
        g.tap(K.KEY_A, hold=2, wait=30)
        if g.flag('FLAG_SYS_USE_STRENGTH'):
            break
    idle()
    if not g.flag('FLAG_SYS_USE_STRENGTH'):
        g.shot('seafoam_strength_fail')
    assert g.flag('FLAG_SYS_USE_STRENGTH'), ('STRENGTH not in use', where())


def push(direction, times=1, what=''):
    """Gen 3 STRENGTH: the player walks in place and the boulder slides one
    tile per push; the player then steps into the gap for the next push."""
    dx, dy = DIRS[direction]
    px, py = where()[1]
    b = (px + dx, py + dy)
    assert b in W.object_tiles(g), (what, 'no boulder at', b, sorted(W.object_tiles(g)))
    for i in range(times):
        for _ in range(8):
            g.hold(KEYS[direction], 12)
            g.frame(20)
            if b not in W.object_tiles(g):
                break
        g.frame(30)
        if b in W.object_tiles(g):
            g.shot('seafoam_push_fail')
            raise AssertionError((what, 'push', i, 'boulder stuck at', b, where()))
        if i < times - 1:
            for _ in range(6):
                g.hold(KEYS[direction], 8)
                g.frame(10)
                if where()[1] == b:
                    break
            assert where()[1] == b, (what, 'follow', i, where())
        b = (b[0] + dx, b[1] + dy)
    g.frame(40)


def go(xy, what=''):
    avoid = set()
    for attempt in range(4):
        try:
            navigate(g, tuple(xy), frozenset(avoid))
            break
        except AssertionError as e:
            # A tile the BFS thinks open but the engine refuses (directional
            # collision it doesn't model): route round it.
            m = re.search(r'toward \((\d+), (\d+)\)', str(e))
            if m:
                avoid.add((int(m[1]), int(m[2])))
            print('   retry', what, where(), str(e)[:120], flush=True)
            g.frame(60)
            if attempt == 3:
                g.shot('seafoam_puzzle_fail')
                raise
    assert where()[1] == tuple(xy), (what, where())


def climb(xy, dest, what=''):
    """Walk beside a ladder / hole / door at xy, step onto it once, and expect dest."""
    here_map = where()[0]
    x, y = xy
    last = None
    for (nx, ny), d in (((x, y + 1), 'UP'), ((x - 1, y), 'RIGHT'), ((x + 1, y), 'LEFT'), ((x, y - 1), 'DOWN')):
        try:
            navigate(g, (nx, ny))
        except AssertionError as e:
            last = e
            continue
        if where() != (here_map, (nx, ny)):
            continue
        face(d)
        g.step_one_tile(d)
        settle(240)
        idle()
        expect(dest, None, what or f'{here_map} {xy}')
        return
    g.shot('seafoam_puzzle_fail')
    raise AssertionError((what, 'no approach to', xy, str(last)[:200]))


def step(direction, frames=150):
    g.step_one_tile(direction)
    settle(frames)


def surf(direction, what=''):
    face(direction)
    for _ in range(10):
        g.tap(K.KEY_A, hold=2, wait=30)
        if g.surfing():
            break
    g.frame(90)
    if not g.surfing():
        g.shot('seafoam_surf_fail')
    assert g.surfing(), (what, 'could not surf', where())


def swim_to(goal, what=''):
    """Surf (mounted) across open water, real strokes, onto goal (land ends it)."""
    assert g.surfing(), (what, 'not surfing', where())
    names = {(1, 0): 'RIGHT', (-1, 0): 'LEFT', (0, 1): 'DOWN', (0, -1): 'UP'}
    for _attempt in range(30):
        start = where()[1]
        if start == goal:
            return
        w, h = g.live_size()
        prev, todo = {start: None}, [start]
        while todo and goal not in prev:
            nxt = []
            for x, y in todo:
                for dx, dy in names:
                    n = (x + dx, y + dy)
                    if n in prev or not (0 <= n[0] < w and 0 <= n[1] < h):
                        continue
                    if n != goal and not (g.live_behavior(*n) in T.SURFACE_BEHAVIORS and g.grid_walkable(*n)[0]):
                        continue
                    prev[n] = (x, y)
                    nxt.append(n)
            todo = nxt
        if goal not in prev:
            g.shot('seafoam_puzzle_fail')
            raise AssertionError((what, 'no water route', start, goal))
        path, node = [], goal
        while prev[node] is not None:
            path.append(node)
            node = prev[node]
        for x, y in reversed(path):
            here = where()[1]
            g.step_one_tile(names[(x - here[0], y - here[1])])
            g.frame(10)
            if where()[1] != (x, y):
                g.frame(40)
                break
    if where()[1] != goal:
        g.shot('seafoam_puzzle_fail')
    assert where()[1] == goal, (what, 'stuck', where())
    g.frame(30)


def flag(name):
    return g.flag(name)


def main():
    global g
    g = T.make_playtest()
    g.core.set_keys(0)
    g.write(g.syms['sWildEncountersDisabled'], 1)
    g.flag('FLAG_POX_TRIGGERS_ENABLED', True)
    # The playtest save boots with SS TIDAL's cruise flag set; once its step
    # budget runs out every step re-runs the cruise script and soft-locks.
    g.flag('FLAG_SYS_CRUISE_MODE', False)
    for f in ('FLAG_POX_STOPPED_SEAFOAM_B3F_CURRENT', 'FLAG_POX_STOPPED_SEAFOAM_B4F_CURRENT'):
        g.flag(f, False)
    add = g.script_opcode('ScrCmd_additem')
    for key in ('ITEM_STRENGTH_KEY', 'ITEM_SURF_KEY'):
        g.run_bytecode(bytes([add]) + struct.pack('<HH', item_id(key), 1))
    # Anyone reaching SEAFOAM has crossed the sea: the lead knows SURF.
    ok, note = g.grant_surf_kit()
    assert ok, note

    ok, note = g.goto('Route20_Frlg', 72, 15)
    assert ok, note
    step('UP', 200)
    expect('SeafoamIslands_1F_Frlg', (6, 21), 'Cinnabar door')
    assert flag('FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_1') and not flag('FLAG_POX_HIDE_SEAFOAM_1F_BOULDER_1'), 'boulders not reset'
    print('  ok  ROUTE 20 (72,14) -> SEAFOAM 1F west entrance; boulders reset', flush=True)

    # 1F: boulder (22,12) -> hole (21,8); boulder (32,9) -> hole (30,8).
    go((23, 12), '1F b1'); strength('LEFT'); push('LEFT', 1, '1F b1 west')
    go((21, 13), '1F b1 below'); face('UP'); push('UP', 4, '1F b1 north')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B1F_BOULDER_1'), '1F boulder 1 did not fall'
    go((33, 9), '1F b2'); strength('LEFT'); push('LEFT', 2, '1F b2 west')
    go((30, 10), '1F b2 below'); face('UP'); push('UP', 1, '1F b2 north')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B1F_BOULDER_2'), '1F boulder 2 did not fall'
    print('  ok  1F: both boulders fall to B1F', flush=True)

    # East first: drop through (30,8) to B1F (29,8); boulder (30,8) -> hole (28,8).
    go((30, 9), '1F hole 2 approach'); step('UP', 240)
    expect('SeafoamIslands_B1F_Frlg', None, '1F hole (30,8)')
    go((31, 8), 'B1F b2'); strength('LEFT'); push('LEFT', 2, 'B1F b2')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B2F_BOULDER_2'), 'B1F boulder 2 did not fall'
    # Ladder (31,4) back to 1F's north-east, round to the first hole (21,8).
    climb((31, 4), 'SeafoamIslands_1F_Frlg', 'B1F (31,4)')
    go((21, 9), '1F hole 1 approach'); step('UP', 240)
    expect('SeafoamIslands_B1F_Frlg', None, '1F hole (21,8)')
    go((21, 8), 'B1F b1'); strength('RIGHT'); push('RIGHT', 1, 'B1F b1')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B2F_BOULDER_1'), 'B1F boulder 1 did not fall'
    print('  ok  B1F: both boulders fall to B2F', flush=True)

    # B2F middle: follow it down (23,8) -> B2F (22,7); boulder (22,8) -> hole (24,8).
    go((22, 8), 'B1F hole approach'); step('RIGHT', 240)
    expect('SeafoamIslands_B2F_Frlg', None, 'B1F hole (23,8)')
    go((21, 8), 'B2F b1'); strength('RIGHT'); push('RIGHT', 2, 'B2F b1')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_1'), 'B2F boulder 1 did not fall'
    # B2F east: ladder (7,4) up, B1F hole (28,8) -> B2F (29,8); boulder (30,8) -> hole (27,8).
    climb((7, 4), 'SeafoamIslands_B1F_Frlg', 'B2F (7,4)')
    climb((10, 6), 'SeafoamIslands_1F_Frlg', 'B1F (10,6)')
    climb((31, 4), 'SeafoamIslands_B1F_Frlg', '1F (31,4)')
    go((29, 8), 'B1F hole 2'); step('LEFT', 240)
    expect('SeafoamIslands_B2F_Frlg', None, 'B1F hole (28,8)')
    go((31, 8), 'B2F b2'); strength('LEFT'); push('LEFT', 3, 'B2F b2')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_2'), 'B2F boulder 2 did not fall'
    print('  ok  B2F: both boulders fall to B3F', flush=True)

    # B3F: drop through (27,8); the two boulders hold the current.
    go((28, 8), 'B2F hole (27,8)'); step('LEFT', 300)
    expect('SeafoamIslands_B3F_Frlg', None, 'B2F hole (27,8)')
    idle()
    assert flag('FLAG_POX_STOPPED_SEAFOAM_B3F_CURRENT'), 'B3F current still running'
    assert g.surfing(), ('landed off the water', where())
    print('  ok  B3F: the current is stopped; landed on calm water at', where()[1], flush=True)
    # Water (elevation 1) meets walkable elevation-3 land only at the foot of
    # the middle island's stairs (20..21,10), the east shore and a dead-end pocket.
    for shore in ((20, 10), (21, 10)):
        try:
            swim_to(shore, 'B3F water -> shore')
        except AssertionError as e:
            print('   shore', shore, 'no:', str(e)[:80], flush=True)
            continue
        if not g.surfing():
            break
    assert not g.surfing(), ('could not land from B3F water', where())
    print('  ok  B3F: landed at', where()[1], flush=True)
    # B3F south-west: boulder (6,17) -> hole (6,18); boulder (12,16) -> hole (9,18).
    go((6, 16), 'B3F west boulder'); strength('DOWN'); push('DOWN', 1, 'B3F b3')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B4F_BOULDER_1'), 'B3F boulder 3 did not fall'
    go((13, 17), 'B3F pocket'); push('UP', 2, 'B3F b6 out of the way')
    go((12, 15), 'B3F above b5'); push('DOWN', 1, 'B3F b5 down')
    go((13, 17), 'B3F right of b5'); push('LEFT', 3, 'B3F b5 west')
    go((10, 16), 'B3F filler'); push('LEFT', 1, 'B3F b4 aside')
    go((9, 16), 'B3F above hole'); push('DOWN', 1, 'B3F b5 into hole')
    assert not flag('FLAG_POX_HIDE_SEAFOAM_B4F_BOULDER_2'), 'B3F boulder 5 did not fall'
    print('  ok  B3F: two boulders fall to B4F', flush=True)

    # B4F: follow them down; the current there is stopped too.
    go((9, 17), 'B3F hole (9,18)'); step('DOWN', 300)
    expect('SeafoamIslands_B4F_Frlg', None, 'B3F hole (9,18)')
    idle()
    assert flag('FLAG_POX_STOPPED_SEAFOAM_B4F_CURRENT'), 'B4F current still running'
    print('  ok  B4F: the current is stopped; at', where()[1], 'surfing', g.surfing(), flush=True)
    if not g.surfing():
        surf('UP', 'B4F')
    swim_to((12, 12), 'B4F water -> ladder island')
    climb((15, 9), 'SeafoamIslands_B3F_Frlg', 'B4F (15,9)')

    # B3F: surf the calm channel to the east shore and climb out.
    go((20, 10), 'B3F stair foot'); surf('DOWN', 'B3F channel')
    swim_to((27, 11), 'B3F channel -> east shore')
    climb((31, 16), 'SeafoamIslands_B2F_Frlg', 'B3F (31,16)')
    climb((32, 14), 'SeafoamIslands_B1F_Frlg', 'B2F (32,14)')
    climb((28, 19), 'SeafoamIslands_1F_Frlg', 'B1F (28,19)')
    go((32, 21), '1F east entrance'); step('DOWN', 240)
    expect('Route20_Frlg', None, '1F east entrance')
    assert where()[1] in ((60, 8), (60, 9)), ('not at the (60,8) door', where())
    print('  ok  out through 1F east entrance -> ROUTE 20 (60,8): SEAFOAM crossed', flush=True)
    return 'PASS'



if __name__ == '__main__':
    print(main())
    sys.exit(0)
