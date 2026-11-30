#!/usr/bin/env python3
"""Route 34 Day-Care: the engine's Gen 3 day-care, wired into Plastic Ox.

Route 117 is not part of the region, so its day-care interior now belongs to
Route 34 (the Johto day-care road): the door at (33,31) leads in, and the old
man in the yard runs the shared day-care man script. This harness proves, in
the real ROM and with real input:

  * the door is walked into and out of with the D-pad (both directions);
  * the keeper speaks his own idle line with an empty day-care;
  * the lady takes two Pokémon (Ditto + Zigzagoon) through the party menu;
  * the old man reports their compatibility;
  * an egg is produced by walking (the step counter is poked to 0xFE so the
    next real step runs the egg roll) and the old man hands it over;
  * the egg hatches from walking (the egg-cycle counter is poked so each
    real step finishes a cycle);
  * deposited Pokémon gain levels from steps and are bought back for money.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_daycare.py

Setup writes emulator RAM only (party, step counters); never ROM or saves.
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_sudowoodo_v1 import SudoGame, K, run_code, opcode, talk, settle, const
from walk_leg1 import navigate, enter_warp

ROOT = Path(__file__).resolve().parents[2]
DOOR = (33, 31)
MAN = (31, 34)
SPECIES_DITTO = const('SPECIES_DITTO', 'species.h')
SPECIES_ZIGZAGOON = const('SPECIES_ZIGZAGOON', 'species.h')
SPECIES_PIKACHU = const('SPECIES_PIKACHU', 'species.h')
NATURE_MAY_SYNCHRONIZE = 26
MON_GENDER_MAY_CUTE_CHARM = 2


def static_checks():
    r34 = json.loads((ROOT / 'data/maps/Route34_hns/map.json').read_text())
    room = json.loads((ROOT / 'data/maps/Route117_PokemonDayCare/map.json').read_text())
    doors = [i for i, w in enumerate(r34['warp_events'])
             if (w['x'], w['y']) == DOOR and w['dest_map'] == 'MAP_ROUTE117_POKEMON_DAY_CARE']
    assert len(doors) == 1, r34['warp_events']
    assert all(w['dest_map'] == 'MAP_ROUTE34_HNS' and int(w['dest_warp_id']) == doors[0]
               for w in room['warp_events']), room['warp_events']
    man = [o for o in r34['object_events'] if o.get('local_id') == 'LOCALID_ROUTE34_DAYCAREMAN']
    assert man and man[0]['script'] == 'Route34_EventScript_DaycareMan', man
    print('ok  static: Route 34 door <-> day-care interior, keeper runs the day-care script')


def give_mon(g, species, level):
    code = (opcode(g, 'callnative') + struct.pack('<I', g.syms['ScrCmd_createmon'] | 1)
            + bytes([0, 6]) + struct.pack('<HHI', species, level, (1 << 2) | (1 << 4))
            + struct.pack('<HH', NATURE_MAY_SYNCHRONIZE, MON_GENDER_MAY_CUTE_CHARM))
    assert run_code(g, code), 'createmon did not finish'


def stride(g):
    return g.sizes['gParties'] // 24


def party_mon(g, i):
    return g.syms['gParties'] + i * stride(g)


def is_egg(g, i):
    return bool(g.u8(party_mon(g, i) + 19) & 4)


def party_level(g, i):
    return g.u8(party_mon(g, i) + stride(g) - 20 + 4)


def pos(g):
    s = g.state()
    return s['x'], s['y']


def step(g):
    """One real step back and forth along the yard's path."""
    x, y = pos(g)
    key = K.KEY_LEFT if x > 34 else K.KEY_RIGHT
    g.tap(key, hold=6, wait=24)
    g.frame(16)


def text_log(res):
    return ' | '.join(res['text'])


def drive(g, max_taps=600, b_on=('nickname',)):
    """Press A through a script, answering B to the given prompts."""
    seen = []
    for _ in range(max_taps):
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if any(s in t.lower() for s in b_on):
            g.tap(K.KEY_B, hold=2, wait=30)
            g.clear_text()
        else:
            g.tap(K.KEY_A, hold=2, wait=16)
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
            break
    return seen


