#!/usr/bin/env python3
"""Install the Meteor Falls (OU) encounter tables.

Meteor Falls is the last dungeon before Blackthorn (Saffron -> Route 34 ->
Route 115 -> Meteor Falls), reached at the saffron checkpoint (OU, cap 55).
Its tables were vanilla Emerald: Lv 14-20 Zubat/Solrock on 1F, a Surf table
of Zubat and Solrock, and Lv 5-10 Magikarp on the rod. This rescales them to
follow Route 115 (Lv 46-50) and gives the cave a population of its own:

* 1F 1R, the wet first hall: Golbat, Solrock and Lunatone, Graveler, the
  Clefable of a meteor cave, and a rare Absol.
* 1F 2R, B1F 1R and Steven's side cave, the deeper rooms: a step up in level,
  Steelix in the rock and a rare Shelgon wandering out of the Bagon chamber.
* B1F 2R, the Bagon chamber: Bagon and Shelgon at their own levels, with
  Altaria over the water.
* Every Surf table is the river (Golduck, Whiscash, Seaking), not bats and
  rocks; every rod pulls one weighted pool.

Every table carries explicit weights, so the rates below are exact. A row is
(weight, species) on the table's level band, or (weight, species, lo, hi).

Run after apply_route34_115_v1.py.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON = ROOT / "src/data/wild_encounters.json"

HALL_GRASS = (46, 50, [(25, "GOLBAT"), (15, "SOLROCK"), (15, "LUNATONE"),
                       (15, "GRAVELER"), (10, "CLEFABLE"), (10, "MAWILE"),
                       (5, "SABLEYE"), (5, "ABSOL")])
DEEP_GRASS = (48, 52, [(25, "GOLBAT"), (15, "SOLROCK"), (15, "LUNATONE"),
                       (10, "GRAVELER"), (10, "STEELIX"), (10, "CLEFABLE"),
                       (5, "ALTARIA"), (5, "ABSOL"), (5, "SHELGON", 40, 44)])
CHAMBER_GRASS = (48, 52, [(30, "BAGON", 28, 32), (15, "SHELGON", 40, 44),
                          (20, "GOLBAT"), (10, "LUNATONE"), (10, "SOLROCK"),
                          (10, "ALTARIA"), (5, "ABSOL")])
SURF = (45, 50, [(30, "GOLDUCK"), (25, "WHISCASH"), (20, "GOLBAT"),
                 (15, "SEAKING"), (10, "ALTARIA")])
# One weighted pool for every rod (the weights bypass rod-slot selection).
FISHING = (40, 50, [(30, "WHISCASH"), (25, "SEAKING"), (15, "GYARADOS"),
                    (15, "CRAWDAUNT"), (15, "POLIWHIRL")])

# (map, base_label, land, has water)
ROOMS = [("MAP_METEOR_FALLS_1F_1R", "gPoxOUMeteorFalls1F1R", HALL_GRASS, True),
         ("MAP_METEOR_FALLS_1F_2R", "gPoxOUMeteorFalls1F2R", DEEP_GRASS, True),
         ("MAP_METEOR_FALLS_B1F_1R", "gPoxOUMeteorFallsB1F1R", DEEP_GRASS, True),
         ("MAP_METEOR_FALLS_B1F_2R", "gPoxOUMeteorFallsB1F2R", CHAMBER_GRASS, True),
         ("MAP_METEOR_FALLS_STEVENS_CAVE", "gPoxOUMeteorFallsStevensCave", DEEP_GRASS, False)]
OWNED_MAPS = tuple(r[0] for r in ROOMS)


def rows(data):
    """(weight, species, lo, hi) for every row of a table."""
    lo, hi, rs = data
    return [(r[0], r[1], *(r[2:] or (lo, hi))) for r in rs]


def table(data, slots):
    """A weighted table in the engine's JSON shape, padded out to `slots`."""
    rs = rows(data)
    assert sum(r[0] for r in rs) == 100, rs
    mons = [{"min_level": lo, "max_level": hi, "species": "SPECIES_" + sp} for _w, sp, lo, hi in rs]
    weights = [r[0] for r in rs]
    while len(mons) < slots:               # legacy consumers index all slots
        mons.append(dict(mons[-1]))
        weights.append(0)
    return {"encounter_rate": 10, "mons": mons, "weights": weights}


def install(data):
    group = data["wild_encounter_groups"][0]
    entries = [e for e in group["encounters"] if e["map"] not in OWNED_MAPS]
    ours = []
    for mapc, label, land, water in ROOMS:
        e = {"map": mapc, "base_label": label, "land_mons": table(land, 12)}
        if water:
            e["water_mons"] = {**table(SURF, 5), "encounter_rate": 4}
            e["fishing_mons"] = {**table(FISHING, 10), "encounter_rate": 30}
        ours.append(e)
    # build_story keeps Ruins of Alph then Victory Road at the tail; slot ours before both.
    at = next((i for i, e in enumerate(entries)
               if e["base_label"].startswith("gPoxUURuinsOfAlph")
               or e["base_label"] == "gPoxVictoryRoadOutdoor"), len(entries))
    entries[at:at] = ours
    group["encounters"] = entries
    return data


def main():
    JSON.write_text(json.dumps(install(json.loads(JSON.read_text())), indent=2) + "\n")


if __name__ == "__main__":
    main()
