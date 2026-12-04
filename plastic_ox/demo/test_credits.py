#!/usr/bin/env python3
"""Plastic Ox credits roll and the three blonde Victory Road Cooltrainers.

Static part: PEYTON, SPENCER and KELSEY are female Cooltrainers using the
blonde pic and overworld sprite, in the generator, the authored parties and
the built map. Emulator part: RIDGE_RAIN (PEYTON) spots the player and her
battle starts with the right trainer id, and the credits sequence prints all
of its pages and reaches THE END. Screenshots land in demo/shots/credits/.
"""
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_story import ROOT

GIRLS = {'RIDGE_RAIN': 'PEYTON', 'RIDGE_STALL': 'SPENCER', 'RIDGE_OFFENSE': 'KELSEY'}
OUT = ROOT / 'plastic_ox/demo/shots/credits'


def static():
    objs = json.loads((ROOT / 'data/maps/PlasticOx_VictoryRoad/map.json').read_text())['object_events']
    for tid in GIRLS:
        o = next(o for o in objs if o['script'] == 'PoxLeague_' + tid)
        assert o['graphics_id'] == 'OBJ_EVENT_GFX_COOLTRAINER_F_BLONDE', (tid, o['graphics_id'])
    for path in ['src/data/trainers.party', 'plastic_ox/alpha/league/trainers.party']:
        text = (ROOT / path).read_text()
        for tid, name in GIRLS.items():
            block = re.search(r'^=== TRAINER_PLASTIC_OX_' + tid + r' ===\n(.*?)\n\n', text, re.S | re.M)[1]
            assert f'Name: {name}\n' in block and 'Pic: Cooltrainer F Blonde\n' in block and 'Gender: Female\n' in block, (path, tid, block)
    pages = (ROOT / 'src/data/plastic_ox_credits.h').read_text()
    for line in ['Costa', 'JD Costa', 'Jake Grigsby', 'Joaf', 'This game is a love letter', 'Dedicated to my brother']:
        assert f'_("{line}")' in pages, line
    assert '#include "data/plastic_ox_credits.h"' in (ROOT / 'src/credits.c').read_text()
    print('ok  three blonde Cooltrainers and credits pages are in source', flush=True)


def shot(g, name):
    OUT.mkdir(parents=True, exist_ok=True)
    g.fb.to_pil().convert('RGB').save(OUT / (name + '.png'))


def callback2(g):
    return g.u32(g.syms['gMain'] + 4) & ~1


def trainers():
    from test_league import prepare
    from walklib import K
    # Stand in each trainer's row for an overworld screenshot of the sprite.
    g = prepare(('PlasticOx_VictoryRoad', 26, 13))
    g.frame(60); shot(g, 'ow_kelsey')
    g.warp('PlasticOx_VictoryRoad', 10, 27)
    g.frame(60); shot(g, 'ow_spencer')
    # PEYTON faces right with sight 4: one step into her row starts the battle.
    g.warp('PlasticOx_VictoryRoad', 27, 34)
    g.tap(K.KEY_UP, hold=16, wait=30)
    assert (g.state()['x'], g.state()['y']) == (27, 33), g.describe()
    battle = g.syms['BattleMainCB2'] & ~1
    for i in range(120):
        g.tap(K.KEY_A, hold=2, wait=10)
        if callback2(g) == battle:
            break
    else:
        shot(g, 'failure_peyton'); raise AssertionError(('PEYTON never challenged', g.describe()))
    assert g.u16(g.syms['gTrainerBattleParameter'] + 2) == g.const('TRAINER_PLASTIC_OX_RIDGE_RAIN')
    g.frame(150); shot(g, 'battle_peyton_pic')
    for _ in range(6):
        g.frame(60)
    shot(g, 'battle_peyton_intro')
    print('ok  PEYTON spots the player and her battle starts', flush=True)


def credits():
    from test_league import prepare
    g = prepare(('PlasticOx_VictoryRoad', 27, 46))
    page_count = len(re.findall(r'^    \[PAGE_', (ROOT / 'src/data/plastic_ox_credits.h').read_text(), re.M))
    assert page_count >= 18, page_count
    g.write(g.syms['gMain'] + 4, g.syms['CB2_StartCreditsSequence'] | 1, 4)
    data = g.syms['sCreditsData']
    seen, n, started = set(), 0, False
    # Each page fades in, holds and fades out; scene changes add time between.
    for frame in range(0, 60 * 60 * 6, 30):
        g.frame(30)
        alive = g.u32(data) != 0
        started |= alive
        if started and not alive:
            break
        if frame % 120 == 0:
            h = g.hash()
            if h not in seen:
                seen.add(h); shot(g, f'credits_{n:03d}'); n += 1
    else:
        shot(g, 'failure_credits'); raise AssertionError('credits never finished')
    assert started
    g.frame(60 * 14); shot(g, 'the_end')
    print(f'ok  credits ran {page_count} pages to THE END ({n} screenshots)', flush=True)


if __name__ == '__main__':
    static()
    if '--static' not in sys.argv:
        trainers()
        credits()
