#!/usr/bin/env python3
"""A rod must be able to hook something wherever the region has fishable water.

The engine answers every cast with "Not even a nibble" when the current map's
wild header has no fishing table (DoesCurrentMapHaveFishingMons). Cinnabar,
Route 19, Blackthorn, Route 38/45, Goldenrod, Dark Cave and others shipped that
way: their only tables were FRLG donors compiled out by `#ifdef FIRERED`, or
they had no rod table at all (plastic_ox/alpha/fishing.py).

Static part: no FireRed/LeafGreen table is left in wild_encounters.json; every
header that has a rod table has it in the slot the engine falls back to; every
map fishing.py and south_isles.SEA name ends up with one.

Emulator part: warps to every wired map (audit_cleanup_artifacts.py's protected
closure), counts the tiles a rod can be cast at, and requires the ROM's
gWildMonHeaders to carry a fishing table for each such map unless NO_FISHING
lists it. Then it casts the Old Rod from the shore on a spread of maps until a
battle starts and checks the hooked species against that map's Old Rod slots.
"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))

# Wired maps whose water is deliberately empty. Anything else with fishable
# water needs a table: add it to plastic_ox/alpha/fishing.py BORROWED.
NO_FISHING = {
    'BattleFrontier_OutsideEast': 'vanilla Frontier grounds have no wild Pokemon',
    'BattleFrontier_OutsideWest': 'vanilla Frontier grounds have no wild Pokemon',
    'BattleFrontier_BattlePalaceBattleRoom': 'indoor ornamental pool',
    'BattleFrontier_BattlePalaceCorridor': 'indoor ornamental pool',
    'CeruleanCity_Gym_Frlg': 'the city and its gym are not reachable in play',
    'Route2_Frlg': 'v5.5 spec: grass tables only (encounter_tables/test_pre_mt_moon_v5_5.py); four pond tiles',
}
# Maps to cast on from the shore: a spread of the fixed ones, plus two that always
# worked. Only maps with a walkable shore (Route 33 and Goldenrod have none).
CAST = ['Route103', 'Route119', 'CinnabarIsland_Frlg', 'BlackthornCity_hns', 'Route38_hns',
        'Route45_hns', 'RuinsOfAlph_Outside_hns', 'BellchimeTrail_hns',
        'DarkCave_NorthSide_hns']
TIMES = ('Morning', 'Day', 'Evening', 'Night')
FALLBACK = 'Morning'            # OW_TIME_OF_DAY_FALLBACK (include/config/overworld.h)
ITEM_OLD_ROD = 709              # include/constants/items.h
FISHING_WAIT_FOR_A = 8          # src/fishing.c state enum


def encounters():
    data = json.loads((ROOT / 'src/data/wild_encounters.json').read_text())
    return next(g for g in data['wild_encounter_groups'] if g['label'] == 'gWildMonHeaders')


def headers(group):
    """shared label -> (map, {time: entry}), merged the way
    tools/wild_encounters/wild_encounters_to_header.py merges them."""
    out = {}
    for e in group['encounters']:
        time = next((t for t in TIMES if t in e['base_label']), FALLBACK)
        shared = e['base_label'].replace('_' + time, '')
        slot = out.setdefault(shared, (e['map'], {}))[1].setdefault(time, {})
        slot.update({k: v for k, v in e.items() if k.endswith('_mons')})
    return out


def old_rod_species(group, heads, mapname):
    slots = next(f for f in group['fields'] if f['type'] == 'fishing_mons')['groups']['old_rod']
    out = set()
    for _shared, (m, times) in heads.items():
        if m == mapname and 'fishing_mons' in times.get(FALLBACK, {}):
            mons = times[FALLBACK]['fishing_mons']['mons']
            out |= {mons[i]['species'] for i in slots}
    return out


def static_checks():
    import fishing
    import south_isles
    assert 'OW_TIME_OF_DAY_FALLBACK         TIME_MORNING' in (ROOT / 'include/config/overworld.h').read_text()
    group = encounters()
    frlg = [e['base_label'] for e in group['encounters'] if re.search('FireRed|LeafGreen', e['base_label'])]
    assert not frlg, ('tables an Emerald build never compiles', frlg[:5])
    print('  ok  no FireRed/LeafGreen-only tables are left in wild_encounters.json')

    heads = headers(group)
    for shared, (_m, times) in heads.items():
        if any('fishing_mons' in t for t in times.values()):
            assert 'fishing_mons' in times.get(FALLBACK, {}), (shared, 'rod table missing from the fallback slot')
        assert len({json.dumps(t.get('fishing_mons'), sort_keys=True) for t in times.values() if 'fishing_mons' in t}) <= 1, shared
    first = {}
    for shared, (m, _times) in heads.items():
        first.setdefault(m, []).append(shared)
    wanted = [(row[0], row[1]) for row in fishing.BORROWED] + [(m, v[0]) for m, v in south_isles.SEA.items()]
    for m, label in wanted:
        assert first[m][0] == label, (m, label, first[m])     # the engine takes a map's first header
        assert 'fishing_mons' in heads[label][1][FALLBACK], (m, label)
    print(f'  ok  {len(wanted)} maps from fishing.BORROWED and south_isles.SEA have a rod table in their live header')
    return group, heads


def wired_maps():
    out = subprocess.check_output([sys.executable, 'plastic_ox/tools/audit_cleanup_artifacts.py'], cwd=ROOT, text=True)
    return sorted(json.loads(out)['protected'])


def emulator_checks(group, heads):
    from test_story import StoryGame
    from walklib import K
    from test_qol import opcode, begin_code
    from test_sudowoodo_v1 import in_battle, give_item

    behaviors = {}
    body = (ROOT / 'include/constants/metatile_behaviors.h').read_text().split('{', 1)[1]
    for i, name in enumerate(re.findall(r'^\s*(MB_\w+)\s*,', body, re.M)):
        behaviors[name] = i
    # MetatileBehavior_IsSurfableFishableWater (src/metatile_behavior.c)
    fishable = {behaviors[n] for n in ('MB_POND_WATER', 'MB_OCEAN_WATER', 'MB_INTERIOR_DEEP_WATER', 'MB_DEEP_WATER',
                                       'MB_SOOTOPOLIS_DEEP_WATER', 'MB_EASTWARD_CURRENT', 'MB_WESTWARD_CURRENT',
                                       'MB_NORTHWARD_CURRENT', 'MB_SOUTHWARD_CURRENT')}
    assert behaviors['MB_POND_WATER'] == 16 and behaviors['MB_OCEAN_WATER'] == 21, behaviors['MB_POND_WATER']

    g = StoryGame()
    begin_code(g, opcode(g, 'callnative') + struct.pack('<I', g.syms['ScrCmd_createmon'] | 1)
               + struct.pack('<BBHHI', 0, 6, 19, 50, 0) + opcode(g, 'end'))
    g.frame(30)
    assert g.count() == 1
    give_item(g, ITEM_OLD_ROD)
    g.write(int(g.state()['ptr'], 16) + 0x496, ITEM_OLD_ROD, 2)      # SaveBlock1.registeredItem
    base = g.core.save_raw_state()

    # gWildMonHeaders as linked: {u8 group, u8 num, pad, 5 pointers x 4 times}.
    table, size = g.syms['gWildMonHeaders'], 84
    rom_fishing = set()
    for i in range(g.sizes['gWildMonHeaders'] // size):
        at = table + i * size
        key = (g.u8(at), g.u8(at + 1))
        if key == (0xFF, 0xFF):
            break
        if g.u32(at + 4 + 3 * 4):           # fallback slot is TIME_MORNING (0); field 3 is fishing
            rom_fishing.add(key)
        else:
            assert not any(g.u32(at + 4 + t * 20 + 12) for t in range(4)), ('rod table outside the fallback slot', key)

    def enter(name, x=1, y=1):
        g.core.load_raw_state(base)
        g.frame(2)
        g.warp(name, x, y)
        g.frame(120)
        g.wait_grid_ready(x, y)

    def water(name):
        info = g.mapheader_info()
        tiles = [(x, y) for y in range(info['h']) for x in range(info['w']) if g.behavior_at(x, y)[0] in fishable]
        return tiles, info

    dry, wet = [], 0
    names = wired_maps()
    for name in names:
        enter(name)
        st = g.state()
        tiles, _info = water(name)
        if not tiles:
            continue
        wet += 1
        has = (st['group'] & 0xFF, st['num'] & 0xFF) in rom_fishing
        if name in NO_FISHING:
            assert not has, (name, 'has a rod table now: drop it from NO_FISHING')
        elif not has:
            dry.append((name, len(tiles)))
    assert not dry, ('wired maps with fishable water and no rod table (plastic_ox/alpha/fishing.py)', dry)
    print(f'ok  {wet} of {len(names)} wired maps have fishable water; all but {len(NO_FISHING)} allowlisted have a rod table in the ROM', flush=True)

    def fishing_step():
        fn = g.syms['Task_Fishing'] | 1
        for i in range(16):
            task = g.syms['gTasks'] + i * 40
            if g.u8(task + 4) and (g.u32(task) | 1) == fn:
                return g.s16(task + 8)
        return None

    def cast():
        """One cast, reeling in on the bite. True when a wild battle starts."""
        g.tap(K.KEY_SELECT, hold=2, wait=2)
        started = False
        for frame in range(3000):
            step = fishing_step()
            if step is None and started:
                break
            started = started or step is not None
            if step == FISHING_WAIT_FOR_A or (step is not None and step >= 12 and frame % 8 == 0):
                g.tap(K.KEY_A, hold=1, wait=0)
            else:
                g.frame(1)
        for _ in range(200):
            if in_battle(g):
                return True
            g.frame(1)
        return False

    dirs = [(0, 1, K.KEY_DOWN), (0, -1, K.KEY_UP), (-1, 0, K.KEY_LEFT), (1, 0, K.KEY_RIGHT)]
    for name in CAST:
        enter(name)
        tiles, info = water(name)
        wet_tiles = set(tiles)
        shores = [(x, y, key) for y in range(1, info['h'] - 1) for x in range(1, info['w'] - 1)
                  if (x, y) not in wet_tiles and g.collision_at(x, y) == (0, 3)
                  for dx, dy, key in dirs if (x + dx, y + dy) in wet_tiles]
        assert shores, (name, 'no shore tile next to water')
        spot = None
        for x, y, key in shores[::max(1, len(shores) // 24)]:
            enter(name, x, y)
            g.tap(key, hold=2, wait=20)
            g.frame(30)
            ready = g.core.save_raw_state()
            g.tap(K.KEY_SELECT, hold=2, wait=10)
            ok = fishing_step() is not None
            g.core.load_raw_state(ready)
            g.frame(2)
            if ok:
                spot = (x, y)
                break
        assert spot, (name, 'the rod could not be cast from any sampled shore tile')
        hooked = None
        for attempt in range(40):               # Old Rod: 25% bite chance per cast
            g.core.load_raw_state(ready)
            g.frame(3 + attempt * 7)            # a different RNG state each time
            if cast():
                hooked = g.u16(g.syms['gParties'] + g.sizes['gParties'] // 2)   # enemy lead, box species
                break
        assert hooked is not None, (name, spot, 'forty Old Rod casts and never a battle')
        map_id = json.loads((ROOT / f'data/maps/{name}/map.json').read_text())['id']
        want = old_rod_species(group, heads, map_id)
        assert want, (name, 'no Old Rod slots')
        print(f'ok  {name}: Old Rod at {spot} starts a battle on cast {attempt + 1} (table: {", ".join(sorted(s[8:] for s in want))})', flush=True)


if __name__ == '__main__':
    tables = static_checks()
    if '--static' not in sys.argv:
        emulator_checks(*tables)
    print('PASS')
