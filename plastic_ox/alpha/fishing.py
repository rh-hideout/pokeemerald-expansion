#!/usr/bin/env python3
"""Every wired map with fishable water gets a fishing table.

The engine only lets a rod hook something when the current map's wild header
has a fishingMonsInfo (src/wild_encounter.c DoesCurrentMapHaveFishingMons);
otherwise every cast ends in "Not even a nibble". Two things used to leave
wired maps without one:

* FRLG donor tables (sCinnabarIsland_FireRed, sRoute19_LeafGreen, ...). The
  header generator wraps any label containing FireRed/LeafGreen in
  `#ifdef FIRERED` / `#ifdef LEAFGREEN`, so an Emerald build never contains
  them. Plastic Ox only builds as Emerald, so install() drops those entries;
  the wired sea maps get real tables from south_isles.SEA instead.
* Maps that were given land (or Surf) tables but no rod table, or no table at
  all (Blackthorn, Route 38, Route 45, Goldenrod, Dark Cave, ...).

BORROWED gives each such map the rod table of water the player has already
fished by the time they get there, so no species becomes available earlier and
pox_progression's acquisition model does not move. A map whose land tables are
split by time of day gets a sibling entry with the shared label and no time
suffix, the way gPoxRoute103 does: the header generator merges it into that
map's one header, and the rod reads it at any hour through the morning
fallback. Do not put Morning/Day/Evening/Night in a new label: the header
generator reads those words as a time-of-day suffix.

plastic_ox/demo/test_fishing.py fails when a wired map with fishable water has
no rod table and is not listed in its NO_FISHING allowlist.

Run through build_story (last step), or alone: python3 plastic_ox/alpha/fishing.py
"""
import copy
import json
import re
from pathlib import Path

PATH = 'src/data/wild_encounters.json'

# (map, shared base label, label whose fishing_mons it borrows[, (min, max) level
# band to put every slot in, where the area's own tables are held to one])
BORROWED = [
    # LC ground: the Ilex pond and Route 24's river.
    # Not Route 2: the v5.5 pre-Mt. Moon spec gives it grass tables only
    # (encounter_tables/test_pre_mt_moon_v5_5.py), so its four pond tiles stay empty.
    ('MAP_DARK_CAVE_SOUTH_SIDE_HNS', 'gPoxDarkCaveSouthSideHns', 'gPoxIlexForestHns_Morning'),
    ('MAP_ROUTE46_HNS', 'gPoxRoute46Hns', 'gPoxIlexForestHns_Morning'),
    ('MAP_RUSTBORO_CITY', 'gPoxRustboroCity', 'gPoxRoute24Hns'),
    # Route 24's river runs on into CeruleanCity_Frlg's north pond, which plays
    # as more of Route 24 (route24-hns.md). The city itself is never reached.
    ('MAP_CERULEAN_CITY', 'gPoxRoute24CeruleanPond', 'gPoxRoute24Hns'),
    # PU / NU: Route 44's river, then the Route 35 pond and Ecruteak's.
    ('MAP_ROUTE33_HNS', 'gPoxPURoute33Hns', 'gPoxRoute44Hns'),
    ('MAP_GOLDENROD_CITY_HNS', 'gPoxNUGoldenrodCityHns', 'gPoxPURoute35Hns_Morning'),
    ('MAP_NATIONAL_PARK_NORMAL_HNS', 'gPoxPUNationalParkNormalHns', 'gPoxPURoute35Hns_Morning'),
    ('MAP_ROUTE36_HNS', 'gPoxPURoute36Hns', 'gPoxPURoute35Hns_Morning'),
    ('MAP_ROUTE38_HNS', 'gPoxNURoute38Hns', 'gPoxNUEcruteakCityHns'),
    ('MAP_BELLCHIME_TRAIL_HNS', 'gPoxNUBellchimeTrailHns', 'gPoxNUEcruteakCityHns'),
    # Inland ponds on the UU leg and in Saffron.
    ('MAP_ROUTE8', 'gPoxUURoute8', 'gPoxUURoute21North'),          # test_lavender: Lv 36-42, Old Rod MAGIKARP
    ('MAP_RUINS_OF_ALPH_OUTSIDE_HNS', 'gPoxUURuinsOfAlphOutside', 'gPoxNUEcruteakCityHns'),
    ('MAP_SAFFRON_CITY_HNS', 'gPoxOUSaffronCityHns', 'gPoxNUEcruteakCityHns'),
    # Late game: the mountain water around Blackthorn is Meteor Falls' water;
    # Dark Cave's north half keeps its own UU band.
    ('MAP_DARK_CAVE_NORTH_SIDE_HNS', 'gPoxUUDarkCaveNorthSideHns', 'gPoxUURoute21North', (33, 37)),  # test_dark_cave: UU, Lv 33-37
    ('MAP_BLACKTHORN_CITY_HNS', 'gPoxOUBlackthornCityHns', 'gPoxOUMeteorFalls1F1R'),
    ('MAP_ROUTE45_HNS', 'gPoxOURoute45Hns', 'gPoxOUMeteorFalls1F1R'),
    ('MAP_PLASTIC_OX_VICTORY_ROAD', 'gPoxVictoryRoadOutdoor', 'gPoxOUMeteorFalls1F1R'),
    # Postgame.
    ('MAP_PLASTIC_OX_HARBOR', 'gPoxOUHarbor', 'gPoxOURoute115'),
    ('MAP_MT_SILVER_SUMMIT_DAY_HNS', 'gPoxCeruleanCaveSummit', 'gPoxCeruleanCave2F_Morning'),
]
_TIME = re.compile(r'_(Morning|Day|Evening|Night)$')
_FRLG = re.compile(r'(FireRed|LeafGreen)')


def install(read, put):
    data = json.loads(read(PATH))
    table = next(g for g in data['wild_encounter_groups'] if g['label'] == 'gWildMonHeaders')['encounters']
    # Never compiled into an Emerald build; see the module docstring.
    table[:] = [e for e in table if not _FRLG.search(e['base_label'])]
    # Our own rod-only entries from an earlier run.
    ours = {row[1] for row in BORROWED}
    table[:] = [e for e in table if not (e['base_label'] in ours and set(e) <= {'map', 'base_label', 'fishing_mons'})]
    by_label = {e['base_label']: e for e in table}
    for mapname, label, donor, *band in BORROWED:
        fishing = copy.deepcopy(by_label[donor]['fishing_mons'])
        for mon in fishing['mons'] if band else ():
            mon['min_level'], mon['max_level'] = band[0]
        if label in by_label:                       # one untimed table: add the rod to it
            assert by_label[label]['map'] == mapname, (label, mapname)
            by_label[label]['fishing_mons'] = fishing
            continue
        entry = dict(map=mapname, base_label=label, fishing_mons=fishing)
        timed = [i for i, e in enumerate(table) if _TIME.sub('', e['base_label']) == label]
        if timed:                                   # sibling of the timed land tables
            assert all(table[i]['map'] == mapname for i in timed), (label, mapname)
            assert not any('fishing_mons' in table[i] for i in timed), label
            at = timed[-1] + 1
        else:                                       # league.install keeps Victory Road last
            assert not any(e['map'] == mapname for e in table), (mapname, 'already has a header under another label')
            at = next((i for i, e in enumerate(table) if e['base_label'] == 'gPoxVictoryRoadOutdoor'), len(table))
        table.insert(at, entry)
    put(PATH, json.dumps(data, indent=2) + '\n')


if __name__ == '__main__':
    install(lambda p: Path(p).read_text(), lambda p, s: Path(p).write_text(s))
