#!/usr/bin/env python3
"""Regression checks for the Meteor Falls (OU) encounter tables.

Installed by plastic_ox/encounter_tables/apply_meteor_falls_v1.py. Asserts the
ROM data matches the generator, every species is legal for the saffron
checkpoint (OU, cap 55), the vanilla gMeteorFalls tables are gone, and the
progression model credits the cave at saffron.

Run:  python3 plastic_ox/encounter_tables/test_meteor_falls_encounters_v1.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import apply_meteor_falls_v1 as A  # noqa: E402
import pox_progression as P  # noqa: E402

TIER, CAP = "OU", 55
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


wild = json.loads((P.ROOT / "src/data/wild_encounters.json").read_text())
entries = {e["base_label"]: e for e in wild["wild_encounter_groups"][0]["encounters"]}
tiers = P.load_tiers()
rank = {t: i for i, t in enumerate(P.TIER_ORDER)}


def expect(label, field, data):
    got = entries[label][field]
    live = [(w, m["species"][8:], m["min_level"], m["max_level"])
            for m, w in zip(got["mons"], got["weights"]) if w]
    check(live == A.rows(data), f"{label}.{field}: {live} != {A.rows(data)}")
    check(sum(got["weights"]) == 100, f"{label}.{field} weights total {sum(got['weights'])}")
    for _w, sp, lo, hi in live:
        check(lo <= hi <= CAP, f"{label}.{field} {sp} levels {lo}-{hi}")
        t = tiers.get("SPECIES_" + sp)
        check(t is not None and rank[t] <= rank[TIER], f"{label}.{field} {sp} is {t}, above {TIER}")


for mapc, label, land, water in A.ROOMS:
    check(label in entries, f"{label} missing")
    if label not in entries:
        continue
    check(entries[label]["map"] == mapc, f"{label} map")
    expect(label, "land_mons", land)
    if water:
        expect(label, "water_mons", A.SURF)
        expect(label, "fishing_mons", A.FISHING)
    check(sum(e["map"] == mapc for e in entries.values()) == 1, f"{mapc} has more than one table")

check(not any(l.startswith("gMeteorFalls") for l in entries), "vanilla gMeteorFalls tables still present")
before, at = P.acquired_at("mossdeep"), P.acquired_at("saffron")
for sp in ("SPECIES_LUNATONE", "SPECIES_STEELIX", "SPECIES_SHELGON", "SPECIES_ABSOL"):
    check(sp in at, f"{sp} not credited at saffron")
check("SPECIES_STEELIX" not in before, "SPECIES_STEELIX credited before saffron")

if fails:
    print("FAIL meteor falls encounters:")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("PASS meteor falls encounters")
