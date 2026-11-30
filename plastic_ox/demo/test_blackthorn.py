#!/usr/bin/env python3
"""Blackthorn City: every front door opens, the Ice Path mouth leads into
METEOR FALLS, and Route 45 joins the south edge as a walk-across seam.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_blackthorn.py

Owned by plastic_ox/alpha/blackthorn.py (+ import_blackthorn_interiors.py).
Setup writes emulator RAM only (flags, position); never ROM or save files.
"""
import json
import re
from pathlib import Path

from pox_fixtures import game, shot as _shot

ROOT = Path(__file__).resolve().parents[2]
GROUPS = json.loads((ROOT / 'data/maps/map_groups.json').read_text())


def mapid(name):
    for i, group in enumerate(GROUPS['group_order']):
        if name in GROUPS[group]:
            return i, GROUPS[group].index(name)
    raise KeyError(name)


def where(g):
    st = g.state()
    return (st['group'], st['num']), (st['x'], st['y'])


def shot(g, name):
    _shot(g, 'blackthorn_' + name)


def go(g, direction, dest, timeout=900):
    """Hold a direction until the map is dest and the warp has finished."""
    g.walk(direction, expect_map=mapid(dest), timeout=timeout)
    assert g.wait_warp_complete(mapid(dest)), (direction, dest, where(g))
    g.frame(60)
    return where(g)[1]


def test_static_mart():
    text = (ROOT / 'data/maps/BlackthornCity_Mart_hns/scripts.inc').read_text()
    stock = re.findall(r'\.2byte (ITEM_\w+)', text)
    for item in ('ITEM_ULTRA_BALL', 'ITEM_MAX_POTION', 'ITEM_FULL_RESTORE', 'ITEM_MAX_REPEL'):
        assert item in stock, (item, stock)
    assert 'ITEM_POTION' not in stock and 'ITEM_POKE_BALL' not in stock, stock
    print('PASS: Blackthorn Mart sells late-game stock', stock, flush=True)


# (interior, Blackthorn door)
DOORS = [('BlackthornCity_House1_hns', (21, 39)), ('BlackthornCity_House2_hns', (36, 41)),
         ('BlackthornCity_House3_hns', (10, 49)), ('BlackthornCity_Mart_hns', (16, 48)),
         ('PokemonCenter_Johto_hns', (27, 48)), ('PlasticOx_ClairGym', (24, 26))]


def test_doors():
    g = game()
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    for room, (x, y) in DOORS:
        g.warp('BlackthornCity_hns', x, y + 1)
        g.frame(90)
        go(g, 'UP', room)
        shot(g, room)
        go(g, 'DOWN', 'BlackthornCity_hns')
        assert where(g)[1] in ((x, y), (x, y + 1)), (room, where(g))
        print(f'PASS: Blackthorn door ({x},{y}) -> {room} and back', flush=True)


def test_ice_mouth_to_meteor_falls():
    g = game()
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.warp('BlackthornCity_hns', 42, 23)
    g.frame(90)
    pos = go(g, 'UP', 'MeteorFalls_1F_1R')
    assert pos == (27, 18), pos
    shot(g, 'falls_stair')
    # Back out: the stair is a south arrow warp; step off and onto it again.
    g.walk('UP', target=(27, 17))
    pos = go(g, 'DOWN', 'BlackthornCity_hns')
    assert pos in ((42, 22), (42, 23)), pos
    shot(g, 'ice_mouth')
    print('PASS: Blackthorn ice-path mouth (42,22) <-> Meteor Falls east stair (27,18)', flush=True)


def test_route45_seam():
    g = game()
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.warp('BlackthornCity_hns', 21, 57)
    g.frame(90)
    pos = go(g, 'DOWN', 'Route45_hns')
    assert pos[1] <= 1, pos
    g.frame(30)
    shot(g, 'route45_top')
    pos = go(g, 'UP', 'BlackthornCity_hns')
    assert pos[1] >= 58, pos
    shot(g, 'south_edge')
    print('PASS: Blackthorn south edge <-> Route 45 north is a walk-across seam', pos, flush=True)


def test_route45_seam_closed():
    g = game()
    g.flag('FLAG_POX_STORY_SPACE_CENTER', False)
    g.warp('BlackthornCity_hns', 21, 57)
    g.frame(90)
    g.walk('DOWN', timeout=600)
    g.frame(240)
    for _ in range(6):
        g.tap(1)          # A: dismiss the refusal
        g.frame(30)
    m, pos = where(g)
    assert m == mapid('BlackthornCity_hns') and pos[1] <= 59, (m, pos)
    print('PASS: Route 45 seam refuses before the SPACE CENTER flag', pos, flush=True)


def test_gym_reachable():
    """Walk (no warps) from the Ice Path mouth to the gym door, through it,
    and across the gym floor to the tile in front of CLAIR."""
    from test_region_walk import navigate
    g = game()
    g.test_water = False
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.warp('BlackthornCity_hns', 42, 23)
    g.frame(90)
    navigate(g, lambda x, y: (x, y) == (24, 27))
    go(g, 'UP', 'PlasticOx_ClairGym')
    gym = json.loads((ROOT / 'data/maps/PlasticOx_ClairGym/map.json').read_text())
    clair = next(o for o in gym['object_events'] if o['script'] == 'Pox_Clair')
    target = (clair['x'], clair['y'] + 1)
    navigate(g, lambda x, y: (x, y) == target)
    shot(g, 'clair')
    print('PASS: gym door and CLAIR are reachable on foot from the Ice Path mouth', target, flush=True)


if __name__ == '__main__':
    test_static_mart()
    test_doors()
    test_ice_mouth_to_meteor_falls()
    test_route45_seam()
    test_route45_seam_closed()
    test_gym_reachable()
