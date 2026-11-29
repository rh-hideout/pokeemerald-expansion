#!/usr/bin/env python3
"""Plastic Ox Gen 3 learnsets: FRLG + Emerald level-up moves joined, and the
Gen 3 event-only moves the Move Compendium teaches.

Source: Pokemon Showdown's data/learnsets.ts, reduced to Gen 3 by --extract into
plastic_ox/tools/data/gen3_showdown_learnsets.json (checked in, so the check
needs no Showdown checkout). Showdown's Gen 3 level-up codes ("3L<level>") are the
union of Ruby/Sapphire/Emerald and FireRed/LeafGreen.

Applied in place, idempotently:
  * src/data/pokemon/level_up_learnsets/gen_3.h: each Gen 1-3 species gains every
    Gen 3 level-up move it lacks, at the lowest Gen 3 level. Existing entries are
    kept as they are. Run plastic_ox/tools/inherit_prevo_moves.py afterwards.
  * src/data/pokemon/plastic_ox_event_moves.h: species/move pairs a Gen 3 event
    distributed and no other Gen 3 source teaches (the Move Compendium's event tab).

    python3 plastic_ox/tools/gen3_learnsets.py --extract <showdown>/data/learnsets.ts
    python3 plastic_ox/tools/gen3_learnsets.py            # apply
    python3 plastic_ox/tools/gen3_learnsets.py --check    # exit 1 if anything would change
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "plastic_ox/tools/data/gen3_showdown_learnsets.json"
LEVELUP = ROOT / "src/data/pokemon/level_up_learnsets/gen_3.h"
EVENTS = ROOT / "src/data/pokemon/plastic_ox_event_moves.h"
sys.path.insert(0, str(ROOT / "plastic_ox/tools"))
from inherit_prevo_moves import LEARNSET_RE, MOVE_RE, parse_species  # noqa: E402

NATIONAL_DEX_GEN3 = 386


def norm(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


# Showdown ids whose spelling differs from our MOVE_ constants.
MOVE_ALIASES = {"feintattack": "MOVE_FAINT_ATTACK", "hijumpkick": "MOVE_HIGH_JUMP_KICK",
                "vicegrip": "MOVE_VISE_GRIP"}


def extract(path):
    text = pathlib.Path(path).read_text()
    out = {}
    for m in re.finditer(r"\n\t(\w+): \{\n\t\tlearnset: \{(.*?)\n\t\t\}", text, re.S):
        levels, event_only = {}, []
        for move, src in re.findall(r"\n\t\t\t(\w+): \[([^\]]*)\]", m.group(2)):
            g3 = [c for c in re.findall(r'"(\w+)"', src) if c.startswith("3")]
            lv = [int(c[2:]) for c in g3 if c.startswith("3L")]
            if lv:
                levels[move] = min(lv)
            if g3 and all(c.startswith("3S") for c in g3):
                event_only.append(move)
        if levels or event_only:
            out[m.group(1)] = {"levelup": dict(sorted(levels.items())), "event_only": sorted(event_only)}
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(f"extracted Gen 3 data for {len(out)} species -> {DATA.relative_to(ROOT)}")


def constants(path, prefix):
    names = re.findall(r"^\s*(" + prefix + r"\w+)\s*=", path.read_text(), re.M)
    return {norm(n[len(prefix):]): n for n in names}


def species_in_dex_order():
    text = (ROOT / "include/constants/species.h").read_text()
    out = {}
    for name, num in re.findall(r"^\s*(SPECIES_\w+) = (\d+),", text, re.M):
        if 1 <= int(num) <= NATIONAL_DEX_GEN3:
            out[name] = int(num)
    return out


def build():
    data = json.loads(DATA.read_text())
    moves = constants(ROOT / "include/constants/moves.h", "MOVE_")
    moves.update(MOVE_ALIASES)
    dex = species_in_dex_order()
    by_id = {norm(sp[len("SPECIES_"):]): sp for sp in dex}
    by_id["deoxys"] = "SPECIES_DEOXYS_NORMAL"
    lvl_sym, _ = parse_species()

    text = LEVELUP.read_text()
    sets = {m.group(2): [(int(a), b) for a, b in MOVE_RE.findall(m.group(3))] for m in LEARNSET_RE.finditer(text)}
    unmapped, changed, events = set(), {}, []
    for sid, entry in sorted(data.items()):
        sp = by_id.get(sid)
        if sp is None:
            continue
        sym = lvl_sym.get(sp)
        for move in entry["event_only"]:
            if move in moves:
                events.append((dex[sp], sp, moves[move]))
            else:
                unmapped.add(move)
        if sym not in sets:
            continue
        have = {mv for _, mv in sets[sym]}
        new = []
        for move, lvl in entry["levelup"].items():
            const = moves.get(move)
            if const is None:
                unmapped.add(move)
            elif const not in have:
                new.append((max(1, lvl), const))
                have.add(const)
        if new:
            merged = sets[sym] + sorted(new)
            merged.sort(key=lambda t: t[0])
            sets[sym] = merged
            changed[sym] = [mv for _, mv in new]
    if unmapped:
        sys.exit(f"Showdown moves with no MOVE_ constant: {sorted(unmapped)}")

    def render(m):
        if m.group(2) not in changed:
            return m.group(0)
        body = "".join(f"    LEVEL_UP_MOVE({l:2d}, {mv}),\n" for l, mv in sets[m.group(2)])
        return m.group(1) + body + m.group(4)

    new_levelup = LEARNSET_RE.sub(render, text)
    rows = "".join(f"    {{ {sp}, {mv} }},\n" for _n, sp, mv in sorted(events))
    new_events = ("// Generated by plastic_ox/tools/gen3_learnsets.py; do not edit.\n"
                  "// Gen 3 event-only moves (Pokemon Showdown data, every Gen 3 distribution).\n"
                  "// A Pokemon also qualifies through any pre-evolution listed here.\n"
                  "static const struct { u16 species; u16 move; } sEventMoves[] =\n{\n" + rows + "};\n")
    return new_levelup, new_events, changed, events


def main():
    if "--extract" in sys.argv:
        extract(sys.argv[sys.argv.index("--extract") + 1])
        return 0
    new_levelup, new_events, changed, events = build()
    old_events = EVENTS.read_text() if EVENTS.exists() else ""
    if "--check" in sys.argv:
        stale = new_levelup != LEVELUP.read_text() or new_events != old_events
        print(f"gen3 learnsets: {len(changed)} level-up lists need FRLG moves; "
              f"{len(events)} event-only pairs; {'STALE' if stale else 'up to date'}")
        return 1 if stale else 0
    LEVELUP.write_text(new_levelup)
    EVENTS.write_text(new_events)
    print(f"gen3 learnsets: added FRLG/Emerald moves to {len(changed)} lists; {len(events)} event-only pairs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
