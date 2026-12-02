#!/usr/bin/env python3
"""Regression checks for the Plastic Ox trainer parties.

Re-reads src/data/trainers.party (the file trainerproc actually compiles, not
the generator's in-memory model) and asserts, for every TRAINER_PLASTIC_OX_*
entry:

  * six Pokemon for route bosses; two or three distinct-from-boss species
    for other route trainers;
  * every species is obtainable at or before the trainer's story checkpoint and
    sits in a competitive tier that is unlocked by then (the Dance Theater
    signature Eeveelutions are the one declared exception);
  * no level exceeds the story level cap for that checkpoint;
  * every move is one the species can legally know at that level, and every
    ability is really one of that species' abilities;
  * EV totals stay inside the 510 cap and no stat exceeds 252;
  * every trainer in the file (vanilla included) obeys species clause and
    has no under-evolved Pokemon (audit_trainer_species.py);
  * Winona's, Morty's and Blaine's fixed sixes (levels, shininess, genders, happiness,
    items, EVs/IVs, Hidden Power types) match WINONA_COMPETITIVE_TEAM /
    MORTY_COMPETITIVE_TEAM / BLAINE_COMPETITIVE_TEAM; their moves are a declared trainer-only exception
    like Whitney's;
  * trainer ids, names, classes, pics, music, battle type and AI lines are
    unchanged from the pre-overhaul baseline, so no wiring moved.

Run:  python3 plastic_ox/tools/test_trainer_teams_v2.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pox_progression as P  # noqa: E402
import audit_trainer_species  # noqa: E402
from apply_trainer_teams_v2 import (  # noqa: E402
    KEEP_AS_IS, ROSTERS, SIGNATURE_EXCEPTIONS, WHITNEY_COMPETITIVE_TEAM,
    WINONA, WINONA_COMPETITIVE_TEAM, MORTY, MORTY_COMPETITIVE_TEAM,
    BLAINE, BLAINE_COMPETITIVE_TEAM,
    AUTHORED_LEAGUE, LEAGUE_PARTIES, AUTHORED_TRAINERS, AUTHORED_PARTIES,
    split_block, ROUTE_GROUPS, minimum_level, expected_party_size,
    substitute_allowed,
    SUBSTITUTE_TRAINERS,
)

PARTY = P.ROOT / "src/data/trainers.party"
BASELINE = HERE / "trainer_headers_baseline.json"
TATELIZA = "TRAINER_PLASTIC_OX_TATELIZA"
HEADER_FIELDS = ("Name:", "Class:", "Pic:", "Gender:", "Music:", "Double Battle:",
                 "AI:", "Battle Type:", "Items:", "Mugshot:", "Multi Party:")
STAT_ORDER = ("hp", "atk", "def", "spa", "spd", "spe")
WHITNEY = "TRAINER_PLASTIC_OX_WHITNEY"
HP_TYPES = ("Fighting", "Flying", "Poison", "Ground", "Rock", "Bug", "Ghost",
            "Steel", "Fire", "Water", "Grass", "Electric", "Psychic", "Ice",
            "Dragon", "Dark")


def hidden_power_type(ivs: dict) -> str:
    bits = sum((ivs.get(stat, 31) & 1) << shift for shift, stat in enumerate(
        ("hp", "atk", "def", "spe", "spa", "spd")))
    return HP_TYPES[bits * 15 // 63]

ABILITIES = P.load_abilities()
for alias, target in P.load_species_aliases().items():
    ABILITIES.setdefault(alias, ABILITIES.get(target, []))


def display(species: str) -> str:
    name = species.removeprefix("SPECIES_").replace("_", " ").title()
    return {"Nidoran F": "Nidoran♀", "Nidoran M": "Nidoran♂", "Mr. Mime": "Mr. Mime",
            "Ho Oh": "Ho-Oh", "Farfetchd": "Farfetch'd", "Mime Jr": "Mime Jr."}.get(name, name)


DISPLAY_FIX = {"Nidoran♀": "NIDORAN_F", "Nidoran♂": "NIDORAN_M", "Farfetch'd": "FARFETCHD",
               "Mr. Mime": "MR_MIME", "Ho-Oh": "HO_OH", "Mime Jr.": "MIME_JR",
               "Type: Null": "TYPE_NULL"}


def species_const(display_name: str) -> str:
    """The .party writes the species the way the game does; map it back."""
    if display_name in DISPLAY_FIX:
        return "SPECIES_" + DISPLAY_FIX[display_name]
    return "SPECIES_" + re.sub(r"[^A-Za-z0-9]", "", display_name).upper()


def parse(text: str) -> dict[str, str]:
    parts = re.split(r"^=== (\w+) ===$", text, flags=re.MULTILINE)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


def parse_mon(block: str) -> dict:
    lines = block.splitlines()
    head = lines[0]
    name = head.split(" @ ")[0]
    mon = {"name": name.strip(), "species": species_const(name.split(" (")[0]),
           "item": head.split(" @ ")[1].strip() if " @ " in head else "",
           "gender": (re.search(r"\((M|F)\)", head.split(" @ ")[0]) or [None, ""])[1],
           "shiny": False, "happiness": None, "level": 0, "moves": [], "ability": "", "evs": {}, "ivs": {}, "nature": ""}
    for line in lines[1:]:
        if line.startswith("- "):
            mon["moves"].append(P.move_id(line[2:].strip()) or line[2:].strip())
        elif line.startswith("Level:"):
            mon["level"] = int(line.split(":", 1)[1])
        elif line.startswith("Shiny:"):
            mon["shiny"] = line.split(":", 1)[1].strip().lower() == "yes"
        elif line.startswith("Happiness:"):
            mon["happiness"] = int(line.split(":", 1)[1])
        elif line.startswith("Ability:"):
            mon["ability"] = line.split(":", 1)[1].strip()
        elif line.endswith(" Nature"):
            mon["nature"] = line.split(" ", 1)[0].strip()
        elif line.startswith(("EVs:", "IVs:")):
            key, _, rest = line.partition(":")
            stats = {}
            for chunk in rest.split("/"):
                value, _, stat = chunk.strip().partition(" ")
                stats[{"HP": "hp", "Atk": "atk", "Def": "def",
                       "SpA": "spa", "SpD": "spd", "Spe": "spe"}[stat.strip()]] = int(value)
            mon["evs" if key == "EVs" else "ivs"] = stats
    return mon


def main() -> int:
    text = PARTY.read_text()
    parsed = parse(text)
    problems: list[str] = []
    checked = 0

    pox = sorted(k for k in parsed if k.startswith("TRAINER_PLASTIC_OX"))
    for trainer in pox:
        if trainer not in ROSTERS and trainer not in KEEP_AS_IS:
            problems.append(f"{trainer}: no checkpoint assigned and not in KEEP_AS_IS")
    for trainer in ROSTERS:
        if trainer not in parsed:
            problems.append(f"{trainer}: missing from trainers.party")

    for area, trainers in ROUTE_GROUPS.items():
        teams = [[parse_mon(b) for b in split_block(parsed[t])[1]] for t in trainers]
        if sum(len(team) == 6 for team in teams) != 1 or len(teams[0]) != 6:
            problems.append(f"{area}: expected exactly one six-Pokemon boss")
        boss_species = {m['species'] for m in teams[0]}
        for trainer, team in zip(trainers[1:], teams[1:]):
            if len(team) not in (2, 3) or boss_species & {m['species'] for m in team}:
                problems.append(f"{area}: {trainer} has wrong size or boss species")

    authored = parse(LEAGUE_PARTIES.read_text())
    for tid in AUTHORED_LEAGUE:
        if parsed[tid].strip() != authored[tid].strip():
            problems.append(f"{tid}: differs from canonical authored endgame party")
    # Hand-authored parties: trainers.party must carry the authored block
    # verbatim, and each one still needs a ROSTERS checkpoint so the legality
    # checks below cover it.
    hand = parse(AUTHORED_PARTIES.read_text())
    for tid in sorted(AUTHORED_TRAINERS):
        if tid not in ROSTERS:
            problems.append(f"{tid}: authored party has no ROSTERS checkpoint")
        if tid not in parsed or parsed[tid].strip() != hand[tid].strip():
            problems.append(f"{tid}: trainers.party differs from plastic_ox/tools/authored_trainers.party")
    # Substitute is reserved for boss battles (SUBSTITUTE_CLASSES).
    for trainer in pox:
        header, blocks = split_block(parsed[trainer])
        if trainer not in SUBSTITUTE_TRAINERS and not substitute_allowed(header) and any(
                "MOVE_SUBSTITUTE" in parse_mon(b)["moves"] for b in blocks):
            problems.append(f"{trainer}: Substitute on a non-boss trainer")
    for trainer in sorted(ROSTERS):
        checkpoint, _roster = ROSTERS[trainer]
        legal = P.legal_for(checkpoint)
        cap = P.cap_at(checkpoint)
        allowed = set(SIGNATURE_EXCEPTIONS.get(trainer, []))
        header, blocks = split_block(parsed[trainer])
        checked += 1
        expected_size = expected_party_size(trainer)
        if len(blocks) != expected_size:
            problems.append(f"{trainer}: {len(blocks)} Pokemon, expected {expected_size}")
            continue
        for index, block in enumerate(blocks):
            mon = parse_mon(block)
            species = mon["species"]
            if trainer == WHITNEY:
                expected_species = _roster[index][0]
                expected = WHITNEY_COMPETITIVE_TEAM.get(species)
                if species != expected_species or expected is None:
                    problems.append(f"{trainer}[{index}] unexpected species {species}")
                    continue
                for field in ("item", "ability", "nature", "evs", "moves"):
                    if mon[field] != expected[field]:
                        problems.append(f"{trainer}[{index}] {field} differs from the fixed ADV PU set")
                if mon["ivs"] != (expected["ivs"] or {}):
                    problems.append(f"{trainer}[{index}] IVs differ from the fixed ADV PU set")
                if expected.get("hp_type") and hidden_power_type(mon["ivs"]) != expected["hp_type"]:
                    problems.append(f"{trainer}[{index}] has the wrong Hidden Power type")
            if trainer in (WINONA, MORTY, BLAINE):
                team, label = {WINONA: (WINONA_COMPETITIVE_TEAM, "Winona"),
                               MORTY: (MORTY_COMPETITIVE_TEAM, "Morty"),
                               BLAINE: (BLAINE_COMPETITIVE_TEAM, "Blaine")}[trainer]
                expected_species = _roster[index][0]
                expected = team.get(species)
                if species != expected_species or expected is None:
                    problems.append(f"{trainer}[{index}] unexpected species {species}")
                    continue
                if mon["level"] != _roster[index][1]:
                    problems.append(f"{trainer}[{index}] level {mon['level']} != pinned {_roster[index][1]}")
                for field in ("item", "ability", "nature", "evs", "moves"):
                    if mon[field] != expected[field]:
                        problems.append(f"{trainer}[{index}] {field} differs from the fixed {label} set")
                if mon["gender"] != expected.get("gender", ""):
                    problems.append(f"{trainer}[{index}] gender differs from the fixed {label} set")
                if mon["shiny"] != expected.get("shiny", False):
                    problems.append(f"{trainer}[{index}] shininess differs from the fixed {label} set")
                if mon["happiness"] != expected.get("happiness"):
                    problems.append(f"{trainer}[{index}] happiness differs from the fixed {label} set")
                full_ivs = {s: mon["ivs"].get(s, 31) for s in STAT_ORDER}
                want_ivs = expected["ivs"] or {s: 31 for s in STAT_ORDER}
                if full_ivs != want_ivs:
                    problems.append(f"{trainer}[{index}] IVs differ from the fixed {label} set")
                if expected.get("hp_type") and hidden_power_type(mon["ivs"]) != expected["hp_type"]:
                    problems.append(f"{trainer}[{index}] has the wrong Hidden Power type")
            checked += 1
            if species not in legal and species not in allowed:
                problems.append(f"{trainer}[{index}] {species} is not obtainable at "
                                f"'{checkpoint}' (tier {P.tier_of(species)})")
            checked += 1
            if mon["level"] > cap:
                problems.append(f"{trainer}[{index}] level {mon['level']} exceeds the "
                                f"{checkpoint} cap of {cap}")
            if mon["level"] < minimum_level(checkpoint):
                problems.append(f"{trainer}[{index}] below progression minimum")
            if not 1 <= mon["level"] <= 100:
                problems.append(f"{trainer}[{index}] level {mon['level']} out of range")
            abilities = {a.replace("_", " ").lower() for a in ABILITIES.get(species, [])}
            checked += 1
            if mon["ability"] and mon["ability"].lower() not in abilities:
                problems.append(f"{trainer}[{index}] {display(species)} has no ability "
                                f"'{mon['ability']}'")
            ev_total = sum(mon["evs"].values())
            checked += 1
            if ev_total > 510:
                problems.append(f"{trainer}[{index}] EVs total {ev_total} (> 510)")
            if any(v > 252 for v in mon["evs"].values()):
                problems.append(f"{trainer}[{index}] an EV exceeds 252")
            if any(v > 31 or v < 0 for v in mon["ivs"].values()):
                problems.append(f"{trainer}[{index}] an IV is out of range")
            if mon["nature"] and mon["nature"] not in P.load_natures():
                problems.append(f"{trainer}[{index}] unknown nature {mon['nature']}")
            for move in mon["moves"]:
                checked += 1
                if trainer in AUTHORED_LEAGUE:
                    # Endgame allows inherited, egg and the NYPC Wish move.
                    # Gen III/roster/IV/EV checks live in test_league.py.
                    continue
                if trainer in (WINONA, MORTY, BLAINE, TATELIZA):
                    # Requested fixed sets keep moves (Belly Drum, Octillery's
                    # Thunder Wave, ...) the species may not have by Lv35; Morty and Blaine likewise.
                    # Tate & Liza's ADV UUBL six carry egg moves (Leech Seed, Encore).
                    continue
                if trainer == WHITNEY:
                    # Her fixed trainer-only set includes egg and later-level
                    # moves to retain the requested competitive roles at Lv20.
                    continue
                # OU checkpoints use ADV OU move legality (egg and Gen 3
                # event moves included), not the early-game "what the player
                # could have been taught by now" rule.
                ou = P.tier_at(checkpoint) == "OU"
                ok, why = (P.move_legal_adv if ou else P.move_legal)(species, move, mon["level"])
                if not ok:
                    problems.append(f"{trainer}[{index}] {display(species)} cannot know "
                                    f"{move} at Lv{mon['level']} ({why})")

    # wiring: the trainer header block must be byte-identical to the baseline
    if BASELINE.exists():
        baseline = json.loads(BASELINE.read_text())
        for trainer, expected in baseline.items():
            if trainer not in parsed:
                problems.append(f"{trainer}: present in the baseline but gone now")
                continue
            if trainer in AUTHORED_LEAGUE:
                expected = "\n\n".join(split_block(authored[trainer])[0])
            header, _ = split_block(parsed[trainer])
            actual = "\n\n".join(header)
            checked += 1
            if actual != expected:
                problems.append(f"{trainer}: header block changed")
    else:
        print(f"note: {BASELINE.name} not present, skipping the header-stability check")

    clause = audit_trainer_species.audit(parsed)
    checked += 1
    problems += clause

    for problem in problems:
        print("FAIL:", problem)
    if problems:
        print(f"{len(problems)} failure(s) across {checked} checks")
        return 1
    print(f"PASS: {checked} trainer-party checks over {len(pox)} Plastic Ox trainers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
