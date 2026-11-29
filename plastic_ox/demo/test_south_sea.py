#!/usr/bin/env python3
"""The southern sea is open water: CINNABAR -> ROUTE 20 -> SEAFOAM -> MOSSDEEP.

Static part (no ROM): the four map connections south_isles.SEAMS declares are
in the map JSON, nothing still names the retired cinnabar_sea / sea_mossdeep
portals, every Pokemon Mansion and Seafoam floor has its own UUBL-or-lower
table (of those floors, CHANSEY lives on Seafoam B4F only), and every ROUTE 20 / 21 trainer stands on
its map once, as a sight trainer whose party is in trainers.party.

Emulator part (mGBA, needs pokeemerald.gba), with BLAINE unbeaten and the
Mansion unread, so nothing is story-gated:
  * ROUTE 20's live grid: the CINNABAR and MOSSDEEP sides never meet, so
    SEAFOAM cannot be surfed around;
  * the whole trip for real: Surf off CINNABAR's quay across the seam, swim to
    the (72,14) door, get turned back by the warden without STRENGTH, enter
    with the STRENGTH KEY at SEAFOAM 1F's west entrance (where FireRed's
    boulder puzzle starts; test_seafoam_puzzle.py solves it), leave by its
    east entrance at (60,8), swim to the east edge and across into MOSSDEEP;
  * the MOSSDEEP seam on three lanes both ways, and the trip back;
  * one trainer on each of ROUTE 21 North / South and two on ROUTE 20
    starts a battle under its own trainer id.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_south_sea.py [--static]
"""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plastic_ox/demo'))
sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))
sys.path.insert(0, str(ROOT / 'plastic_ox/tools'))

import south_isles as S  # noqa: E402

MAP_DIR = {'MAP_CINNABAR_ISLAND': 'CinnabarIsland_Frlg', 'MAP_ROUTE20': 'Route20_Frlg', 'MAP_MOSSDEEP_CITY': 'MossdeepCity'}
TIERS = ['LC', 'PU', 'NU', 'RU', 'UU', 'UUBL']


def load(name):
    return json.loads((ROOT / f'data/maps/{name}/map.json').read_text())


def trainer_ids():
    text = (ROOT / 'include/constants/opponents.h').read_text()
    return {m[1]: int(m[2]) for m in re.finditer(r'#define (TRAINER_\w+)\s+(\d+)\s*$', text, re.M)}


def static_checks():
    import pox_progression as P
    for name, direction, other, offset in S.SEAMS:
        conns = [c for c in load(name)['connections'] if c['map'] == other]
        assert conns == [dict(map=other, offset=offset, direction=direction)], (name, conns)
        back = {'left': 'right', 'right': 'left'}[direction]
        mine = next(n for n, d, o, _ in S.SEAMS if n == MAP_DIR[other] and d == back)
        assert mine, (name, other)
    for path in list((ROOT / 'data/maps').glob('*/map.json')) + list((ROOT / 'data/scripts').glob('*.inc')):
        assert not re.search(r'PoxRegion_(cinnabar_sea|sea_mossdeep)', path.read_text()), path
    print('  ok  Cinnabar <-> Route 20 <-> Mossdeep are map connections; the old portals are gone')

    enc = json.loads((ROOT / 'src/data/wild_encounters.json').read_text())['wild_encounter_groups'][0]['encounters']
    chansey = set()
    for mapname, (label, *_rest) in S.CAVES.items():
        entries = [e for e in enc if e['map'] == mapname]
        assert len(entries) == 1 and entries[0]['base_label'] == label, (mapname, [e['base_label'] for e in entries])
        for field in ('land_mons', 'water_mons', 'fishing_mons'):
            for m in entries[0].get(field, {}).get('mons', []):
                tier = P.tier_of(m['species'])
                # MAGIKARP is gated as OU only so it can't become GYARADOS
                # early; the Old Rod slot is always MAGIKARP (south_isles.SEA_FISHING).
                assert m['species'] == 'SPECIES_MAGIKARP' or tier in TIERS or tier in ('NONE', None, ''), (mapname, m['species'], tier)
                assert m['max_level'] <= P.cap_at('mossdeep'), (mapname, m)
                if m['species'] == 'SPECIES_CHANSEY':
                    chansey.add(mapname)
    assert chansey == {'MAP_SEAFOAM_ISLANDS_B4F'}, chansey
    assert 'gPoxUUBLPokemonMansion#' in next(c for c in P.CHECKPOINTS if c[0] == 'mossdeep')[3]
    print(f'  ok  {len(S.CAVES)} Mansion / Seafoam floors carry their own tables, UUBL at most; CHANSEY on Seafoam B4F')

    party = (ROOT / 'src/data/trainers.party').read_text()
    for name, (_source, _offset, trainers) in S.SEA_TRAINERS.items():
        objs = load(name)['object_events']
        for trainer, _stem in trainers:
            mine = [o for o in objs if o['script'] == S.trainer_label(trainer)]
            assert len(mine) == 1 and mine[0]['trainer_type'] == 'TRAINER_TYPE_NORMAL', (name, trainer, mine)
            assert f'=== {trainer} ===' in party, trainer
    print('  ok  Routes 20 and 21 carry their trainers')


