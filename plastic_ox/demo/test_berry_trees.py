#!/usr/bin/env python3
"""Walk up to every berry tree on the Plastic Ox map and pick it in the real ROM.

Hoenn soil plots (BerryTreeScript): on a fresh game every planted plot must
hold its named berry at BERRY_STAGE_BERRIES with a non-zero yield, sit on
MB_BERRY_TREE_SOIL with a free tile beside it, and picking it with A must add
exactly that yield of that berry to the Berry Pocket and empty the plot.  A
second press must not pay out again.  Empty "soil" plots must say so and give
nothing.

Johto fruit trees (PlasticOx_BerryTree_*): every tree gives five of its berry
once per day, refuses a second pick, and is refilled by the real RTC day
rollover.  (test_gen2_trees.py covers decline and full-bag edge cases for five
of them; this covers all seven.)

The tree list comes from plastic_ox/tools/audit_berry_trees.py, so a tree added
to any map is tested automatically.  Only emulator RAM is changed.

Usage: test_berry_trees.py [hoenn|johto|all]
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from test_story import StoryGame, ROOT
from test_gen2_trees import item_id, quantity, run_code, interact
from test_qol import opcode
from walklib import K
import audit_berry_trees as audit

SHOTS = ROOT / "plastic_ox/demo/shots/berry_trees"
STAGE_BERRIES = 5
BERRY_POCKET = 3
TREE_SIZE = 8
# (dx, dy) of the tile the player stands on, and the key that faces the tree.
APPROACHES = [((0, 1), K.KEY_UP), ((0, -1), K.KEY_DOWN), ((-1, 0), K.KEY_RIGHT), ((1, 0), K.KEY_LEFT)]


def soil_behavior():
    body = re.search(r"enum\s*\{(.*?)\}", (ROOT / "include/constants/metatile_behaviors.h").read_text(), re.S)[1]
    names = [n for n in re.findall(r"^\s*(MB_\w+)", body, re.M)]
    return names.index("MB_BERRY_TREE_SOIL")


def berry_ids():
    names = re.findall(r"F\((\w+)\)", (ROOT / "include/constants/berries.h").read_text())
    return {n: i + 1 for i, n in enumerate(names)}


def berry_item(name, berries):
    """ITEM_<NAME>_BERRY; items.h numbers only some berries, the rest follow in berry order."""
    try:
        return item_id(name + "_BERRY")
    except TypeError:
        return item_id("PECHA_BERRY") - berries["PECHA"] + berries[name]


def tree(g, slot):
    base = g.u32(g.syms["gSaveBlock1Ptr"]) + g.syms_offset_berry + slot * TREE_SIZE
    return dict(berry=g.u8(base) & 0x7F, stage=g.u8(base + 1) & 7, yield_=g.u8(base + 4) & 0x1F)


def blocked(g, x, y, elevation):
    """Impassable, or on another elevation (water, cliff top) where A can't reach the tree."""
    found = g.metatile_at(x, y)
    return found is None or (found[1] >> 10) & 3 != 0 or found[1] >> 12 != elevation


def stand_facing(g, mapname, x, y, elevation):
    """Warp beside the tree onto a free tile of its elevation and turn to face it.

    Object elevation 0 matches any elevation in the engine (vanilla Route 112
    has three such trees), so then the soil tile's own elevation decides."""
    for (dx, dy), key in APPROACHES:
        g.warp(mapname, x + dx, y + dy)
        if elevation == 0:
            elevation = g.metatile_at(x, y)[1] >> 12
        if blocked(g, x + dx, y + dy, elevation):
            continue
        g.tap(key, hold=2, wait=20)
        st = g.state()
        assert (st["x"], st["y"]) == (x + dx, y + dy), (mapname, x, y, "turning moved the player")
        return (dx, dy)
    raise AssertionError(f"{mapname} ({x},{y}): no walkable tile beside the tree")


def raise_mirage_island(g):
    """Route 130's tree stands on Mirage Island, which only appears when the
    daily mirage number matches a party Pokemon's personality."""
    if g.count() == 0:
        g.run("Pox_Squirtle")
    personality = g.u32(g.syms["gParties"])
    var = int(re.search(r"#define\s+VAR_MIRAGE_RND_H\s+(0x[0-9A-Fa-f]+)", (ROOT / "include/constants/vars.h").read_text())[1], 16)
    g.setvar(var, personality & 0xFFFF)


def new_game():
    g = StoryGame()
    g.syms_offset_berry = 0x169C  # offsetof(struct SaveBlock1, berryTrees), include/global.h
    raise_mirage_island(g)
    return g