def find_daycare(g, p0, p1):
    """Locate SaveBlock1.daycare by the two deposited personalities.

    The first deposit (p0) is mons[0]; mons[1] (p1) follows within a struct."""
    sb1 = g.u32(g.syms['gSaveBlock1Ptr'])
    box = stride(g) - 20
    m0 = next(sb1 + o for o in range(0, 0x4000, 4) if g.u32(sb1 + o) == p0
              and any(g.u32(sb1 + o + d) == p1 for d in range(box, box + 0x80, 4)))
    m1 = next(m0 + d for d in range(box, box + 0x80, 4) if g.u32(m0 + d) == p1)
    size = m1 - m0
    return dict(mons=(m0, m1), steps=(m0 + size - 4, m1 + size - 4),
                offspring=m0 + 2 * size, counter=m0 + 2 * size + 4)


YARD = ((41, 30), (43, 30))       # Route34 yard objects (map.json VAR_0/VAR_1)


def yard(g):
    """Tiles of active object events standing on the day-care yard spots."""
    base, size = g.syms['gObjectEvents'], g.sizes['gObjectEvents'] // 16
    found = set()
    for i in range(16):
        o = base + i * size
        if not g.u8(o) & 1:
            continue
        xy = (g.u16(o + 0x10) - 7, g.u16(o + 0x12) - 7)
        if xy in YARD:
            found.add(xy)
    return found


def look_at_yard(g, name):
    navigate(g, (40, 32))
    g.frame(30)
    g.shot(name)


def enter(g, route34):
    navigate(g, (33, 32))
    for _ in range(30):
        g.tap(K.KEY_UP, hold=8, wait=18)
        if (g.state()['group'], g.state()['num']) != route34:
            break
    assert (g.state()['group'], g.state()['num']) != route34, 'door never warped: ' + g.describe()
    g.frame(150)
    return (g.state()['group'], g.state()['num'])


def leave(g, route34):
    navigate(g, (2, 7))
    for _ in range(30):
        g.tap(K.KEY_DOWN, hold=8, wait=18)
        if (g.state()['group'], g.state()['num']) == route34:
            break
    assert (g.state()['group'], g.state()['num']) == route34, g.describe()
    g.frame(150)


def deposit(g, more):
    """Talk to the lady and leave party slot 0 via the storage-style chooser."""
    navigate(g, (2, 4))
    g.clear_text()
    res = talk(g, K.KEY_UP, stop_at='Which')
    seen = res['text']
    g.frame(150)                          # let "Which..." finish printing
    for key in ('A', 'UP', 'UP', 'A', 'A', 'A'):  # open, PARTY POKEMON, slot 0, SELECT
        g.tap(getattr(K, 'KEY_' + key), hold=2, wait=60)
        g.frame(60)
    for _ in range(80):
        t = g.text()
        if t and seen[-1] != t:
            seen.append(t)
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
            break
        if 'one more' in t and not more:
            g.frame(60)
            g.tap(K.KEY_DOWN, hold=2, wait=20)   # NO
            g.tap(K.KEY_A, hold=2, wait=30)
            g.clear_text()
            continue
        g.tap(K.KEY_A, hold=2, wait=30)
    settle(g)
    return seen


