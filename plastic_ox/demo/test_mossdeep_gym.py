#!/usr/bin/env python3
"""Mossdeep Gym: the floor trainers battle doubles, TATE & LIZA battle singles,
and STEVEN is nowhere in the Space Center (he is first met at the ELITE FOUR).

  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_mossdeep_gym.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plastic_ox/demo'))

from test_sudowoodo_v1 import SudoGame as StoryGame  # noqa: E402
from test_sudowoodo_v1 import talk  # noqa: E402
from walklib import K  # noqa: E402

BATTLE_DOUBLE = 1
BATTLE_TRAINER = 8
BATTLE_TWO_OPPONENTS = 1 << 15


def fresh():
    g = StoryGame()
    g.run('Pox_Treecko')
    for name in ('FLAG_POX_STORY_STARTER', 'FLAG_ADVENTURE_STARTED', 'FLAG_POX_TRIGGERS_ENABLED'):
        g.flag(name, True)
    return g


def settle(g):
    for _ in range(400):
        if g.u8(g.syms['sGlobalScriptContextStatus']) == 2:
            return
        g.tap(K.KEY_B, hold=2, wait=12)
    raise AssertionError('field script never finished')


def battle_flags(g):
    return g.u32(g.syms['gBattleTypeFlags'])


def trainer_id(g):
    return g.u16(g.syms['gTrainerBattleParameter'] + 2)


def main():
    g = fresh()
    assert g.count() == 1, g.count()

    # PRESTON stands at (1,30) facing down. One healthy POKéMON: he refuses.
    g.warp('MossdeepCity_Gym', 1, 31)
    g.frame(60)
    r = talk(g, K.KEY_UP)
    text = ' '.join(r['text'])
    assert not r['battle'], ('double battle started with one POKéMON', r)
    assert 'pair' in text, ('PRESTON should ask for a pair', r['text'])
    print('  ok  PRESTON refuses a one-POKéMON party in his own words')

    # A second POKéMON: the battle is a trainer double battle against PRESTON.
    settle(g)
    g.warp('MossdeepCity', 3, 21)   # out of PRESTON's sight line
    g.frame(60)
    g.run('Pox_Family')
    assert g.count() == 2, g.count()
    g.warp('MossdeepCity_Gym', 1, 31)
    g.frame(60)
    r = talk(g, K.KEY_UP)
    assert r['battle'], ('PRESTON never battled', r)
    g.frame(180)
    flags = battle_flags(g)
    assert flags & BATTLE_TRAINER and flags & BATTLE_DOUBLE, hex(flags)
    assert trainer_id(g) == g.const('TRAINER_PRESTON'), trainer_id(g)
    print('  ok  PRESTON battles doubles with two POKéMON')

    # CLIFFORD (22,25, facing up) and KATHLEEN (22,23, facing down) both see
    # (22,24): stepping there starts one doubles battle against the pair.
    g = fresh()
    g.run('Pox_Family')
    g.warp('MossdeepCity_Gym', 21, 24)
    g.frame(60)
    settle(g)
    g.walk('RIGHT', target=(22, 24), timeout=600)
    flags = 0
    for _ in range(120):
        g.tap(K.KEY_A, hold=2, wait=10)
        flags = battle_flags(g)
        if flags & BATTLE_TRAINER:
            break
    assert flags & BATTLE_TRAINER, ('the pair never battled', hex(flags))
    assert flags & BATTLE_DOUBLE and flags & BATTLE_TWO_OPPONENTS, hex(flags)
    assert trainer_id(g) in (g.const('TRAINER_CLIFFORD'), g.const('TRAINER_KATHLEEN')), trainer_id(g)
    print('  ok  CLIFFORD and KATHLEEN spot the player together: one two-trainer doubles battle')

    # TATE & LIZA: singles, even with a single POKéMON.
    g = fresh()
    for name in ('FLAG_BADGE05_GET', 'FLAG_POX_STORY_MANSION'):
        g.flag(name, True)
    g.warp('MossdeepCity_Gym', 23, 8)
    g.frame(60)
    r = talk(g, K.KEY_UP)
    assert r['battle'], ('TATE & LIZA never battled', r)
    assert 'one at a time' in ' '.join(r['text']), r['text']
    g.frame(180)
    flags = battle_flags(g)
    assert flags & BATTLE_TRAINER and not flags & BATTLE_DOUBLE, hex(flags)
    assert trainer_id(g) == g.const('TRAINER_PLASTIC_OX_TATELIZA'), trainer_id(g)
    assert not g.flag('FLAG_BADGE06_GET'), 'badge before victory'
    print('  ok  TATE & LIZA battle singles with one POKéMON; badge waits for the win')

    # STEVEN's old spots in the Space Center are empty.
    g = fresh()
    for flag in ('FLAG_HIDE_MOSSDEEP_CITY_SPACE_CENTER_1F_STEVEN', 'FLAG_HIDE_MOSSDEEP_CITY_SPACE_CENTER_2F_STEVEN'):
        g.flag(flag, False)   # even if the old hide flags are clear
    for mapname, x, y in (('MossdeepCity_SpaceCenter_1F', 1, 5), ('MossdeepCity_SpaceCenter_2F', 1, 9)):
        g.warp(mapname, x, y)
        g.frame(60)
        settle(g)
        r = talk(g, K.KEY_UP)
        assert not any('STEVEN' in t for t in r['text']), (mapname, r['text'])
        if mapname.endswith('1F'):
            assert not r['text'], (mapname, 'someone still stands where STEVEN was', r['text'])
    print('  ok  no STEVEN on Space Center 1F or 2F (the director has the 2F window)')
    print('PASS test_mossdeep_gym')


if __name__ == '__main__':
    main()