def hoenn(failures):
    d = audit.load()
    ids, berries, mb_soil = d["tree_ids"], berry_ids(), soil_behavior()
    g = new_game()
    # Soil first: with berries in the bag, soil prompts to plant instead.
    plots = sorted(d["plots"], key=lambda p: audit.berry_of(p["obj"]["trainer_sight_or_berry_tree_id"]) is not None)
    totals = {}
    for p in plots:
        const = p["obj"]["trainer_sight_or_berry_tree_id"]
        name = audit.berry_of(const)
        label = f"{p['map']} ({p['x']},{p['y']}) {const}"
        try:
            before = tree(g, ids[const])
            if name is None:
                assert before["stage"] == 0, f"soil plot starts at stage {before['stage']}"
            else:
                assert before == dict(berry=berries[name], stage=STAGE_BERRIES, yield_=before["yield_"]), before
                assert before["yield_"] > 0, "ripe tree with zero yield"
            stand_facing(g, p["map"], p["x"], p["y"], p["obj"]["elevation"])
            assert g.behavior_at(p["x"], p["y"])[0] == mb_soil, f"tree tile behavior {g.behavior_at(p['x'], p['y'])[0]}"
            item = berry_item(name, berries) if name else None
            had = quantity(g, item, BERRY_POCKET) if item else 0
            interact(g)
            if name is None:
                assert tree(g, ids[const])["stage"] == 0, "soil plot changed"
                print(f"ok  {label}: soft soil, nothing to pick", flush=True)
                continue
            got = quantity(g, item, BERRY_POCKET) - had
            assert got == before["yield_"], f"picked {got}, tree held {before['yield_']}"
            after = tree(g, ids[const])
            assert after["stage"] != STAGE_BERRIES, f"plot still ripe after picking: {after}"
            interact(g, accept=False)  # Now bare soil: decline planting, nothing more to pick.
            assert quantity(g, item, BERRY_POCKET) - had == got, "tree paid out twice"
            assert tree(g, ids[const])["stage"] == 0, "picked plot did not return to soil"
            totals[name] = totals.get(name, 0) + got
            print(f"ok  {label}: picked {got} {name}", flush=True)
        except AssertionError as e:
            g.fb.to_pil().convert("RGB").save(SHOTS / f"{p['map']}_{p['x']}_{p['y']}.png")
            failures.append(f"{label}: {e}")
            print(f"FAIL {label}: {e}", flush=True)
            g = new_game()  # Recover a clean overworld for the remaining trees.
    print("hoenn totals:", dict(sorted(totals.items())), flush=True)


def johto(failures):
    d = audit.load()
    g = StoryGame()
    trees = []
    for name, item, flag in d["fruit_defs"]:
        spot = next(f for f in d["fruit"] if f["obj"]["script"] == "PlasticOx_BerryTree_" + name)
        trees.append((name, item, flag, spot))
    for name, item, flag, spot in trees:
        label = f"{spot['map']} ({spot['x']},{spot['y']}) {name}"
        try:
            iid = berry_item(item[len("ITEM_"):-len("_BERRY")], berry_ids())
            had = quantity(g, iid, BERRY_POCKET)
            assert not g.flag(flag), "already picked on a new game"
            stand_facing(g, spot["map"], spot["x"], spot["y"], spot["obj"]["elevation"])
            interact(g)
            assert quantity(g, iid, BERRY_POCKET) - had == 5, f"gave {quantity(g, iid, BERRY_POCKET) - had}"
            assert g.flag(flag), "daily flag not set"
            interact(g)
            assert quantity(g, iid, BERRY_POCKET) - had == 5, "second pick the same day paid out"
            print(f"ok  {label}: 5 {item}, then empty until tomorrow", flush=True)
        except AssertionError as e:
            g.fb.to_pil().convert("RGB").save(SHOTS / f"{name}.png")
            failures.append(f"{label}: {e}")
            print(f"FAIL {label}: {e}", flush=True)
    # Real RTC day rollover with the saved day one behind.
    g.setvar(0x4040, g.var(0x4040) - 1)
    run_code(g, opcode(g, "callnative") + struct.pack("<I", g.syms["DoTimeBasedEvents"] | 1))
    stale = [flag for _, _, flag, _ in trees if g.flag(flag)]
    if stale:
        failures.append(f"day rollover left {stale} set")
    else:
        print("ok  day rollover refills every Johto fruit tree", flush=True)


if __name__ == "__main__":
    SHOTS.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    failures = []
    if which in ("hoenn", "all"):
        hoenn(failures)
    if which in ("johto", "all"):
        johto(failures)
    if failures:
        print(f"\n{len(failures)} berry tree failure(s):")
        for f in failures:
            print("  " + f)
        sys.exit(1)
    print("PASS: every berry tree drops its berries")