def main():
    static_checks()
    g = SudoGame()
    g.flag('FLAG_POX_TRIGGERS_ENABLED', True)
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    # Route 34 opens after the Space Center (badge 7), so no level cap applies.
    for b in range(1, 8):
        g.flag('FLAG_BADGE%02d_GET' % b, True)
    run_code(g, opcode(g, 'callnative') + struct.pack('<I', g.syms['ZeroPlayerPartyMons'] | 1))
    for sp, lv in ((SPECIES_DITTO, 20), (SPECIES_ZIGZAGOON, 20), (SPECIES_PIKACHU, 30), (SPECIES_PIKACHU, 30)):
        give_mon(g, sp, lv)
    assert g.count() == 4, g.count()
    p0, p1 = g.u32(party_mon(g, 0)), g.u32(party_mon(g, 1))
    g.warp('Route34_hns', 33, 34)
    g.frame(60)
    route34 = (g.state()['group'], g.state()['num'])

    # Keeper with an empty day-care: his own line, not the vanilla one.
    navigate(g, (32, 34))
    res = talk(g, K.KEY_LEFT)
    assert 'count heads' in text_log(res), res
    print('ok  keeper idle line:', res['text'][0][:40])

    # Walk in, leave ONE Pokemon (answer NO to "one more"), walk out.
    room = enter(g, route34)
    print('ok  walked into the day-care:', g.describe())
    deposit(g, more=False)
    assert g.count() == 3, g.count()
    leave(g, route34)
    assert pos(g) == DOOR or pos(g) == (DOOR[0], DOOR[1] + 1), pos(g)
    print('ok  walked out onto Route 34 at', pos(g))
    assert yard(g) == {YARD[0]}, yard(g)
    look_at_yard(g, 'daycare_yard_one')
    print('ok  yard shows the one deposited Pokemon at', YARD[0])

    # Second Pokemon: both appear in the yard.
    enter(g, route34)
    deposit(g, more=False)
    assert g.count() == 2, g.count()
    print('ok  deposited two Pokemon, party now', g.count())
    leave(g, route34)
    assert yard(g) == set(YARD), yard(g)
    look_at_yard(g, 'daycare_yard_two')
    print('ok  yard shows both deposited Pokemon at', sorted(YARD))

    # Compatibility line from the keeper.
    navigate(g, (32, 34))
    res = talk(g, K.KEY_LEFT)
    log = text_log(res).replace('{page}', ' ').replace('\\n', ' ')
    assert any(s in log for s in ('get along', 'like each other', 'prefer', 'play')), log
    print('ok  keeper reports compatibility:', res['text'][-1][:60])

    # SaveBlock1 moves on every map load, so locate the day-care afresh here.
    dc = find_daycare(g, p0, p1)
    # Egg roll: each time, prime the step counter so the next real step rolls.
    g.tap(K.KEY_DOWN, hold=2, wait=10)
    for tries in range(120):
        g.write(dc['steps'][1], (g.u32(dc['steps'][1]) & ~0xFF) | 0xFE, 4)
        step(g)
        if g.u32(dc['offspring']):
            break
    assert g.u32(dc['offspring']), 'no egg after %d rolls' % tries
    assert g.flag('FLAG_PENDING_DAYCARE_EGG')
    print('ok  egg produced by walking after', tries + 1, 'rolls')

    navigate(g, (32, 34))
    settle(g)
    g.clear_text()
    g.tap(K.KEY_LEFT, hold=2, wait=16)
    seen = drive(g)
    assert g.count() == 3 and is_egg(g, 2), (g.count(), seen)
    assert not g.flag('FLAG_PENDING_DAYCARE_EGG')
    print('ok  keeper handed over the egg:', [s[:30] for s in seen][:3])

    # Hatch: every real step ends an egg cycle.
    hatched = False
    for _ in range(400):
        g.write(dc['counter'], 255, 4)
        step(g)
        if g.u8(g.syms['sGlobalScriptContextStatus']) != 2:
            drive(g, max_taps=1500)
            g.frame(120)
            hatched = not is_egg(g, 2)
            break
    assert hatched, 'egg never hatched'
    print('ok  egg hatched from walking; species', g.party_species(2))

    # Level gain and paid retrieval.
    run_code(g, opcode(g, 'addmoney') + struct.pack('<IB', 50000, 0))
    enter(g, route34)
    dc = find_daycare(g, p0, p1)
    for i in range(2):                       # 20000 steps = 20000 Exp. points
        g.write(dc['steps'][i], 20000, 4)
    navigate(g, (2, 4))
    settle(g)
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=16)
    seen = drive(g, b_on=())
    log = ' | '.join(seen)
    assert g.count() == 5, (g.count(), log)
    assert 'grown' in log.lower(), log
    assert any(c in log for c in ('¥', '$')), log
    levels = [party_level(g, i) for i in (3, 4)]
    assert all(l > 20 for l in levels), (levels, log)
    print('ok  both Pokemon bought back, levels now', levels)
    leave(g, route34)
    assert yard(g) == set(), yard(g)
    look_at_yard(g, 'daycare_yard_empty')
    print('ok  yard is empty again after both were withdrawn')
    print('PASS day-care: deposit, yard display, compatibility, egg, hatch, level gain, retrieval')


if __name__ == '__main__':
    main()
