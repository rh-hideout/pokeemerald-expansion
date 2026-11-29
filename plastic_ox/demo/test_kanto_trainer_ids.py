#!/usr/bin/env python3
"""Kanto trainers fight as themselves, not as whatever Emerald trainer shares their FRLG id.

FRLG map scripts used to call FRLG trainer constants (TRAINER_BURGLAR_ARNIE =
118), which this Emerald build resolves against its own table (118 = LADY
BRIANNA). south_isles.KANTO_TRAINERS moved the live ones to their own
TRAINER_PLASTIC_OX_* ids. For each Cinnabar Gym and Pokemon Mansion trainer,
and for BLAINE, this warps beside them in the running ROM, talks until the
battle starts, and checks gTrainerBattleParameter names the expected id.
Portraits are checked statically by audit_trainer_refs.py (PIC); screenshots of
each battle intro go to /tmp/pox_kanto_trainer_<id>.png for a visual check.

Run after building pokeemerald.gba:
  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_kanto_trainer_ids.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "plastic_ox/alpha"))

from test_story import StoryGame  # noqa: E402
from walklib import K  # noqa: E402
import south_isles  # noqa: E402

CASES = []
for suffix, _frlg, mapname, name, _cls, pic in south_isles.KANTO_TRAINERS:
    CASES.append((mapname, "TRAINER_PLASTIC_OX_" + suffix, name, pic))
CASES.append(("CinnabarIsland_Gym_Frlg", "TRAINER_PLASTIC_OX_BLAINE", "BLAINE", "Leader Blaine Frlg"))


def object_xy(mapname: str, trainer: str) -> tuple[int, int]:
    import json
    scripts = (ROOT / f"data/maps/{mapname}/scripts.inc").read_text()
    if trainer == "TRAINER_PLASTIC_OX_BLAINE":
        label = "Pox_Blaine"
    else:
        label = re.search(r"^(\w+)::\n\s*trainerbattle\w*\s+" + trainer + r"\b", scripts, re.M)[1]
    for o in json.loads((ROOT / f"data/maps/{mapname}/map.json").read_text())["object_events"]:
        if o["script"] == label:
            return o["x"], o["y"]
    raise AssertionError((mapname, trainer, label))


def main() -> None:
    failures = []
    for mapname, trainer, name, pic in CASES:
        g = StoryGame()
        g.run("Pox_Treecko")
        for flag in ("FLAG_POX_STORY_STARTER", "FLAG_ADVENTURE_STARTED", "FLAG_BADGE01_GET",
                     "FLAG_BADGE02_GET", "FLAG_BADGE03_GET", "FLAG_BADGE04_GET", "FLAG_POX_STORY_FUJI"):
            g.flag(flag, True)
        x, y = object_xy(mapname, trainer)
        g.warp(mapname, x, y + 1)
        g.frame(30)
        g.hold(K.KEY_UP, 2)
        g.frame(12)
        for _ in range(150):
            g.tap(K.KEY_A, hold=2, wait=10)
            if g.u32(g.syms["gBattleTypeFlags"]) & 8:
                break
        else:
            g.shot(f"/tmp/pox_kanto_trainer_{trainer}_failed.png")
            failures.append(f"{trainer}: battle never started at {mapname} ({x},{y + 1})")
            continue
        g.frame(200)
        got = g.u16(g.syms["gTrainerBattleParameter"] + 2)
        want = g.const(trainer)
        if got != want:
            failures.append(f"{trainer}: battle loaded trainer id {got}, expected {want}")
            continue
        g.frame(260)  # past the transition, onto the trainer's front pic
        g.shot(f"/tmp/pox_kanto_trainer_{trainer}.png")
        print(f"  ok  {mapname:26} {trainer} -> id {got} ({name})", flush=True)
    if failures:
        print("\n".join("FAIL: " + f for f in failures))
        raise SystemExit(1)
    print(f"\nPASS: {len(CASES)} Kanto trainers battle under their own Plastic Ox ids")


if __name__ == "__main__":
    main()
