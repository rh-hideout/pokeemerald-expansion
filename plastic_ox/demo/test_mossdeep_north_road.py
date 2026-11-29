#!/usr/bin/env python3
"""Mossdeep -> Route 19 -> Saffron -> Route 34 -> Route 115, and back.

  Mossdeep north    <-> Route 19 south       open-sea seam (south_isles SEAMS)
  Route 19 gatehouse -> Saffron south door   Gate_SaffronCity_Route6_hns
  Saffron north door -> Route 34 gatehouse   Gate_SaffronCity_Route5_hns
  Route 34 north    <-> Route 115 south      tall-grass seam (SEAM_TRAILS)

Layouts: plastic_ox/alpha/mossdeep_north_road.py. Topology: region_v7.py.
Also checks both gate guards refuse the player before the Space Center.

Run:  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_mossdeep_north_road.py
"""
import test_region_walk as W

SHOTS = W.ROOT / 'plastic_ox/demo/shots/mossdeep_north_road'
SPACE = 'FLAG_POX_STORY_SPACE_CENTER'


def shot(g, name):
    SHOTS.mkdir(parents=True, exist_ok=True)
    g.fb.to_pil().convert('RGB').save(SHOTS / f'{name}.png')


def at(g):
    s = g.state()
    return W.current(g), s['x'], s['y']


def seam(g, direction, dest):
    source = W.current(g)
    sg, dg = W.GEOMETRY[source], W.GEOMETRY[dest]
    offset = next(c for c in W.MAPS[source]['connections'] if W.BYID[c['map']] == dest)['offset']

    def open_edge(x, y):
        ty = dg.h - 1 if direction == 'N' else 0
        edge = y == (0 if direction == 'N' else sg.h - 1)
        return edge and sg.passable(x, y, g.test_water) and dg.passable(x - offset, ty, g.test_water)
    W.navigate(g, open_edge)
    W.cross(g, direction, dest)
    print('PASS seam', source, '->', at(g), flush=True)


def warp(g, index):
    source = W.current(g)
    w = W.MAPS[source]['warp_events'][index]
    dest = W.BYID[w['dest_map']]
    if source.startswith('Gate_SaffronCity_'):
        # The guard's trigger line spans the hall, and the path finder never
        # crosses a trigger; walk the hall straight, as a player would.
        key = W.KEYS['N' if w['y'] < g.state()['y'] else 'S']
        for _ in range(12):
            if W.current(g) != source:
                break
            g.tap(key, hold=16, wait=24)
        assert W.current(g) == dest, ('gate room walk', source, at(g))
        g.frame(120)
        print('PASS door', source, index, '->', at(g), flush=True)
        return at(g)
    W.navigate(g, lambda x, y: abs(x - w['x']) + abs(y - w['y']) == 1)
    s = g.state()
    direction = next(k for k, (dx, dy) in W.DELTAS.items() if (s['x'] + dx, s['y'] + dy) == (w['x'], w['y']))
    W.cross(g, direction, dest)
    g.frame(60)
    print('PASS door', source, index, '->', at(g), flush=True)
    return at(g)


def northbound():
    g = W.setup(('MossdeepCity', 28, 17))
    g.test_water = True
    g.warp('MossdeepCity', 28, 17)
    g.frame(60)
    seam(g, 'N', 'Route19_Frlg')
    shot(g, '01_route19_from_mossdeep')
    warp(g, 0)                                   # Route 19 gatehouse
    assert W.current(g) == 'Gate_SaffronCity_Route6_hns'
    shot(g, '02_south_gate_room')
    name, x, y = warp(g, 0)                      # room -> Saffron's south door
    assert name == 'SaffronCity_hns' and y >= 45, (name, x, y)
    shot(g, '03_saffron_south')
    warp(g, 10)                                  # Saffron's north door
    assert W.current(g) == 'Gate_SaffronCity_Route5_hns'
    name, x, y = warp(g, 0)                      # room -> Route 34's gatehouse
    assert name == 'Route34_hns' and 64 <= y <= 67 and 29 <= x <= 34, (name, x, y)
    shot(g, '04_route34_gatehouse')
    # Route 34's north exit is tall grass on both sides of the seam.
    for xx in range(25, 29):
        assert W.BEHAVIORS[g.behavior_at(xx, 0)[0]] == 'MB_TALL_GRASS', ('route 34 edge', xx)
    seam(g, 'N', 'Route115')
    s = g.state()
    assert W.BEHAVIORS[g.behavior_at(s['x'], s['y'])[0]] == 'MB_TALL_GRASS', ('route 115 landing', s)
    shot(g, '05_route115_grass')
    return g


def southbound(g):
    seam(g, 'S', 'Route34_hns')
    w = W.MAPS['Route34_hns']['warp_events']
    door = next(i for i, e in enumerate(w) if e['dest_map'] == 'MAP_GATE_SAFFRON_CITY_ROUTE5_HNS')
    warp(g, door)
    name, _, y = warp(g, 1)                      # room bottom -> Saffron north door
    assert name == 'SaffronCity_hns' and y <= 7, (name, y)
    warp(g, 8)                                   # Saffron south door
    assert W.current(g) == 'Gate_SaffronCity_Route6_hns'
    name, x, y = warp(g, 1)                      # room bottom -> Route 19 gatehouse
    assert name == 'Route19_Frlg' and (x, y) in {(11, 5), (12, 5), (11, 6), (12, 6)}, (name, x, y)
    shot(g, '06_route19_gatehouse_exit')
    seam(g, 'S', 'MossdeepCity')
    shot(g, '07_mossdeep_from_route19')


def refused(room, entry):
    g = W.setup((room, *entry))
    g.flag(SPACE, False)
    g.warp(room, *entry)
    g.frame(90)
    for _ in range(4):
        g.tap(W.KEYS['N'], hold=24, wait=40)
        for _ in range(12):
            g.tap(W.K.KEY_A, hold=2, wait=10)
    g.frame(120)
    name, x, y = at(g)
    assert name == room and y >= 6, ('gate opened early', name, x, y)
    print('PASS', room, 'guard refuses before the Space Center', (x, y), flush=True)


if __name__ == '__main__':
    refused('Gate_SaffronCity_Route6_hns', (7, 8))
    refused('Gate_SaffronCity_Route5_hns', (7, 8))
    southbound(northbound())
    print('PASS Mossdeep -> Route 19 -> Saffron -> Route 34 -> Route 115 and back')
