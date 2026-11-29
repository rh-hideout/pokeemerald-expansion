#!/usr/bin/env python3
"""The southern sea is open water: CINNABAR -> ROUTE 20 -> SEAFOAM -> MOSSDEEP.

Static part (no ROM): the four map connections south_isles.SEAMS declares are
in the map JSON, nothing still names the retired cinnabar_sea / sea_mossdeep
portals, every Pokemon Mansion and Seafoam floor has its own UUBL-or-lower
table (of those floors, CHANSEY lives on Seafoam B4F only), and every ROUTE 20 / 21 trainer stands on
its map once, as a sight trainer whose party is in trainers.party.

Emulator part (mGBA, needs pokeemerald.gba), with BLAINE unbeaten and the
Mansion unread, so nothing is story-gated:
  * Surf off CINNABAR's east quay for real and swim straight onto ROUTE 20
    WEST's west edge (no warp, no refusal), then swim back;
  * swim ROUTE 20 EAST <-> MOSSDEEP's west beach both ways;
  * one trainer on each of ROUTE 21 North / South and ROUTE 20 West / East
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

MAP_DIR = {'MAP_CINNABAR_ISLAND': 'CinnabarIsland_Frlg', 'MAP_PLASTIC_OX_ROUTE20_WEST': 'PlasticOx_Route20West',
           'MAP_PLASTIC_OX_ROUTE20_EAST': 'PlasticOx_Route20East', 'MAP_MOSSDEEP_CITY': 'MossdeepCity'}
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
    print('  ok  Cinnabar <-> Route 20 West and Route 20 East <-> Mossdeep are map connections; the old portals are gone')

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
    # Cinnabar's quay, a real Surf mount, then one stroke east across the seam.
    ok, note = g.goto('CinnabarIsland_Frlg', 22, 10)
    assert ok, note
    g.grant_surf_kit()
    ok, note = g.mount_surf('RIGHT')
    assert ok and g.surfing(), note
    st = g.state()
    assert (st['x'], st['y']) == (23, 10), st
    stroke('RIGHT', 'PlasticOx_Route20West', (0, 10))
    g.shot('south_sea_route20west_edge')
    stroke('LEFT', 'CinnabarIsland_Frlg', (23, 10))
    g.shot('south_sea_cinnabar_edge')
    print('  ok  CINNABAR -> ROUTE 20 WEST -> CINNABAR by Surf across the seam, BLAINE unbeaten')

    for row in (3, 10, 17):
        surf_at('PlasticOx_Route20East', 52, row)
        stroke('RIGHT', 'PlasticOx_Route20East', (53, row))
        stroke('RIGHT', 'MossdeepCity', (0, row + 10))
        g.shot(f'south_sea_mossdeep_edge_{row + 10}')
        stroke('LEFT', 'PlasticOx_Route20East', (53, row))
    g.shot('south_sea_route20east_edge')
    surf_at('MossdeepCity', 1, 15)
    stroke('LEFT', 'MossdeepCity', (0, 15))
    stroke('LEFT', 'PlasticOx_Route20East', (53, 5))
    g.shot('south_sea_mossdeep_edge')
    print('  ok  ROUTE 20 EAST <-> MOSSDEEP by Surf across the seam, three lanes, both ways')

    # Seafoam's west door: the warden turns the player back without STRENGTH
    # (no key, no party move), and lets them walk in once the key is in the bag.
    strength_key = int(re.search(r'ITEM_STRENGTH_KEY = (\d+)', (ROOT / 'include/constants/items.h').read_text())[1])
    g.release_scripts()
    g.run_bytecode(bytes([g.script_opcode('ScrCmd_removeitem')]) + struct.pack('<HH', strength_key, 99))
    assert g.fieldmove_holder(3)  # FIELD_MOVE_STRENGTH is None, 'fixture party knows STRENGTH'
    ok, note = g.goto('PlasticOx_Route20West', 60, 10)
    assert ok, note
    g.step_one_tile('UP')
    for _ in range(40):
        g.tap(K.KEY_A, hold=2, wait=10)
    g.frame(120)
    st = g.state()
    assert map_key() == key_of['PlasticOx_Route20West'] and (st['x'], st['y']) == (60, 10), \
        ('warden did not turn the player back', st)
    g.shot('south_sea_seafoam_warden_blocks')
    g.release_scripts()
    g.run_bytecode(bytes([g.script_opcode('ScrCmd_additem')]) + struct.pack('<HH', strength_key, 1))
    g.step_one_tile('UP')
    g.frame(30)
    g.step_one_tile('UP')
    g.frame(180)
    assert map_key() == key_of['SeafoamIslands_1F_Frlg'], ('STRENGTH KEY did not open the west door', g.state())
    print('  ok  SEAFOAM west door: warden blocks without STRENGTH, the STRENGTH KEY lets the player in')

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
        ('PlasticOx_Route20West', 'TRAINER_MISSY', (34, 8), 'UP', True),
        ('PlasticOx_Route20East', 'TRAINER_KATIE', (27, 11), 'UP', True),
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
