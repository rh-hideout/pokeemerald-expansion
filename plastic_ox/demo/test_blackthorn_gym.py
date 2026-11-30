#!/usr/bin/env python3
"""CLAIR's Gym (the HNS lava hall) and the Meteor Falls people on the way in.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_blackthorn_gym.py

* The hall's four bridges come down one at a time as the player steps on each
  trigger row, persist across a re-entry, and lead on foot to CLAIR.
* The five Gym trainers are real battles with their own ids and parties.
* Meteor Falls 1F 2R: NICOLAS and JOHN & JAY battle at the post-Saffron level
  (Lv 52+), JOHN & JAY as a double battle; COZMO speaks his Plastic Ox lines.

Owned by plastic_ox/alpha/blackthorn.py and build_story.py (the room).
Setup writes emulator RAM only (flags, vars, position); never ROM or saves.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pox_fixtures import game, shot  # noqa: E402
from test_story import StoryGame  # noqa: E402
from walklib import K, pox_virtual_flag_addr  # noqa: E402

GYM = 'PlasticOx_ClairGym'
GYM_VAR = 0x4091            # VAR_POX_BLACKTHORN_GYM_STATE
KANTO_TRAINER_FLAGS = 0xB80 + 64   # POX_KANTO_TRAINER_FLAGS_START
KANTO_TRAINER_ID_START = 975
GROUPS = json.loads((ROOT / 'data/maps/map_groups.json').read_text())

# (trainer, stand x/y, facing key, party size)
GYM_TRAINERS = [
    ('TRAINER_PLASTIC_OX_BLACKTHORN_TOBIN', 16, 42, K.KEY_LEFT, 2),
    ('TRAINER_PLASTIC_OX_BLACKTHORN_MAREN', 20, 42, K.KEY_RIGHT, 3),
    ('TRAINER_PLASTIC_OX_BLACKTHORN_KEIRAN', 30, 31, K.KEY_UP, 3),
    ('TRAINER_PLASTIC_OX_BLACKTHORN_ANSEL', 19, 17, K.KEY_LEFT, 2),
    ('TRAINER_PLASTIC_OX_BLACKTHORN_SERA', 22, 18, K.KEY_UP, 3),   # below her, out of ANSEL's sight line
]
FALLS_TRAINERS = [
    ('MeteorFalls_1F_2R', 'TRAINER_NICOLAS_1', 13, 3, K.KEY_UP, 3, False),
    ('MeteorFalls_1F_2R', 'TRAINER_JOHN_AND_JAY_1', 6, 13, K.KEY_UP, 3, True),
]
# Trigger rows in walking order, then the tile in front of CLAIR.
TRIGGERS = [(20, 55), (18, 41), (25, 27), (20, 16)]
CLAIR_FRONT = (20, 6)


def mapid(name):
    for i, group in enumerate(GROUPS['group_order']):
        if name in GROUPS[group]:
            return i, GROUPS[group].index(name)
    raise KeyError(name)


def where(g):
    st = g.state()
    return (st['group'], st['num']), (st['x'], st['y'])


def beat(g, trainer):
    """Mark a POX_KANTO_TRAINER_FLAGS trainer as already defeated."""
    flag = KANTO_TRAINER_FLAGS + g.const(trainer) - KANTO_TRAINER_ID_START
    addr = pox_virtual_flag_addr(g.u32(g.syms['gSaveBlock3Ptr']), g.sizes['gSaveblock3'], flag)
    g.write(addr, g.u8(addr) | (1 << (flag % 8)))


def test_bridges_to_clair():
    from test_region_walk import navigate
    g = game()
    g.test_water = False
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.setvar(GYM_VAR, 0)
    for trainer, *_ in GYM_TRAINERS:
        beat(g, trainer)
    g.warp('BlackthornCity_hns', 24, 27)
    g.frame(90)
    g.walk('UP', expect_map=mapid(GYM), timeout=900)
    assert g.wait_warp_complete(mapid(GYM))
    g.frame(60)
    assert where(g)[1] in ((20, 58), (20, 57)), where(g)
    # Bridge 1 is lava until its trigger row is stepped on.
    assert g.collision_at(20, 50)[0], 'bridge 1 is already down'
    for i, tile in enumerate(TRIGGERS, 1):
        navigate(g, lambda x, y, t=tile: (x, y) == t)
        g.frame(30)
        assert g.var(GYM_VAR) == i, (i, g.var(GYM_VAR), where(g))
        shot(g, f'blackthorn_gym_bridge{i}')
        print(f'  ok  bridge {i} lowered from {tile}', flush=True)
    navigate(g, lambda x, y: (x, y) == CLAIR_FRONT)
    shot(g, 'blackthorn_gym_clair')
    print('PASS: four bridges lead on foot from the door to CLAIR', CLAIR_FRONT, flush=True)

    # Leave and come back: the bridges stay down (map-load script).
    g.warp(GYM, 20, 57)
    g.frame(90)
    assert not g.collision_at(20, 50)[0] and not g.collision_at(20, 13)[0], 'bridges reset on re-entry'
    print('PASS: bridges persist across a re-entry', flush=True)


def battle(g, mapname, trainer, x, y, key, size, double):
    g.warp(mapname, x, y)
    g.frame(30)
    g.hold(key, 2)
    g.frame(12)
    for _ in range(160):
        g.tap(K.KEY_A, hold=2, wait=10)
        if g.u32(g.syms['gBattleTypeFlags']) & 8:
            break
    else:
        g.shot(f'blackthorn_battle_{trainer}_failed.png')
        raise AssertionError(f'{trainer}: trainer battle never started')
    g.frame(180)
    flags = g.u32(g.syms['gBattleTypeFlags'])
    trainer_id = g.u16(g.syms['gTrainerBattleParameter'] + 2)
    assert trainer_id == g.const(trainer), (trainer, trainer_id)
    assert bool(flags & 1) == double, (trainer, 'double', hex(flags))
    party = g.u32(g.syms['gEnemyPartyCountPtr'])
    count = g.u8(party)
    assert count == size, (trainer, 'party', count, size)
    stride = g.sizes['gParties'] // 24
    level = g.u8(g.syms['gParties'] + 6 * stride + stride - 16)   # enemy slot 0, struct Pokemon.level
    print(f'  ok  {trainer}: {count} Pokemon, lead Lv {level}' + (' (double)' if double else ''), flush=True)
    return level


def test_trainers():
    for trainer, x, y, key, size in GYM_TRAINERS:
        g = StoryGame()
        g.run('Pox_Treecko')
        level = battle(g, GYM, trainer, x, y, key, size, False)
        assert 54 <= level <= 57, (trainer, level)
    for mapname, trainer, x, y, key, size, double in FALLS_TRAINERS:
        g = StoryGame()
        g.run('Pox_Treecko')
        if double:
            g.run('Pox_Family')       # a second POKéMON for the double battle
            assert g.count() == 2, g.count()
        level = battle(g, mapname, trainer, x, y, key, size, double)
        assert level >= 52, (trainer, level)
    print('PASS: Blackthorn Gym staff and the Meteor Falls 1F 2R trainers battle at OU levels', flush=True)


def test_cozmo():
    from test_ecruteak_npcs import talk, idle, text as text_now
    g = game()
    seen = talk(g, 'MeteorFalls_1F_1R', (13, 24), K.KEY_UP)
    text = seen if isinstance(seen, str) else ' '.join(seen)
    assert 'COZMO' in text and 'then it rains' in text, seen
    assert 'MAGMA' not in text and 'METEORITE' not in text, seen
    # Talk again without leaving (a warp would clear his temp flag).
    g.write(g.syms['gStringVar4'], 0xFF)
    g.tap(K.KEY_A, hold=2, wait=20)
    seen = []
    for _ in range(120):
        t = text_now(g)
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if idle(g):
            break
        g.tap(K.KEY_A, hold=2, wait=20)
    assert 'notebooks' in (seen if isinstance(seen, str) else ' '.join(seen)), seen
    print('PASS: COZMO is a geologist, not Emerald exposition', flush=True)


if __name__ == '__main__':
    test_bridges_to_clair()
    test_trainers()
    test_cozmo()
