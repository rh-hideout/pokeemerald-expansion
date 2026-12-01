#!/usr/bin/env python3
"""Route 45 / Route 46: the native seam, Route 45's trainers and wild table.

* Route 46's Dark Cave shelf (east edge, rows 10..13) meets Route 45's foot
  (west edge, rows 85..88) as a walk-across map connection.
* Before FLAG_POX_STORY_SPACE_CENTER the Route 46 edge refuses the player and
  steps them back, so the early Dark Cave shelf cannot climb into Route 45.
  Once it is set the player walks east onto Route 45 and back west again.
* LENNY (boss, six), BRICE and DAISUKE battle by sight with OU parties
  between the Blackthorn floor and CLAIR.
* Route 45 has a wild table with SKARMORY, and DRATINI on the super rod.
  HERACROSS appears only in the headbutt trees north of Saffron.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_opening_trainers import start_battle
from test_region_walk import current
from test_story import StoryGame
from walklib import K

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plastic_ox/tools'))
from apply_trainer_teams_v2 import ROSTERS  # noqa: E402


def static_checks():
    data = json.loads((ROOT / 'src/data/wild_encounters.json').read_text())
    encounters = data['wild_encounter_groups'][0]['encounters']
    r45 = [e for e in encounters if e.get('map') == 'MAP_ROUTE45_HNS']
    assert len(r45) == 1, r45
    land = [m['species'] for m in r45[0]['land_mons']['mons']]
    assert 'SPECIES_SKARMORY' in land, land
    fishing = [m['species'] for m in r45[0]['fishing_mons']['mons']]
    # Slots 5..9 are the super rod.
    assert 'SPECIES_DRATINI' in fishing[5:] and 'SPECIES_DRATINI' not in fishing[:5], fishing
    # HERACROSS: no reachable land/water/rock-smash/fishing table carries it.
    live = {'MAP_SIX_ISLAND_PATTERN_BUSH'}  # FRLG donor map, not in the region
    hera = [e['base_label'] for e in encounters if e.get('map') not in live
            and 'SPECIES_HERACROSS' in json.dumps(e)]
    assert not hera, hera
    headbutt = (ROOT / 'src/data/plastic_ox_pu_encounters.h').read_text()
    tables = re.findall(r'static const struct WildPokemon (\w+)Mons\[\] = \{(.*?)\};', headbutt, re.S)
    with_hera = sorted(name for name, body in tables if 'SPECIES_HERACROSS' in body)
    assert with_hera == ['sPoxRoute115HeadbuttDay', 'sPoxRoute115HeadbuttNight',
                         'sPoxRoute34HeadbuttDay', 'sPoxRoute34HeadbuttNight'], with_hera
    print('static: Route 45 table, super-rod DRATINI, HERACROSS headbutt-only PASS', flush=True)


def walk(g, key, steps=1):
    for _ in range(steps):
        g.tap(key, hold=18, wait=30)


def settle(g):
    for _ in range(30):
        g.tap(K.KEY_B, hold=2, wait=10)
    g.frame(60)


def check_seam():
    g = StoryGame()
    g.run('Pox_Squirtle')
    g.write(g.syms['sWildEncountersDisabled'], 1)
    g.flag('FLAG_POX_TRIGGERS_ENABLED', True)
    g.flag('FLAG_POX_STORY_SPACE_CENTER', False)
    g.warp('Route46_hns', 25, 12)
    g.frame(60)
    walk(g, K.KEY_RIGHT, 3)
    settle(g)
    s = g.state()
    assert current(g) == 'Route46_hns' and s['x'] <= 25, ('gate did not hold', current(g), s)
    print('closed: Route 46 east edge steps the player back at', (s['x'], s['y']), 'PASS', flush=True)

    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.warp('Route46_hns', 25, 12)
    g.frame(60)
    walk(g, K.KEY_RIGHT, 3)
    settle(g)
    s = g.state()
    assert current(g) == 'Route45_hns', ('seam did not open', current(g), s)
    assert s['x'] <= 2 and s['y'] == 87, s
    print('open: walked onto Route 45 at', (s['x'], s['y']), 'PASS', flush=True)
    walk(g, K.KEY_LEFT, 4)
    settle(g)
    s = g.state()
    assert current(g) == 'Route46_hns' and s['y'] == 12, ('return failed', current(g), s)
    print('return: Route 45 west edge back onto Route 46 at', (s['x'], s['y']), 'PASS', flush=True)


TRAINERS = (
    ('Route45_hns', 10, 72, K.KEY_RIGHT, 'TRAINER_LENNY'),
    ('Route45_hns', 22, 26, K.KEY_DOWN, 'TRAINER_BRICE'),
    ('Route45_hns', 35, 66, K.KEY_LEFT, 'TRAINER_DAISUKE'),
)


def check_trainer(case):
    map_name, x, y, direction, trainer = case
    g = StoryGame()
    g.run('Pox_Squirtle')
    g.write(g.syms['sWildEncountersDisabled'], 1)
    start_battle(g, map_name, x, y, direction, trainer)
    stride = g.sizes['gParties'] // 24
    enemy = g.syms['gParties'] + 6 * stride
    roster = ROSTERS[trainer][1]
    count = g.u8(g.syms['gPartiesCount'] + 1)
    assert count == len(roster), (trainer, count, roster)
    mons = [enemy + i * stride for i in range(count)]
    species = [g.box_species(mon) for mon in mons]
    levels = [g.u8(mon + stride - 16) for mon in mons]
    assert all(species) and len(set(species)) == count, (trainer, species)
    assert all(50 <= lv <= 58 for lv in levels), (trainer, levels)
    print(trainer, count, 'Pokemon, levels', levels, 'PASS', flush=True)


if __name__ == '__main__':
    static_checks()
    check_seam()
    for case in TRAINERS:
        check_trainer(case)
