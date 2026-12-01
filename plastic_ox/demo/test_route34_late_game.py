#!/usr/bin/env python3
"""Saffron's north road: Saffron -> Route 34 -> Route 115 -> Meteor Falls -> Blackthorn.

Route 34 replaced the empty Route 5: Saffron's north gatehouse (region_v7.py
GATE_ROOMS saffron_route34) opens on Route 34's bottom gatehouse, and Route
34's north grass is a seam onto Route 115 (SEAM_TRAILS route34_route115). This walks the whole road with ordinary D-pad movement, plus
Surf on Route 115 as a player would. It also checks that the Saffron north gate
stays shut before the Space Center, and that Route 116's old door into Route 34
is gone.

Run:  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_route34_late_game.py
"""
import test_region_walk as W
from walklib import K


def port(g, key):
    p = W.PORTS[key]
    assert W.current(g) == p['source'], (W.current(g), key)
    W.navigate(g, lambda x, y: (x, y) == tuple(p['approach']))
    W.cross(g, p['direction'], p['destination'])
    print('PASS crossed', key, '->', W.current(g), flush=True)


def closed_gate():
    room = 'Gate_SaffronCity_Route5_hns'
    g = W.setup((room, 7, 8))
    g.flag('FLAG_POX_STORY_SPACE_CENTER', False)
    g.warp(room, 7, 8)
    g.frame(60)
    for _ in range(3):
        g.tap(K.KEY_UP, hold=24, wait=60)
        for _ in range(20):
            g.tap(K.KEY_A, hold=2, wait=10)
    g.frame(240)
    assert W.current(g) == room and g.state()['y'] >= 6, ('north gate opened early', W.current(g), g.state())
    print('PASS north gate closed before the Space Center', flush=True)
    # After the Space Center, the SILPH scientist still holds the road until
    # GIOVANNI is beaten.
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.flag('FLAG_POX_HIDE_SILPH_GIOVANNI', False)
    g.warp(room, 7, 8)
    g.frame(60)
    for _ in range(3):
        g.tap(K.KEY_UP, hold=24, wait=60)
        for _ in range(20):
            g.tap(K.KEY_A, hold=2, wait=10)
    g.frame(240)
    assert W.current(g) == room and g.state()['y'] >= 6, ('north gate opened before GIOVANNI', W.current(g), g.state())
    print('PASS north gate closed until GIOVANNI is beaten', flush=True)


def no_route116_door():
    d = W.MAPS['Route116']
    assert not any(c['map'] == 'MAP_ROUTE34_HNS' for c in d['connections'])
    assert not any(w['dest_map'] == 'MAP_ROUTE34_HNS' for w in d['warp_events'])
    print('PASS Route 116 has no door into Route 34', flush=True)


def walk():
    g = W.setup(('SaffronCity_hns', 16, 23))
    g.test_water = True
    g.flag('FLAG_POX_HIDE_SILPH_GIOVANNI', True)
    g.warp('SaffronCity_hns', 16, 23)
    g.frame(60)
    for index in (10, 0):                        # Saffron north door, then the room's
        w = W.MAPS[W.current(g)]['warp_events'][index]
        W.navigate(g, lambda x, y: abs(x - w['x']) + abs(y - w['y']) == 1)
        s = g.state()
        d = next(k for k, (dx, dy) in W.DELTAS.items() if (s['x'] + dx, s['y'] + dy) == (w['x'], w['y']))
        W.cross(g, d, W.BYID[w['dest_map']])
        g.frame(60)
    assert W.current(g) == 'Route34_hns', W.current(g)
    print('PASS Saffron north gate -> Route 34', flush=True)
    W.navigate(g, lambda x, y: y == 0 and 25 <= x <= 28)
    W.cross(g, 'N', 'Route115')
    print('PASS Route 34 grass -> Route 115', flush=True)
    w = W.MAPS['Route115']['warp_events'][0]          # Meteor Falls mouth
    W.navigate(g, lambda x, y: abs(x - w['x']) + abs(y - w['y']) == 1)
    for key in (K.KEY_UP, K.KEY_RIGHT, K.KEY_LEFT, K.KEY_DOWN):
        if W.current(g) != 'Route115':
            break
        g.tap(key, hold=24, wait=200)
    assert W.current(g) == 'MeteorFalls_1F_1R', W.current(g)
    print('PASS entered Meteor Falls', flush=True)
    w = W.MAPS['MeteorFalls_1F_1R']['warp_events'][0]   # east stair -> Ice Path mouth
    W.navigate(g, lambda x, y: (x, y) == (w['x'], w['y'] - 1))
    W.cross(g, 'S', 'BlackthornCity_hns')
    assert W.current(g) == 'BlackthornCity_hns'
    s = g.state()
    assert (s['x'], s['y']) in ((42, 22), (42, 23)), s


if __name__ == '__main__':
    no_route116_door()
    closed_gate()
    walk()
    print('PASS Saffron -> Route 34 -> Route 115 -> Meteor Falls -> Blackthorn')