def emulator_checks():
    import test_warps_v1 as T
    from walklib import K
    from test_kanto_uu_encounters import enemy, sp_id

    def ids_species(name):
        return sp_id(name[len('SPECIES_'):])

    ids = trainer_ids()
    all_trainers = [t for _s, _o, ts in S.SEA_TRAINERS.values() for t, _ in ts]
    surf_flag = 1 << 3  # PLAYER_AVATAR_FLAG_SURFING

    g = T.make_playtest()
    g.core.set_keys(0)
    for flag in ('FLAG_BADGE05_GET', 'FLAG_POX_MANSION_KEY', 'FLAG_POX_STORY_MANSION'):
        g.flag(flag, False)
    g.flag('FLAG_POX_TRIGGERS_ENABLED', True)
    g.write(g.syms['sWildEncountersDisabled'], 1)

    def beaten(trainers, value=True):
        for t in trainers:
            g.flag(0x500 + ids[t], value)

    def where():
        st = g.state()
        return T.MAP_NAMES.get((st['group'], st['num'])) if hasattr(T, 'MAP_NAMES') and T.MAP_NAMES else None, (st['x'], st['y'])

    def map_key():
        st = g.state()
        return st['group'], st['num']

    groups = json.loads((ROOT / 'data/maps/map_groups.json').read_text())
    key_of = {n: (i, j) for i, k in enumerate(groups['group_order']) for j, n in enumerate(groups[k])}

    def surf_at(name, x, y):
        ok, note = g.goto(name, x, y)
        assert ok, (name, x, y, note)
        g.write(g.syms['gPlayerAvatar'], g.u8(g.syms['gPlayerAvatar']) | surf_flag)
        g.frame(30)

    def stroke(direction, want_map, want_xy):
        ok, before, after = g.step_one_tile(direction)
        g.frame(120)
        st = g.state()
        assert (st['group'], st['num']) == key_of[want_map] and (st['x'], st['y']) == want_xy, \
            (direction, before, st, want_map, want_xy)
        assert g.u32(g.syms['gBattleTypeFlags']) == 0, 'a battle started on the crossing'

    beaten(all_trainers)
    strength_key = int(re.search(r'ITEM_STRENGTH_KEY = (\d+)', (ROOT / 'include/constants/items.h').read_text())[1])

    def swim(tx, ty, what):
        """Surf (already mounted) along open water only, real steps, then
        take the last step onto (tx,ty) (land dismounts, water stays on).
        A wandering swimmer in the way is routed around."""
        assert g.surfing(), (what, 'not surfing')
        goal, avoid = (tx, ty), set()
        w, h = g.live_size()
        names = {(1, 0): 'RIGHT', (-1, 0): 'LEFT', (0, 1): 'DOWN', (0, -1): 'UP'}
        for _attempt in range(40):
            st = g.state()
            start = (st['x'], st['y'])
            if start == goal:
                return
            prev, todo = {start: None}, [start]
            while todo and goal not in prev:
                nxt = []
                for x, y in todo:
                    for dx, dy in names:
                        n = (x + dx, y + dy)
                        if n in prev or n in avoid or not (0 <= n[0] < w and 0 <= n[1] < h):
                            continue
                        if n != goal and not (g.live_behavior(*n) in T.SURFACE_BEHAVIORS and g.grid_walkable(*n)[0]):
                            continue
                        prev[n] = (x, y)
                        nxt.append(n)
                todo = nxt
            assert goal in prev, (what, 'no open-water route', start, goal)
            path, node = [], goal
            while prev[node] is not None:
                path.append(node)
                node = prev[node]
            avoid = set()
            for x, y in reversed(path):
                here = g.state()
                g.step_one_tile(names[(x - here['x'], y - here['y'])])
                g.frame(8)
                assert g.u32(g.syms['gBattleTypeFlags']) == 0, ('a battle started', what, g.state())
                st = g.state()
                if (st['x'], st['y']) != (x, y):
                    avoid = {(x, y)}
                    g.frame(60)
                    break
        st = g.state()
        if (st['x'], st['y']) != goal:
            g.shot('south_sea_stuck')
        assert (st['x'], st['y']) == goal, (what, 'stuck', st)

    dirs = {(1, 0): 'RIGHT', (-1, 0): 'LEFT', (0, 1): 'DOWN', (0, -1): 'UP'}

    def walk(tx, ty, what):
        """Walk on land (real steps) to (tx,ty)."""
        assert not g.surfing(), (what, 'surfing')
        st = g.state()
        start, goal = (st['x'], st['y']), (tx, ty)
        w, h = g.live_size()
        prev, todo = {start: None}, [start]
        while todo and goal not in prev:
            nxt = []
            for x, y in todo:
                for dx, dy in dirs:
                    n = (x + dx, y + dy)
                    if n in prev or not (0 <= n[0] < w and 0 <= n[1] < h):
                        continue
                    if g.live_passable(n[0], n[1], False, g.grid_walkable(x, y)[1]):
                        prev[n] = (x, y)
                        nxt.append(n)
            todo = nxt
        assert goal in prev, (what, 'no land route', start, goal)
        path, node = [], goal
        while prev[node] is not None:
            path.append(node)
            node = prev[node]
        for x, y in reversed(path):
            here = g.state()
            g.step_one_tile(dirs[(x - here['x'], y - here['y'])])
            g.frame(8)
            st = g.state()
            assert (st['x'], st['y']) == (x, y), (what, 'stuck', st)

    def to_sea(shore, facing, what):
        walk(*shore, what)
        ok, note = g.mount_surf(facing)
        assert ok and g.surfing(), (what, note, g.state())

    def enter(direction, want_map, want_xy, what):
        outcome, landed, _facing, _rest = g.step_into(direction, expect_key=key_of[want_map])
        g.frame(60)
        assert outcome == 'warped' and map_key() == key_of[want_map], (what, outcome, landed, g.state())
        assert (landed['x'], landed['y']) == want_xy if isinstance(landed, dict) else tuple(landed[:2]) == want_xy, \
            (what, landed)

    # 1. The live grid of ROUTE 20: from the CINNABAR edge, no swim and no walk
    # reaches the MOSSDEEP edge, and each side reaches exactly one Seafoam door.
    # Moves allowed: same elevation, a 0/15 tile, or water (1) <-> ground (3),
    # a superset of what the engine allows, so "unreachable" is a proof.
    ok, note = g.goto('Route20_Frlg', 71, 16)
    assert ok, note
    w, h = g.live_size()
    cells = {}
    for y in range(h):
        for x in range(w):
            if g.live_passable(x, y, True):
                cells[(x, y)] = g.grid_walkable(x, y)[1]

    def link(a, b):
        ea, eb = cells[a], cells[b]
        return ea == eb or ea in (0, 15) or eb in (0, 15) or {ea, eb} == {1, 3}

    def flood(start):
        seen, todo = {start}, [start]
        while todo:
            x, y = todo.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in cells and n not in seen and link((x, y), n):
                    seen.add(n)
                    todo.append(n)
        return seen

    m = 0  # live-grid helpers take map coordinates
    west = flood((m + 0, m + 10))
    east = flood((m + 119, m + 10))
    assert not west & east, 'ROUTE 20: the two edges meet: Seafoam can be surfed around'
    assert (m + 72, m + 15) in west and (m + 60, m + 9) not in west, 'west side must reach only the (72,14) door'
    assert (m + 60, m + 9) in east and (m + 72, m + 15) not in east, 'east side must reach only the (60,8) door'
    print('  ok  ROUTE 20 live grid: the CINNABAR and MOSSDEEP sides never meet; each reaches one Seafoam door')

    # 2. The trip for real: CINNABAR's quay, a real Surf mount, across the seam,
    # swim to the door's rock and walk up to it.
    ok, note = g.goto('CinnabarIsland_Frlg', 22, 10)
    assert ok, note
    g.grant_surf_kit()
    ok, note = g.mount_surf('RIGHT')
    assert ok and g.surfing(), note
    st = g.state()
    assert (st['x'], st['y']) == (23, 10), st
    stroke('RIGHT', 'Route20_Frlg', (0, 10))
    g.shot('south_sea_route20_west_edge')
    stroke('LEFT', 'CinnabarIsland_Frlg', (23, 10))
    g.shot('south_sea_cinnabar_edge')
    stroke('RIGHT', 'Route20_Frlg', (0, 10))
    print('  ok  CINNABAR <-> ROUTE 20 by Surf across the seam, BLAINE unbeaten')

    # The warden: no STRENGTH (no key, no party move) and he turns the player back.
    g.release_scripts()
    g.run_bytecode(bytes([g.script_opcode('ScrCmd_removeitem')]) + struct.pack('<HH', strength_key, 99))
    holder = g.fieldmove_holder(3)  # FIELD_MOVE_STRENGTH
    assert holder == 6, ('fixture party knows STRENGTH', holder)  # PARTY_SIZE: nobody
    swim(72, 16, 'Cinnabar edge -> the rock below the Seafoam door')
    assert not g.surfing(), 'still surfing on the rock'
    g.shot('south_sea_route20_door_rock')
    g.step_one_tile('UP')
    # B closes the warden's message; A would accept the Surf prompt facing
    # the water once he has walked the player back down.
    for _ in range(40):
        g.tap(K.KEY_B, hold=2, wait=10)
    g.frame(120)
    st = g.state()
    assert map_key() == key_of['Route20_Frlg'] and (st['x'], st['y']) == (72, 16), \
        ('warden did not turn the player back', st)
    g.shot('south_sea_seafoam_warden_blocks')
    print('  ok  ROUTE 20 Seafoam door: the warden turns the player back without STRENGTH')
    g.release_scripts()
    g.run_bytecode(bytes([g.script_opcode('ScrCmd_additem')]) + struct.pack('<HH', strength_key, 1))
    g.step_one_tile('UP')
    g.frame(30)
    st = g.state()
    assert (st['x'], st['y']) == (72, 15), ('warden blocked with the STRENGTH KEY', st)
    enter('UP', 'SeafoamIslands_1F_Frlg', (6, 21), 'Route 20 (72,14) door')
    g.shot('south_sea_seafoam_west_entrance')
    print("  ok  ROUTE 20 (72,14) -> SEAFOAM 1F's west entrance (6,21), where the boulder puzzle starts")

    # 3. Out of the cave's east entrance onto the MOSSDEEP side, then swim on
    # (the walk through, puzzle and all, is test_seafoam_puzzle.py).
    ok, note = g.goto('SeafoamIslands_1F_Frlg', 32, 20)
    assert ok, note
    enter('DOWN', 'Route20_Frlg', (60, 8), "Seafoam 1F east entrance")
    g.frame(60)
    g.shot('south_sea_route20_east_side')
    # The door's rock joins SEAFOAM's north island; its far shore (76,4)
    # faces the MOSSDEEP-side water. The pond below the door is a dead end.
    to_sea((76, 4), 'RIGHT', 'over the north island')
    swim(119, 10, 'Seafoam (60,8) -> the Mossdeep edge')
    g.shot('south_sea_route20_mossdeep_edge')
    stroke('RIGHT', 'MossdeepCity', (0, 20))
    g.shot('south_sea_mossdeep_landing')
    print('  ok  SEAFOAM 1F east entrance -> ROUTE 20 (60,8) -> swim east -> MOSSDEEP')

    # 4. The seam on every lane, both ways.
    for row in (3, 10, 17):
        surf_at('Route20_Frlg', 118, row)
        stroke('RIGHT', 'Route20_Frlg', (119, row))
        stroke('RIGHT', 'MossdeepCity', (0, row + 10))
        g.shot(f'south_sea_mossdeep_edge_{row + 10}')
        stroke('LEFT', 'Route20_Frlg', (119, row))
    surf_at('MossdeepCity', 1, 15)
    stroke('LEFT', 'MossdeepCity', (0, 15))
    stroke('LEFT', 'Route20_Frlg', (119, 5))
    print('  ok  ROUTE 20 <-> MOSSDEEP by Surf across the seam, three lanes, both ways')

    # 5. And back: from MOSSDEEP the only door is (60,8), into the cave's east
    # entrance; the cave's west entrance returns to the CINNABAR side.
    # A real launch from MOSSDEEP's west beach (the seam loop above only set
    # the Surf flag), across the seam and back to SEAFOAM's north island.
    g.reboot()
    g.core.set_keys(0)
    g.flag('FLAG_POX_TRIGGERS_ENABLED', True)
    g.write(g.syms['sWildEncountersDisabled'], 1)
    beaten(all_trainers)
    g.release_scripts()
    g.run_bytecode(bytes([g.script_opcode('ScrCmd_additem')]) + struct.pack('<HH', strength_key, 1))
    ok, note = g.goto('MossdeepCity', 2, 19)  # the beach's shallows
    assert ok, note
    g.grant_surf_kit()
    ok, note = g.mount_surf('UP')
    assert ok and g.surfing(), ('Mossdeep beach launch', note, g.state())
    swim(0, 18, 'Mossdeep beach -> its west edge')
    stroke('LEFT', 'Route20_Frlg', (119, 8))
    swim(76, 4, 'Mossdeep edge -> the north island')
    assert not g.surfing(), 'still surfing on the north island'
    walk(60, 9, 'north island -> the (60,8) door')
    enter('UP', 'SeafoamIslands_1F_Frlg', (32, 21), 'Route 20 (60,8) door')
    ok, note = g.goto('SeafoamIslands_1F_Frlg', 6, 20)
    assert ok, note
    enter('DOWN', 'Route20_Frlg', (72, 14), 'Seafoam 1F west entrance')
    print('  ok  MOSSDEEP side -> (60,8) -> SEAFOAM east entrance; SEAFOAM west entrance -> (72,14)')

    # A real wild battle on a Mansion floor and on Seafoam B4F, checked against
    # the new table's twelve land slots.
    for name, symbol in (('PokemonMansion_1F_Frlg', 'gPoxUUBLPokemonMansion1F_LandMons'),
                         ('SeafoamIslands_B4F_Frlg', 'gPoxUUBLSeafoamIslandsB4F_LandMons')):
        stride = g.sizes[symbol] // 12
        table = [(g.u8(g.syms[symbol] + i * stride), g.u8(g.syms[symbol] + i * stride + 1),
                  g.u16(g.syms[symbol] + i * stride + 2)) for i in range(12)]
        assert all(40 <= lo <= hi <= 50 for lo, hi, _sp in table), (symbol, table)
        if 'B4F' in symbol:
            assert ids_species('SPECIES_CHANSEY') in {sp for *_lv, sp in table}, table
        g.release_scripts()
        g.write(g.syms['gBattleTypeFlags'], 0)
        layout = load(name)
        warps = {(w['x'], w['y']) for w in layout['warp_events']}
        coords = {(c['x'], c['y']) for c in layout.get('coord_events', [])}
        objs = {(o['x'], o['y']) for o in layout['object_events']}
        blocked = warps | coords | objs
        first = layout['warp_events'][0]
        ok, note = g.goto(name, first['x'], first['y'])
        g.frame(60)
        here = g.state()
        pair = None
        for r in range(1, 12):
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    a = (here['x'] + dx, here['y'] + dy)
                    b = (a[0] + 1, a[1])
                    if a in blocked or b in blocked:
                        continue
                    if g.live_passable(*a, False) and g.live_passable(*b, False):
                        pair = (a, b)
                        break
                if pair:
                    break
            if pair:
                break
        assert pair, (name, 'no floor')
        ok, note = g.goto(name, *pair[0])
        assert ok, (name, pair, note)
        g.write(g.syms['sWildEncountersDisabled'], 0)
        for step in range(800):
            g.step_one_tile('RIGHT' if step % 2 == 0 else 'LEFT')
            if g.u32(g.syms['gBattleTypeFlags']):
                break
        assert g.u32(g.syms['gBattleTypeFlags']), (name, 'no wild battle')
        g.frame(240)
        species, level = enemy(g)
        assert any(sp == species and lo <= level <= hi for lo, hi, sp in table), (name, species, level, table)
        g.write(g.syms['sWildEncountersDisabled'], 1)
        g.shot(f'south_sea_wild_{name.lower()}')
        g.reboot()
        g.core.set_keys(0)
        g.flag('FLAG_POX_TRIGGERS_ENABLED', True)
        g.write(g.syms['sWildEncountersDisabled'], 1)
        print(f'  ok  {name}: wild species {species} Lv{level} is a {symbol} slot')

    # One trainer per map: only that one is unbeaten; stand in front and talk.
    # (map, trainer, where the player stands, key that faces the trainer, surfing)
    picks = [
        ('Route21_North_Frlg', 'TRAINER_WADE', (16, 25), 'DOWN', False),   # on his sand bar
        ('Route21_South_Frlg', 'TRAINER_JEROME', (14, 38), 'RIGHT', True),
        ('Route20_Frlg', 'TRAINER_MISSY', (34, 8), 'UP', True),
        ('Route20_Frlg', 'TRAINER_KATIE', (93, 11), 'UP', True),
    ]
    for name, trainer, (x, y), key, wet in picks:
        g.release_scripts()
        beaten(all_trainers)
        ok, note = g.goto(name, x, y)
        assert ok, (name, trainer, note)
        if wet:
            g.write(g.syms['gPlayerAvatar'], g.u8(g.syms['gPlayerAvatar']) | surf_flag)
        g.frame(20)
        beaten([trainer], False)
        g.tap(T.DIRKEY[key], hold=2, wait=20)
        for _ in range(60):
            if g.u32(g.syms['gBattleTypeFlags']):
                break
            g.tap(K.KEY_A, hold=2, wait=20)
        assert g.u32(g.syms['gBattleTypeFlags']), (name, trainer, 'no battle', g.state())
        g.frame(120)
        got = g.u16(g.syms['gTrainerBattleParameter'] + 2)
        assert got == ids[trainer], (name, trainer, got)
        print(f'  ok  {name}: {trainer} battles')
        g.shot(f'south_sea_{trainer.lower()}')
        g.reboot()
        g.core.set_keys(0)
        g.flag('FLAG_POX_TRIGGERS_ENABLED', True)
        g.write(g.syms['sWildEncountersDisabled'], 1)


def main():
    print('south sea: static')
    static_checks()
    if '--static' in sys.argv:
        return 0
    print('south sea: emulator')
    emulator_checks()
    print('south sea: all checks passed')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
