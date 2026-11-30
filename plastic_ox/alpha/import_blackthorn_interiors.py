#!/usr/bin/env python3
"""Import Blackthorn's three houses and its Mart from the HNS donor.

Blackthorn's front doors at (21,39), (36,41) and (10,49) had no warp and its
Mart shared the early-game MAP_MART_JOHTO_HNS. This copies the donor's
interiors (layouts, HNS partitioning; tilesets already in the tree) as
Plastic Ox maps in gMapGroup_PlasticOxInteriors:

  BlackthornCity_House1_hns  (21,39)  a grandmother and her DRATINI
  BlackthornCity_House2_hns  (36,41)  the laundress
  BlackthornCity_House3_hns  (10,49)  the move deleter and the move tutor
  BlackthornCity_Mart_hns    (16,48)  late-game stock

It also copies the donor Gym's layout, LAYOUT_BLACKTHORN_CITY_GYM_HNS (the
lava hall with CLAIR's four bridges), which PlasticOx_ClairGym uses; the map
itself stays the build_story.py room and blackthorn.py fills it in.

Objects are re-authored (donor trades and flags are not imported); each
interior's door returns to its own Blackthorn warp, which
plastic_ox/alpha/blackthorn.py installs. Scripts are authored by hand and
never overwritten. Idempotent.

    python3 plastic_ox/alpha/import_blackthorn_interiors.py [--donor PATH]
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GROUP = "gMapGroup_PlasticOxInteriors"

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from blackthorn import INTERIORS  # noqa: E402  name -> (door, blackthorn warp id)


def obj(gfx, x, y, script, local_id=None):
    o = {"local_id": local_id} if local_id else {}
    o.update(graphics_id=gfx, x=x, y=y, elevation=3, movement_type="MOVEMENT_TYPE_FACE_DOWN",
             movement_range_x=0, movement_range_y=0, trainer_type="TRAINER_TYPE_NONE",
             trainer_sight_or_berry_tree_id="0", script=script, flag="0")
    return o


OBJECTS = {
    "BlackthornCity_House1_hns": [
        obj("OBJ_EVENT_GFX_OLD_WOMAN", 2, 4, "BlackthornCity_House1_EventScript_Granny"),
        obj("OBJ_EVENT_GFX_SPECIES(DRATINI)", 8, 7, "BlackthornCity_House1_EventScript_Dratini"),
    ],
    "BlackthornCity_House2_hns": [
        obj("OBJ_EVENT_GFX_WOMAN_1", 2, 4, "BlackthornCity_House2_EventScript_Laundress"),
    ],
    "BlackthornCity_House3_hns": [
        obj("OBJ_EVENT_GFX_OLD_MAN_HNS", 4, 4, "BlackthornCity_House3_EventScript_MoveDeleter"),
        obj("OBJ_EVENT_GFX_FAT_MAN_HNS", 7, 4, "BlackthornCity_House3_EventScript_MoveTutor"),
    ],
    "BlackthornCity_Mart_hns": [
        obj("OBJ_EVENT_GFX_MART_EMPLOYEE", 2, 3, "BlackthornCity_Mart_EventScript_Clerk"),
        obj("OBJ_EVENT_GFX_BLACK_BELT", 5, 2, "BlackthornCity_Mart_EventScript_BlackBelt"),
        obj("OBJ_EVENT_GFX_COOLTRAINER_M", 8, 6, "BlackthornCity_Mart_EventScript_CooltrainerM"),
    ],
}
MUSIC = {"BlackthornCity_Mart_hns": "MUS_RG_CELADON"}
GYM_LAYOUT = "LAYOUT_BLACKTHORN_CITY_GYM_HNS"


def load(path):
    return json.loads(Path(path).read_text())


def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--donor", default=os.environ.get("POX_HNS_DONOR"))
    donor = Path(ap.parse_args().donor)
    layouts_path = ROOT / "data/layouts/layouts.json"
    layouts = load(layouts_path)
    have = {l.get("id") for l in layouts["layouts"]}
    donor_layouts = {l["id"]: l for l in load(donor / "data/layouts/layouts.json")["layouts"] if "id" in l}
    groups = load(ROOT / "data/maps/map_groups.json")
    event_scripts = (ROOT / "data/event_scripts.s").read_text()
    def import_layout(layout_id):
        layout = copy.deepcopy(donor_layouts[layout_id])
        layout.pop("game_version", None)
        layout["layout_version"] = "hns"
        layout["include_in_versions"] = ["emerald"]
        for key in ("border_filepath", "blockdata_filepath"):
            dst = ROOT / layout[key]
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(donor / layout[key], dst)
        if layout["id"] not in have:
            layouts["layouts"].append(layout)
            have.add(layout["id"])

    import_layout(GYM_LAYOUT)
    for name, (_door, warp_id) in INTERIORS.items():
        src = load(donor / "data/maps" / name / "map.json")
        layout = copy.deepcopy(donor_layouts[src["layout"]])
        layout.pop("game_version", None)
        layout["layout_version"] = "hns"
        layout["include_in_versions"] = ["emerald"]
        for key in ("border_filepath", "blockdata_filepath"):
            dst = ROOT / layout[key]
            if not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(donor / layout[key], dst)
        if layout["id"] not in have:
            layouts["layouts"].append(layout)
        base = load(ROOT / "data/maps/House_GenericA_hns/map.json")
        data = {k: base[k] for k in base if k not in ("object_events", "warp_events", "coord_events", "bg_events")}
        data.update(id=src["id"], name=name, layout=src["layout"], music=MUSIC.get(name, base["music"]),
                    region_map_section="MAPSEC_DYNAMIC", connections=None)
        w = src["warp_events"][0]
        data["object_events"] = copy.deepcopy(OBJECTS[name])
        data["warp_events"] = [dict(x=w["x"], y=w["y"], elevation=0,
                                    dest_map="MAP_BLACKTHORN_CITY_HNS", dest_warp_id=str(warp_id))]
        data["coord_events"], data["bg_events"] = [], []
        dump(ROOT / "data/maps" / name / "map.json", data)
        scripts = ROOT / "data/maps" / name / "scripts.inc"
        if not scripts.exists():
            scripts.write_text(f"{name}_MapScripts::\n\t.byte 0\n")
        line = f'\t.include "data/maps/{name}/scripts.inc"\n'
        if line not in event_scripts:
            last = list(re.finditer(r'^\t\.include "data/maps/\w+/scripts\.inc"\n', event_scripts, flags=re.M))[-1]
            event_scripts = event_scripts[:last.end()] + line + event_scripts[last.end():]
        if name not in groups[GROUP]:
            groups[GROUP].append(name)
    dump(layouts_path, layouts)
    dump(ROOT / "data/maps/map_groups.json", groups)
    (ROOT / "data/event_scripts.s").write_text(event_scripts)


if __name__ == "__main__":
    main()
