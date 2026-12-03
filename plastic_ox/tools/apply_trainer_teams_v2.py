#!/usr/bin/env python3
"""Generate progression-legal Plastic Ox trainer parties.

Rules implemented here (see plastic_ox/tools/TRAINER_TEAMS_V2_REPORT.md):

* one six-Pokemon boss per route; other route trainers use two or three
  species absent from the boss party;
* every species obtainable at or before the trainer's story checkpoint
  (pox_progression.CHECKPOINTS, derived from REGION_PLAN.md, the story manifest
  and the Part 1 encounter audit);
* levels at or a couple below the story level cap for that checkpoint;
* opening routes before Rustboro use level-up moves without held items or
  competitive EV, IV, and nature selections;
* later moves taken from plastic_ox/gen3_movesets.json where that tier's dex has the
  species, otherwise derived from the species' legal learnset at that level.
  Every move is re-checked against src/data/pokemon/all_learnables.json and the
  level-up learnsets, and illegal moves are substituted and recorded.

Trainer ids, names, classes, pics, music, battle type and AI lines are left
untouched; only the party body is replaced.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_progression as P  # noqa: E402

ROOT = P.ROOT
PARTY = ROOT / "src/data/trainers.party"
REPORT = Path(__file__).resolve().parent / "trainer_teams_v2_build.json"

# ---------------------------------------------------------------------------
# Rosters: trainer id -> (story checkpoint, [(species, level)])
#
# The six-species choice per trainer is authored here. Levels follow the story
# level-cap table (13 / 20 / 30 / 36 / 42 / 50 / 55 / 60) and sit a little under
# the cap for a trainer met part-way through its own segment, with the ace on
# the cap.
# ---------------------------------------------------------------------------
ROSTERS: dict[str, tuple[str, list[tuple[str, int]]]] = {
    # ---- opening routes, zero badges, LC cap 13 --------------------------
    # Wurmple is Route 101's mascot but the ROM gives it a three-move learnset
    # and no TMs, so a trainer copy would have nothing to work with; Goldeen
    # stands in here and Wurmple stays a wild-only encounter.
    "TRAINER_PLASTIC_OX_ROUTE101": ("start", [
        ("SPECIES_TAILLOW", 4), ("SPECIES_POOCHYENA", 3), ("SPECIES_GOLDEEN", 3),
        ("SPECIES_LOTAD", 3), ("SPECIES_SURSKIT", 3), ("SPECIES_POLIWAG", 3)]),
    # Route 103 is a short early route full of trainers, so nobody carries six:
    # every trainer here has two to four LC Pokemon from Route 103's water
    # table and the neighbouring Route 101 / Oldale grass, at levels 5-7.
    "TRAINER_PLASTIC_OX_ROUTE103": ("route103", [
        ("SPECIES_WINGULL", 6), ("SPECIES_WHISMUR", 6), ("SPECIES_ELECTRIKE", 6),
        ("SPECIES_CACNEA", 7)]),
    "TRAINER_MAY_ROUTE_103_TREECKO": ("route103", [
        ("SPECIES_WINGULL", 5), ("SPECIES_TORCHIC", 6)]),
    "TRAINER_DAISY": ("route103", [
        ("SPECIES_LOTAD", 6), ("SPECIES_SEEDOT", 6), ("SPECIES_GULPIN", 7)]),
    "TRAINER_AMY_AND_LIV_1": ("route103", [
        ("SPECIES_TAILLOW", 6), ("SPECIES_ELECTRIKE", 6)]),
    "TRAINER_ANDREW": ("route103", [
        ("SPECIES_BARBOACH", 6), ("SPECIES_TENTACOOL", 6), ("SPECIES_CARVANHA", 7)]),
    "TRAINER_MIGUEL_1": ("route103", [
        ("SPECIES_WHISMUR", 6), ("SPECIES_SLAKOTH", 6)]),
    "TRAINER_MARCOS": ("route103", [
        ("SPECIES_ELECTRIKE", 6), ("SPECIES_POOCHYENA", 6), ("SPECIES_WHISMUR", 7)]),
    "TRAINER_RHETT": ("route103", [
        ("SPECIES_POLIWAG", 6), ("SPECIES_KRABBY", 6), ("SPECIES_CORPHISH", 7)]),
    "TRAINER_PETE": ("route103", [
        ("SPECIES_TENTACOOL", 6), ("SPECIES_GOLDEEN", 6), ("SPECIES_WAILMER", 7)]),
    "TRAINER_ISABELLE": ("route103", [
        ("SPECIES_WINGULL", 6), ("SPECIES_SURSKIT", 6), ("SPECIES_CORSOLA", 7)]),
    # Route 29's sixth slot used to be Ledyba, whose only LC sources were the
    # Route 29 / Route 24 / Route 25 Headbutt tables -- all of which have no
    # Headbutt tree on their map and were removed. Spinarak keeps the Bug-type
    # slot and is in Route 29's own night grass.
    "TRAINER_PLASTIC_OX_ROUTE29": ("route29", [
        ("SPECIES_SENTRET", 5), ("SPECIES_PIDGEY", 4), ("SPECIES_NIDORAN_F", 4),
        ("SPECIES_NIDORAN_M", 4), ("SPECIES_MAREEP", 5), ("SPECIES_SPINARAK", 4)]),
    "TRAINER_PLASTIC_OX_ROUTE29_ELLA": ("route29", [
        ("SPECIES_HOOTHOOT", 5), ("SPECIES_HOPPIP", 4), ("SPECIES_RATTATA", 4),
        ("SPECIES_SPEAROW", 4), ("SPECIES_WOOPER", 5), ("SPECIES_SURSKIT", 4)]),
    "TRAINER_PLASTIC_OX_ROUTE1": ("route2south", [
        ("SPECIES_MANKEY", 6), ("SPECIES_EKANS", 6), ("SPECIES_GROWLITHE", 6),
        ("SPECIES_VULPIX", 5), ("SPECIES_MEOWTH", 5), ("SPECIES_SLOWPOKE", 6)]),
    "TRAINER_PLASTIC_OX_ROUTE2_BEN": ("route2south", [
        ("SPECIES_MANKEY", 6), ("SPECIES_EKANS", 6), ("SPECIES_GROWLITHE", 6),
        ("SPECIES_VULPIX", 5), ("SPECIES_MEOWTH", 5), ("SPECIES_SLOWPOKE", 6)]),
    "TRAINER_PLASTIC_OX_ROUTE31": ("route2north", [
        ("SPECIES_VENONAT", 9), ("SPECIES_ARON", 9), ("SPECIES_BALTOY", 8),
        ("SPECIES_SPOINK", 8), ("SPECIES_RALTS", 8), ("SPECIES_VOLTORB", 9)]),
    "TRAINER_PLASTIC_OX_ROUTE2_WADE": ("route2north", [
        ("SPECIES_VENONAT", 9), ("SPECIES_ARON", 9), ("SPECIES_BALTOY", 8),
        ("SPECIES_SPOINK", 8), ("SPECIES_RALTS", 8), ("SPECIES_VOLTORB", 9)]),
    "TRAINER_PLASTIC_OX_ROUTE_ILEX": ("ilex", [
        ("SPECIES_PARAS", 8), ("SPECIES_VENONAT", 8), ("SPECIES_NINCADA", 8),
        ("SPECIES_ODDISH", 7), ("SPECIES_EXEGGCUTE", 8), ("SPECIES_PINECO", 7)]),
    "TRAINER_PLASTIC_OX_ROUTE_ILEX_FINN": ("ilex", [
        ("SPECIES_SPINARAK", 8), ("SPECIES_PARAS", 8), ("SPECIES_WURMPLE", 7),
        ("SPECIES_VENONAT", 8), ("SPECIES_NINCADA", 7), ("SPECIES_PINECO", 8)]),
    "TRAINER_PLASTIC_OX_ROUTE_ILEX_MAYA": ("ilex", [
        ("SPECIES_HOOTHOOT", 9), ("SPECIES_ODDISH", 8), ("SPECIES_EXEGGCUTE", 8),
        ("SPECIES_SUNKERN", 8), ("SPECIES_WOOPER", 8), ("SPECIES_SHUPPET", 9)]),
    # Route 46's shelf is reached from Dark Cave after Route 2 North (Wade,
    # Lv 9) and before Roxanne, so its pair sits at Lv 9-10.
    "TRAINER_PLASTIC_OX_ROUTE46": ("route46", [
        ("SPECIES_MACHOP", 10), ("SPECIES_GEODUDE", 10), ("SPECIES_SANDSHREW", 9),
        ("SPECIES_BAGON", 10), ("SPECIES_NUMEL", 9), ("SPECIES_PHANPY", 10)]),
    "TRAINER_PLASTIC_OX_ROUTE46_ERIN": ("route46", [
        ("SPECIES_ONIX", 10), ("SPECIES_GEODUDE", 9), ("SPECIES_LARVITAR", 10),
        ("SPECIES_MACHOP", 9), ("SPECIES_SANDSHREW", 9), ("SPECIES_BAGON", 9)]),
    "TRAINER_PLASTIC_OX_ROUTE104": ("route2north", [
        ("SPECIES_ONIX", 10), ("SPECIES_GEODUDE", 9), ("SPECIES_RHYHORN", 10),
        ("SPECIES_ARON", 9), ("SPECIES_SNORUNT", 9), ("SPECIES_ZUBAT", 9)]),
    "TRAINER_PLASTIC_OX_ROUTE24": ("route24", [
        ("SPECIES_CLEFFA", 10), ("SPECIES_SNUBBULL", 10), ("SPECIES_SPOINK", 11),
        ("SPECIES_IGGLYBUFF", 10), ("SPECIES_PICHU", 11), ("SPECIES_ELEKID", 10)]),
    "TRAINER_PLASTIC_OX_ROUTE24_ROCKET": ("route24", [
        ("SPECIES_CUBONE", 12), ("SPECIES_KOFFING", 12), ("SPECIES_VOLTORB", 12),
        ("SPECIES_GASTLY", 11), ("SPECIES_EKANS", 12), ("SPECIES_DROWZEE", 11)]),
    "TRAINER_PLASTIC_OX_ROUTE25": ("route25", [
        ("SPECIES_MAGBY", 12), ("SPECIES_SWABLU", 12), ("SPECIES_DROWZEE", 11),
        ("SPECIES_GROWLITHE", 12), ("SPECIES_TYROGUE", 12), ("SPECIES_MEOWTH", 11)]),
    "TRAINER_PLASTIC_OX_ROUTE25_DUDLEY": ("route25", [
        ("SPECIES_SWABLU", 11), ("SPECIES_MAGBY", 12), ("SPECIES_PONYTA", 11),
        ("SPECIES_HOUNDOUR", 12), ("SPECIES_SMOOCHUM", 11), ("SPECIES_MEOWTH", 11)]),
    "TRAINER_PLASTIC_OX_ROUTE25_ELLEN": ("route25", [
        ("SPECIES_DRATINI", 12), ("SPECIES_HORSEA", 12), ("SPECIES_SPHEAL", 11),
        ("SPECIES_SEEL", 12), ("SPECIES_TYROGUE", 11), ("SPECIES_MAREEP", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE25_JOE": ("route25", [
        ("SPECIES_DODUO", 11), ("SPECIES_GROWLITHE", 12), ("SPECIES_VULPIX", 11),
        ("SPECIES_DROWZEE", 12), ("SPECIES_IGGLYBUFF", 11), ("SPECIES_EXEGGCUTE", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE25_LAURA": ("route25", [
        ("SPECIES_CLEFFA", 11), ("SPECIES_SNUBBULL", 12), ("SPECIES_TOGEPI", 12),
        ("SPECIES_AZURILL", 11), ("SPECIES_PICHU", 12), ("SPECIES_SNORUNT", 11)]),
    "TRAINER_PLASTIC_OX_ROUTE25_LLOYD": ("route25", [
        ("SPECIES_MACHOP", 11), ("SPECIES_GEODUDE", 11), ("SPECIES_BAGON", 12),
        ("SPECIES_NUMEL", 11), ("SPECIES_SANDSHREW", 12), ("SPECIES_ONIX", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE25_PAT": ("route25", [
        ("SPECIES_DRATINI", 12), ("SPECIES_HORSEA", 12), ("SPECIES_SPHEAL", 12),
        ("SPECIES_PSYDUCK", 11), ("SPECIES_SWABLU", 11), ("SPECIES_MAGBY", 12)]),

    # ---- PU segment: Route 44, cap 20 ------------------------------------
    "TRAINER_PLASTIC_OX_ROUTE44": ("route44", [
        ("SPECIES_CORPHISH", 13), ("SPECIES_WOOPER", 13), ("SPECIES_BARBOACH", 13),
        ("SPECIES_REMORAID", 13), ("SPECIES_CLAMPERL", 13), ("SPECIES_POLIWAG", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE44_ALLEN": ("route44", [
        ("SPECIES_KINGLER", 13), ("SPECIES_SEAKING", 13), ("SPECIES_DRAGONAIR", 13),
        ("SPECIES_STARYU", 13), ("SPECIES_TENTACOOL", 12), ("SPECIES_CLEFFA", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE44_CYBIL": ("route44", [
        ("SPECIES_REMORAID", 13), ("SPECIES_CORPHISH", 13), ("SPECIES_MACHOP", 13),
        ("SPECIES_VOLTORB", 13), ("SPECIES_ELEKID", 12), ("SPECIES_ARON", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE44_EDGAR": ("route44", [
        ("SPECIES_BARBOACH", 12), ("SPECIES_WOOPER", 12), ("SPECIES_CUBONE", 13),
        ("SPECIES_RHYHORN", 13), ("SPECIES_MAGNEMITE", 12), ("SPECIES_PINECO", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE44_VANCE": ("route44", [
        ("SPECIES_STARYU", 13), ("SPECIES_HORSEA", 12), ("SPECIES_SEALEO", 12),
        ("SPECIES_CLAMPERL", 13), ("SPECIES_CORPHISH", 12), ("SPECIES_PICHU", 12)]),
    "TRAINER_PLASTIC_OX_ROUTE44_WILTON": ("route44", [
        ("SPECIES_MAGBY", 13), ("SPECIES_NUMEL", 12), ("SPECIES_CUBONE", 12),
        ("SPECIES_TRAPINCH", 13), ("SPECIES_ARON", 12), ("SPECIES_MAREEP", 13)]),
    "TRAINER_PLASTIC_OX_ROUTE44_ZACH": ("route44", [
        ("SPECIES_ONIX", 13), ("SPECIES_MACHOP", 12), ("SPECIES_GEODUDE", 12),
        ("SPECIES_SNORUNT", 13), ("SPECIES_LARVITAR", 12), ("SPECIES_MAGNEMITE", 13)]),

    # ---- Mt. Moon, cap 20 -----------------------------------------------
    "TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT": ("mtmoon", [
        ("SPECIES_CUBONE", 14), ("SPECIES_VOLTORB", 14), ("SPECIES_KOFFING", 13),
        ("SPECIES_MACHOP", 14), ("SPECIES_DUSKULL", 14), ("SPECIES_EKANS", 13)]),
    "TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT_2": ("mtmoon", [
        ("SPECIES_MAGNEMITE", 13), ("SPECIES_VOLTORB", 13), ("SPECIES_CUBONE", 13),
        ("SPECIES_KOFFING", 13), ("SPECIES_DROWZEE", 12), ("SPECIES_GASTLY", 13)]),
    "TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT_3": ("mtmoondeep", [
        ("SPECIES_CUBONE", 15), ("SPECIES_MACHOP", 15), ("SPECIES_RHYHORN", 15),
        ("SPECIES_ARON", 14), ("SPECIES_DUSKULL", 15), ("SPECIES_EKANS", 14)]),
    "TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT_4": ("mtmoondeep", [
        ("SPECIES_VOLTORB", 15), ("SPECIES_MAGNEMITE", 15), ("SPECIES_KOFFING", 14),
        ("SPECIES_ONIX", 15), ("SPECIES_DROWZEE", 15), ("SPECIES_DUSKULL", 15)]),
    "TRAINER_PLASTIC_OX_MOONGRUNT1": ("mtmoondeep", [
        ("SPECIES_CUBONE", 16), ("SPECIES_MACHOP", 16), ("SPECIES_ARBOK", 16),
        ("SPECIES_ARON", 15), ("SPECIES_DUSKULL", 16), ("SPECIES_EKANS", 15)]),
    "TRAINER_PLASTIC_OX_MOONGRUNT2": ("mtmoondeep", [
        ("SPECIES_MAGNEMITE", 16), ("SPECIES_VOLTORB", 16), ("SPECIES_ONIX", 16),
        ("SPECIES_RHYHORN", 16), ("SPECIES_GLOOM", 16), ("SPECIES_MAREEP", 16)]),
    "TRAINER_PLASTIC_OX_MOON_YOUNGSTER_JOSH": ("mtmoon", [
        ("SPECIES_MANKEY", 12), ("SPECIES_MEOWTH", 12), ("SPECIES_SNORUNT", 12),
        ("SPECIES_MACHOP", 12), ("SPECIES_EKANS", 12), ("SPECIES_CACNEA", 12)]),
    "TRAINER_PLASTIC_OX_MOON_LASS_IRIS": ("mtmoondeep", [
        ("SPECIES_MEOWTH", 15), ("SPECIES_CLEFFA", 15), ("SPECIES_FURRET", 15),
        ("SPECIES_TAILLOW", 14), ("SPECIES_SKITTY", 15), ("SPECIES_SNORUNT", 14)]),
    "TRAINER_PLASTIC_OX_MOON_LASS_MIRIAM": ("mtmoon", [
        ("SPECIES_CLEFFA", 13), ("SPECIES_MEOWTH", 13), ("SPECIES_SENTRET", 13),
        ("SPECIES_TAILLOW", 12), ("SPECIES_LOTAD", 12), ("SPECIES_SUNKERN", 12)]),
    # Wurmple, Caterpie and Weedle have two-move level-up learnsets and no TMs
    # in this ROM, so the other Mt. Moon bug species stand in for them.
    "TRAINER_PLASTIC_OX_MOON_BUG_CATCHER_KENT": ("mtmoon", [
        ("SPECIES_PARAS", 12), ("SPECIES_VENONAT", 12), ("SPECIES_NINCADA", 12),
        ("SPECIES_ODDISH", 12), ("SPECIES_SPINARAK", 12), ("SPECIES_EXEGGCUTE", 12)]),
    "TRAINER_PLASTIC_OX_MOON_BUG_CATCHER_ROBBY": ("mtmoondeep", [
        ("SPECIES_NINCADA", 14), ("SPECIES_PARAS", 14), ("SPECIES_VENONAT", 14),
        ("SPECIES_ODDISH", 14), ("SPECIES_PINECO", 13), ("SPECIES_EXEGGCUTE", 14)]),
    "TRAINER_PLASTIC_OX_MOON_HIKER_MARCOS": ("mtmoon", [
        ("SPECIES_MACHOP", 13), ("SPECIES_GEODUDE", 13), ("SPECIES_ONIX", 13),
        ("SPECIES_ARON", 13), ("SPECIES_SANDSHREW", 12), ("SPECIES_NUMEL", 12)]),
    # The two Super Nerds used Natu, whose only PU-block source was Route 44's
    # Headbutt table -- also removed as unreachable. Meditite comes straight
    # from Mt. Moon grass and keeps the Psychic-type slot.
    "TRAINER_PLASTIC_OX_MOON_SUPER_NERD_JOVAN": ("mtmoon", [
        ("SPECIES_MAGNEMITE", 12), ("SPECIES_SPOINK", 12), ("SPECIES_BALTOY", 12),
        ("SPECIES_MEDITITE", 12), ("SPECIES_EXEGGCUTE", 12), ("SPECIES_ELEKID", 11)]),
    "TRAINER_PLASTIC_OX_MOON_SUPER_NERD_MIGUEL": ("mtmoondeep", [
        ("SPECIES_MAGNEMITE", 15), ("SPECIES_SPOINK", 15), ("SPECIES_BALTOY", 15),
        ("SPECIES_MEDITITE", 15), ("SPECIES_EXEGGCUTE", 15), ("SPECIES_ELEKID", 15)]),

    # ---- Route 33 and Gym 2, Goldenrod, PU cap 20 ------------------------
    "TRAINER_PLASTIC_OX_PU_ROUTE33": ("route33", [
        ("SPECIES_SPINDA", 17), ("SPECIES_SEVIPER", 16), ("SPECIES_ZIGZAGOON", 17),
        ("SPECIES_HOPPIP", 16), ("SPECIES_AIPOM", 16), ("SPECIES_GEODUDE", 16)]),
    "TRAINER_PLASTIC_OX_WHITNEY": ("gym2", [
        ("SPECIES_YANMA", 19), ("SPECIES_MINUN", 19), ("SPECIES_MAWILE", 19),
        ("SPECIES_ARIADOS", 19), ("SPECIES_LICKITUNG", 19), ("SPECIES_DRAGONAIR", 20)]),

    # ---- Gym 3 segment, NU cap 30 ----------------------------------------
    "TRAINER_PLASTIC_OX_PU_ROUTE35": ("route35", [
        # Ditto knows only Transform in this ROM, so Corsola (the Route 35
        # Old Rod pool) takes the sixth slot.
        ("SPECIES_ABRA", 19), ("SPECIES_FARFETCHD", 19), ("SPECIES_YANMA", 19),
        ("SPECIES_MINUN", 19), ("SPECIES_DROWZEE", 19), ("SPECIES_CORSOLA", 19)]),
    "TRAINER_PLASTIC_OX_PU_PARK": ("park", [
        ("SPECIES_LICKITUNG", 20), ("SPECIES_JIGGLYPUFF", 20), ("SPECIES_TROPIUS", 20),
        ("SPECIES_SKIPLOOM", 20), ("SPECIES_NIDORINA", 20), ("SPECIES_LEDIAN", 19)]),
    "TRAINER_PLASTIC_OX_PU_ROUTE36": ("route36", [
        ("SPECIES_TANGELA", 21), ("SPECIES_VULPIX", 21), ("SPECIES_DROWZEE", 21),
        ("SPECIES_WEEPINBELL", 21), ("SPECIES_NATU", 21), ("SPECIES_BALTOY", 21)]),
    # Dance Theater: one troupe battle. NAOKO leads; EEVEE opens the rite and
    # each dancer's Eeveelution follows in the order she takes the floor.
    "TRAINER_PLASTIC_OX_KIMONO_TROUPE": ("gym3", [
        ("SPECIES_EEVEE", 27), ("SPECIES_JOLTEON", 28), ("SPECIES_VAPOREON", 28),
        ("SPECIES_FLAREON", 28), ("SPECIES_UMBREON", 28), ("SPECIES_ESPEON", 29)]),
    "TRAINER_PLASTIC_OX_MORTY": ("gym3", [
        ("SPECIES_HITMONCHAN", 30), ("SPECIES_PELIPPER", 30), ("SPECIES_HAUNTER", 30),
        ("SPECIES_ROSELIA", 30), ("SPECIES_RELICANTH", 30), ("SPECIES_KECLEON", 30)]),

    # ---- Gym 4 and Gym 5 segments, RU cap 36 / UU cap 42 -----------------
    "TRAINER_PLASTIC_OX_WINONA": ("fortree", [
        ("SPECIES_OCTILLERY", 36), ("SPECIES_AGGRON", 36), ("SPECIES_CAMERUPT", 36),
        ("SPECIES_CLEFABLE", 36), ("SPECIES_POLIWRATH", 36), ("SPECIES_XATU", 36)]),
    # Pokemon Tower 7F: three Rocket grunts around MR. FUJI, fought in order.
    # They raided the tower's ghosts and Lavender's back gardens; the last one
    # carries the MISDREAVUS that only the tower's upper floors give up.
    "TRAINER_PLASTIC_OX_TOWERGRUNT1": ("cinnabar", [
        ("SPECIES_HAUNTER", 38), ("SPECIES_GOLBAT", 38), ("SPECIES_MUK", 38),
        ("SPECIES_ARBOK", 37), ("SPECIES_HYPNO", 37), ("SPECIES_SABLEYE", 37)]),
    "TRAINER_PLASTIC_OX_TOWERGRUNT2": ("cinnabar", [
        ("SPECIES_MACHOKE", 38), ("SPECIES_SANDSLASH", 39), ("SPECIES_RHYHORN", 38),
        ("SPECIES_PERSIAN", 38), ("SPECIES_BANETTE", 38), ("SPECIES_GRANBULL", 38)]),
    "TRAINER_PLASTIC_OX_TOWERGRUNT3": ("cinnabar", [
        ("SPECIES_NIDOKING", 40), ("SPECIES_NIDOQUEEN", 39), ("SPECIES_ELECTRODE", 39),
        ("SPECIES_MISDREAVUS", 40), ("SPECIES_HITMONLEE", 39), ("SPECIES_VILEPLUME", 39)]),
    "TRAINER_PLASTIC_OX_BLAINE": ("cinnabar", [
        ("SPECIES_OMASTAR", 42), ("SPECIES_VILEPLUME", 42), ("SPECIES_ARCANINE", 42),
        ("SPECIES_KANGASKHAN", 42), ("SPECIES_MISDREAVUS", 42), ("SPECIES_SOLROCK", 42)]),

    # ---- The southern sea: Routes 21 and 20 -----------------------------
    # Reused vanilla Hoenn swimmer / fisherman ids whose own maps are
    # unreachable here (their trainer flags are free); placed and scripted by
    # plastic_ox/alpha/south_isles.py with the FRLG Route 20 / 21 lines. Route
    # 21 and Route 20 West are on the way to and from Blaine (UU, cap 42);
    # Route 20 East is only reached through Seafoam, after his key (UUBL).
    "TRAINER_WADE": ("cinnabar", [
        ("SPECIES_SEAKING", 40), ("SPECIES_KINGLER", 40), ("SPECIES_OCTILLERY", 40),
        ("SPECIES_SEADRA", 40), ("SPECIES_LANTURN", 41), ("SPECIES_WHISCASH", 41)]),
    "TRAINER_CARTER": ("cinnabar", [
        ("SPECIES_QUAGSIRE", 39), ("SPECIES_CRAWDAUNT", 39), ("SPECIES_RELICANTH", 39)]),
    "TRAINER_SPENCER": ("cinnabar", [
        ("SPECIES_TENTACRUEL", 39), ("SPECIES_POLIWRATH", 39)]),
    "TRAINER_BETH": ("cinnabar", [
        ("SPECIES_AZUMARILL", 39), ("SPECIES_PELIPPER", 39), ("SPECIES_GOREBYSS", 40)]),
    "TRAINER_CLAUDE": ("cinnabar", [
        ("SPECIES_SEAKING", 41), ("SPECIES_KINGLER", 41), ("SPECIES_OCTILLERY", 41),
        ("SPECIES_LANTURN", 41), ("SPECIES_WHISCASH", 41), ("SPECIES_QUAGSIRE", 42)]),
    "TRAINER_NOLAN": ("cinnabar", [
        ("SPECIES_SHARPEDO", 40), ("SPECIES_CRAWDAUNT", 39), ("SPECIES_HUNTAIL", 40)]),
    "TRAINER_JACK": ("cinnabar", [
        ("SPECIES_TENTACRUEL", 40), ("SPECIES_POLIWRATH", 40)]),
    "TRAINER_JEROME": ("cinnabar", [
        ("SPECIES_GOLDUCK", 40), ("SPECIES_DEWGONG", 40), ("SPECIES_PELIPPER", 40)]),
    "TRAINER_ROLAND": ("cinnabar", [
        ("SPECIES_WALREIN", 40), ("SPECIES_POLITOED", 40)]),
    "TRAINER_DEAN": ("cinnabar", [
        ("SPECIES_TENTACRUEL", 41), ("SPECIES_LANTURN", 41), ("SPECIES_PELIPPER", 40),
        ("SPECIES_GOLDUCK", 41), ("SPECIES_QUAGSIRE", 40), ("SPECIES_WALREIN", 42)]),
    "TRAINER_TARA": ("cinnabar", [
        ("SPECIES_SEAKING", 39), ("SPECIES_AZUMARILL", 39), ("SPECIES_GOREBYSS", 39)]),
    "TRAINER_MISSY": ("cinnabar", [
        ("SPECIES_DEWGONG", 40), ("SPECIES_POLITOED", 40)]),
    "TRAINER_ALICE": ("cinnabar", [
        ("SPECIES_SHARPEDO", 40), ("SPECIES_OCTILLERY", 39), ("SPECIES_WAILORD", 40)]),
    "TRAINER_BARRY": ("mossdeep", [
        ("SPECIES_KINGDRA", 47), ("SPECIES_SLOWBRO", 46), ("SPECIES_LAPRAS", 46),
        ("SPECIES_WALREIN", 46), ("SPECIES_CROBAT", 46), ("SPECIES_VAPOREON", 47)]),
    "TRAINER_KATIE": ("mossdeep", [
        ("SPECIES_GOREBYSS", 44), ("SPECIES_LANTURN", 44), ("SPECIES_JYNX", 45)]),
    "TRAINER_DARRIN": ("mossdeep", [
        ("SPECIES_GOLDUCK", 44), ("SPECIES_TENTACRUEL", 45)]),

    # ---- Route 45: the mountain road below Blackthorn (OU, under CLAIR) ----
    "TRAINER_LENNY": ("blackthorn", [
        ("SPECIES_GOLEM", 55), ("SPECIES_STEELIX", 55), ("SPECIES_DONPHAN", 55),
        ("SPECIES_SKARMORY", 55), ("SPECIES_RHYDON", 55), ("SPECIES_URSARING", 55)]),
    "TRAINER_BRICE": ("blackthorn", [
        ("SPECIES_AGGRON", 54), ("SPECIES_SANDSLASH", 53), ("SPECIES_GLIGAR", 53)]),
    "TRAINER_DAISUKE": ("blackthorn", [
        ("SPECIES_MACHAMP", 54), ("SPECIES_HARIYAMA", 54)]),

    # ---- Kanto trainers moved off FRLG ids (south_isles.KANTO_TRAINERS) --
    # BLAINE's quiz-door staff: UU, under his Lv 42 six.
    "TRAINER_PLASTIC_OX_CINNABAR_QUINN": ("cinnabar", [
        ("SPECIES_NINETALES", 38), ("SPECIES_MAGMAR", 38)]),
    "TRAINER_PLASTIC_OX_CINNABAR_ERIK": ("cinnabar", [
        ("SPECIES_ELECTRODE", 38), ("SPECIES_RAPIDASH", 38)]),
    "TRAINER_PLASTIC_OX_CINNABAR_AVERY": ("cinnabar", [
        ("SPECIES_KINGLER", 39), ("SPECIES_GOLDUCK", 39), ("SPECIES_TORKOAL", 39)]),
    "TRAINER_PLASTIC_OX_CINNABAR_RAMON": ("cinnabar", [
        ("SPECIES_PERSIAN", 39), ("SPECIES_MUK", 39)]),
    "TRAINER_PLASTIC_OX_CINNABAR_DEREK": ("cinnabar", [
        ("SPECIES_MAGMAR", 40), ("SPECIES_HYPNO", 40), ("SPECIES_CAMERUPT", 40)]),
    "TRAINER_PLASTIC_OX_CINNABAR_DUSTY": ("cinnabar", [
        ("SPECIES_NINETALES", 40), ("SPECIES_ARBOK", 40)]),
    "TRAINER_PLASTIC_OX_CINNABAR_ZAC": ("cinnabar", [
        ("SPECIES_RAPIDASH", 41), ("SPECIES_ELECTRODE", 41), ("SPECIES_MAGCARGO", 41)]),
    # The Mansion's burglars and scientists: UUBL, from the floors' own tables.
    "TRAINER_PLASTIC_OX_MANSION_ARNIE": ("mossdeep", [
        ("SPECIES_MUK", 44), ("SPECIES_WEEZING", 44), ("SPECIES_RATICATE", 44)]),
    "TRAINER_PLASTIC_OX_MANSION_SIMON": ("mossdeep", [
        ("SPECIES_MAGMAR", 45), ("SPECIES_NINETALES", 45)]),
    "TRAINER_PLASTIC_OX_MANSION_BRAYDON": ("mossdeep", [
        ("SPECIES_ELECTABUZZ", 45), ("SPECIES_ELECTRODE", 45), ("SPECIES_HYPNO", 46)]),
    "TRAINER_PLASTIC_OX_MANSION_LEWIS": ("mossdeep", [
        ("SPECIES_HOUNDOOM", 46), ("SPECIES_MAROWAK", 46)]),
    "TRAINER_PLASTIC_OX_MANSION_IVAN": ("mossdeep", [
        ("SPECIES_DUSCLOPS", 46), ("SPECIES_DITTO", 46), ("SPECIES_ELECTABUZZ", 47)]),

    # ---- Gym 6, Mossdeep, UUBL cap 50 ------------------------------------
    # Singles. The maintainer's requested ADV UUBL six (2026-11-29), hand-authored
    # in authored_trainers.party; Miltank and Regirock are signature exceptions.
    "TRAINER_PLASTIC_OX_TATELIZA": ("mossdeep", [
        ("SPECIES_SLOWBRO", 50), ("SPECIES_LUDICOLO", 50), ("SPECIES_MILTANK", 50),
        ("SPECIES_REGIROCK", 50), ("SPECIES_ALAKAZAM", 50), ("SPECIES_BLAZIKEN", 50)]),

    # ---- Gym 7, Saffron, OU cap 55 ---------------------------------------
    # BRUNO is the OU Gym 7 (story bible), on the Saffron cap beside GIOVANNI
    # rather than on Mossdeep's UUBL cap. His six are the maintainer's
    # requested ADV OU team (2026-11-27), hand-authored in
    # authored_trainers.party; four of them are signature exceptions below.
    "TRAINER_PLASTIC_OX_BRUNO": ("saffron", [
        ("SPECIES_ZAPDOS", 55), ("SPECIES_LUDICOLO", 53), ("SPECIES_BLAZIKEN", 54),
        ("SPECIES_HERACROSS", 55), ("SPECIES_REGIROCK", 54), ("SPECIES_CELEBI", 54)]),
    # Dojo BLACK BELTS: optional sight battles on either side of the mat.
    "TRAINER_PLASTIC_OX_DOJO_KENJI": ("saffron", [
        ("SPECIES_HITMONLEE", 52), ("SPECIES_GOLEM", 51), ("SPECIES_URSARING", 51)]),
    "TRAINER_PLASTIC_OX_DOJO_NOB": ("saffron", [
        ("SPECIES_HITMONCHAN", 52), ("SPECIES_POLIWRATH", 52), ("SPECIES_PRIMEAPE", 51)]),
    # Dojo students by the wall: a step below KENJI and NOB.
    "TRAINER_PLASTIC_OX_DOJO_RYOTA": ("saffron", [
        ("SPECIES_MACHAMP", 51), ("SPECIES_MEDICHAM", 50)]),
    "TRAINER_PLASTIC_OX_DOJO_DAISUKE": ("saffron", [
        ("SPECIES_HARIYAMA", 51), ("SPECIES_BRELOOM", 50)]),
    "TRAINER_PLASTIC_OX_SILPHGRUNT1": ("saffron", [
        ("SPECIES_MACHAMP", 52), ("SPECIES_JYNX", 52), ("SPECIES_WEEZING", 51),
        ("SPECIES_HARIYAMA", 51), ("SPECIES_DUSCLOPS", 50), ("SPECIES_KADABRA", 52)]),
    "TRAINER_PLASTIC_OX_SILPHGRUNT2": ("saffron", [
        ("SPECIES_STEELIX", 52), ("SPECIES_EXEGGUTOR", 52), ("SPECIES_SLOWBRO", 51),
        ("SPECIES_MAGNETON", 52), ("SPECIES_DODRIO", 50), ("SPECIES_CLOYSTER", 52)]),
    "TRAINER_PLASTIC_OX_SILPHGRUNT3": ("saffron", [
        ("SPECIES_DRAGONITE", 53), ("SPECIES_KINGDRA", 52), ("SPECIES_ARMALDO", 51),
        ("SPECIES_URSARING", 51), ("SPECIES_LINOONE", 50), ("SPECIES_MAROWAK", 51)]),
    "TRAINER_PLASTIC_OX_GIOVANNI": ("saffron", [
        ("SPECIES_TYRANITAR", 55), ("SPECIES_SALAMENCE", 55), ("SPECIES_METAGROSS", 55),
        ("SPECIES_FORRETRESS", 54), ("SPECIES_GENGAR", 53), ("SPECIES_STARMIE", 54)]),

    # ---- Route 115, the OU road from Route 34 to Meteor Falls, cap 55 -----
    # Opens with Saffron (Space Center flag), before or after Bruno/Silph.
    # Koichi coaches the beach dojo and is the route's six-Pokemon boss; the
    # rest keep their RS identities (fighters, Hector's collector pair, the
    # triathlete, the ninja, two psychics) at the OU band.
    "TRAINER_KOICHI": ("saffron", [
        ("SPECIES_MACHAMP", 55), ("SPECIES_HARIYAMA", 54), ("SPECIES_HITMONTOP", 54),
        ("SPECIES_HERACROSS", 54), ("SPECIES_MEDICHAM", 53), ("SPECIES_POLIWRATH", 53)]),
    "TRAINER_TIMOTHY_1": ("saffron", [
        ("SPECIES_URSARING", 53), ("SPECIES_KANGASKHAN", 53), ("SPECIES_TAUROS", 52)]),
    "TRAINER_NOB_1": ("saffron", [
        ("SPECIES_PRIMEAPE", 52), ("SPECIES_PINSIR", 53)]),
    "TRAINER_CYNDY_1": ("saffron", [
        ("SPECIES_HITMONCHAN", 52), ("SPECIES_MACHOKE", 52)]),
    "TRAINER_HECTOR": ("saffron", [
        ("SPECIES_SEVIPER", 52), ("SPECIES_SPINDA", 51), ("SPECIES_KECLEON", 52)]),
    "TRAINER_KYRA": ("saffron", [
        ("SPECIES_DODRIO", 53), ("SPECIES_SWELLOW", 52)]),
    "TRAINER_JAIDEN": ("saffron", [
        ("SPECIES_NINJASK", 52), ("SPECIES_CROBAT", 52), ("SPECIES_SWALOT", 51)]),
    "TRAINER_HELENE": ("saffron", [
        ("SPECIES_HITMONLEE", 53), ("SPECIES_GRANBULL", 52)]),
    "TRAINER_ALIX": ("saffron", [
        ("SPECIES_ALAKAZAM", 53), ("SPECIES_GARDEVOIR", 53)]),
    "TRAINER_MARLENE": ("saffron", [
        ("SPECIES_GRUMPIG", 52), ("SPECIES_XATU", 52)]),

    # ---- Gym 8, Blackthorn, OU cap 60 ------------------------------------
    "TRAINER_PLASTIC_OX_CLAIR": ("blackthorn", [
        ("SPECIES_CLOYSTER", 59), ("SPECIES_DUGTRIO", 58), ("SPECIES_REGICE", 58), ("SPECIES_METAGROSS", 59), ("SPECIES_GENGAR", 58), ("SPECIES_KINGDRA", 58)]),
    "TRAINER_PLASTIC_OX_VICTORYROAD": ("victoryroad", [
        ("SPECIES_HITMONLEE", 58), ("SPECIES_SHARPEDO", 58), ("SPECIES_QUAGSIRE", 58), ("SPECIES_GRUMPIG", 58), ("SPECIES_NIDOKING", 58), ("SPECIES_SOLROCK", 58)]),

    # ---- League and post-game, OU cap 62-64 ------------------------------
    "TRAINER_PLASTIC_OX_WALLACE": ("league", [
        ("SPECIES_SALAMENCE", 62), ("SPECIES_CLAYDOL", 62), ("SPECIES_SNORLAX", 62), ("SPECIES_JIRACHI", 61), ("SPECIES_HARIYAMA", 61), ("SPECIES_MILOTIC", 61)]),
    "TRAINER_PLASTIC_OX_STEVEN": ("league", [
        ("SPECIES_METAGROSS", 62), ("SPECIES_SKARMORY", 62), ("SPECIES_JOLTEON", 62), ("SPECIES_SWAMPERT", 62), ("SPECIES_MOLTRES", 61), ("SPECIES_GENGAR", 61)]),
    "TRAINER_PLASTIC_OX_LEAGUELANCE": ("league", [
        ("SPECIES_SWAMPERT", 62), ("SPECIES_TYRANITAR", 62), ("SPECIES_FORRETRESS", 62), ("SPECIES_REGISTEEL", 61), ("SPECIES_SALAMENCE", 61), ("SPECIES_AERODACTYL", 62)]),
    "TRAINER_PLASTIC_OX_BLUE": ("postgame", [
        ("SPECIES_ZAPDOS", 64), ("SPECIES_CELEBI", 64), ("SPECIES_HERACROSS", 64), ("SPECIES_SWAMPERT", 63), ("SPECIES_METAGROSS", 64), ("SPECIES_CHARIZARD", 63)]),
    "TRAINER_PLASTIC_OX_BILL": ("postgame", [
        ("SPECIES_RAIKOU", 64), ("SPECIES_STARMIE", 64), ("SPECIES_DUGTRIO", 63), ("SPECIES_BLISSEY", 63), ("SPECIES_SUICUNE", 63), ("SPECIES_SNORLAX", 64)]),
}

# Left alone on purpose, with the reason recorded in the report.
KEEP_AS_IS = {
    "TRAINER_PLASTIC_OX_ARTICUNO_SAGE": "Authored UUBL legendary challenge; canonical team in alpha/seafoam/trainers.party.",
    "TRAINER_PLASTIC_OX_ENTEI_SAGE": "Authored UUBL legendary challenge; canonical team in alpha/cinnabar/trainers.party.",
    "TRAINER_PLASTIC_OX_MOLTRES_SAGE": "Authored ADV OU legendary challenge on the Tin Tower roof; canonical team in alpha/tin_tower/trainers.party.",
    "TRAINER_PLASTIC_OX_CELEBI_SAGE": "Authored ADV OU legendary challenge at the Ilex shrine (after badge 6 + GS BALL); canonical team in alpha/celebi/trainers.party.",
    "TRAINER_PLASTIC_OX_ZAPDOS_SAGE": "Authored ADV OU legendary challenge at the Goldenrod Radio Tower; canonical team in alpha/clear_bell/trainers.party.",
    "TRAINER_PLASTIC_OX_SUICUNE_SAGE": "MORTY as SUICUNE's sage under the Burned Tower, ADV OU; canonical team in alpha/clear_bell/trainers.party.",
    "TRAINER_PLASTIC_OX_JIRACHI_SAGE": "Authored ADV OU legendary challenge in the Meteor Falls Bagon chamber; canonical team in alpha/meteor_falls/trainers.party.",
    # The task's designated format reference. Already six LC-legal Pokemon at
    # exactly the Gym 1 cap, all obtainable before Gym 1.
    "TRAINER_PLASTIC_OX_ROXANNE": "designated format reference; already a legal six",
    # Metamon showcase battle wired into sMetamonTrainers[]; its id must stay
    # stable and its Elite-Four roster is the point of the fight.
    "TRAINER_PLASTIC_OX_LANCE": "metamon showcase trainer in Oldale Town",
    # Not an opponent: GivePlasticOxPlayerParty() builds the player's own
    # starting party from this template (src/new_game.c).
    "TRAINER_PLASTIC_OX_PLAYER": "player party template, not a battled trainer",
    # Project Equilibrium trials (Weather Institute, RU, cap 36). Hand-authored
    # rain (Devon) and sun (Silph) teams; plastic_ox/demo/test_weather_institute.py
    # re-checks every species and move against the 'fortree' checkpoint.
    "TRAINER_PLASTIC_OX_WEATHER_DEVON": "authored ADV RU rain team; Devon trial 1",
    "TRAINER_PLASTIC_OX_WEATHER": "authored ADV RU sun team; Silph trial 2 (VALE)",
    # Post-game final boss on the Cerulean Cave summit. The ADV Ubers team is
    # the requested design (Mewtwo, Kyogre, Latios, Deoxys-A); it sits outside
    # every story checkpoint on purpose and is checked by test_cerulean_cave.py.
    "TRAINER_PLASTIC_OX_RED": "authored ADV Ubers final boss; Cerulean Cave summit",
}
# Battle Frontier opponents: the block is a placeholder; src/plastic_ox_frontier.c
# builds each party from plastic_ox/frontier/ at battle time (alpha/frontier.py).
KEEP_AS_IS.update({f"TRAINER_PLASTIC_OX_FRONTIER_{t}": "Battle Frontier house; party drawn from plastic_ox/frontier/ at battle time"
                   for t in ("LC", "PU", "NU", "RU", "UU", "UBERS", "OU")})

# The five one-dancer battles were merged into TRAINER_PLASTIC_OX_KIMONO_TROUPE
# (2026-11-25). Their ids stay (save data); nothing battles them any more.
KEEP_AS_IS.update({f"TRAINER_PLASTIC_OX_KIMONO{s}": "retired; superseded by TRAINER_PLASTIC_OX_KIMONO_TROUPE"
                   for s in ("VAPOREON", "JOLTEON", "FLAREON", "ESPEON", "UMBREON")})

# Hand-authored parties. Every trainer listed in this file keeps its ROSTERS
# entry (so test_trainer_teams_v2.py still checks species, tiers, levels and
# move legality), but the generator never rewrites it: the block in
# src/data/trainers.party must equal this file's block. To tune a generated
# team by hand, move its block here instead of editing trainers.party alone,
# or the next full run will undo the edit.
AUTHORED_PARTIES = Path(__file__).resolve().parent / "authored_trainers.party"
AUTHORED_TRAINERS = set(re.findall(r"^=== (\w+) ===", AUTHORED_PARTIES.read_text(), re.M))

# Endgame sets retain the ROSTERS species/levels but have authored roles,
# inherited/egg moves and explicit Hidden Power IVs. The league overlay owns
# these parties; generic move fallback must not strip their setup moves.
LEAGUE_PARTIES = P.ROOT / "plastic_ox/alpha/league/trainers.party"
AUTHORED_LEAGUE = set(re.findall(r"^=== (\w+) ===", LEAGUE_PARTIES.read_text(), re.M))
KEEP_AS_IS.update({tid: "Authored endgame set; alpha/league/trainers.party" for tid in AUTHORED_LEAGUE})

TOURNAMENT_PARTIES = P.ROOT / "plastic_ox/alpha/tournament/trainers.party"
KEEP_AS_IS.update({tid: "Authored tournament/sage set; alpha/tournament/trainers.party"
                   for tid in re.findall(r"^=== (\w+) ===", TOURNAMENT_PARTIES.read_text(), re.M)})

# The Dance Theater troupe fights with its five Eeveelutions, but
# Vaporeon/Jolteon/Espeon/Umbreon are UUBL/OU and the fight unlocks at two
# badges (NU). The signature is kept as designed and reported as an exception;
# EEVEE and FLAREON obey the rules strictly.
SIGNATURE_EXCEPTIONS = {
    # Whitney's requested ADV PU roster includes three species the player
    # cannot catch before Gym 2. All three are PU-tier species.
    "TRAINER_PLASTIC_OX_WHITNEY": ["SPECIES_MINUN", "SPECIES_YANMA",
                                   "SPECIES_LICKITUNG"],
    "TRAINER_PLASTIC_OX_KIMONO_TROUPE": ["SPECIES_JOLTEON", "SPECIES_VAPOREON",
                                         "SPECIES_UMBREON", "SPECIES_ESPEON"],
    # Blaine's requested fixed six: these four are not catchable by Cinnabar.
    "TRAINER_PLASTIC_OX_BLAINE": ["SPECIES_OMASTAR", "SPECIES_KANGASKHAN",
                                  "SPECIES_MISDREAVUS", "SPECIES_SOLROCK"],
    # Bruno's requested fixed six: these four are not obtainable by Saffron
    # (three are one-off legendaries the player meets later or elsewhere).
    # Tate & Liza's requested fixed six: neither is obtainable by Mossdeep.
    "TRAINER_PLASTIC_OX_TATELIZA": ["SPECIES_MILTANK", "SPECIES_REGIROCK"],
    "TRAINER_PLASTIC_OX_BRUNO": ["SPECIES_ZAPDOS", "SPECIES_HERACROSS",
                                 "SPECIES_REGIROCK", "SPECIES_CELEBI"],
}

# Fixed ADV PU sets for Whitney. Her trainer-only move access permits the
# underleveled Yanma, Ariados, and Minun to use their competitive roles at the
# Gym 2 level cap. IVs give 70-power Hidden Power Flying, Steel, or Fighting.
WHITNEY_COMPETITIVE_TEAM = {
    "SPECIES_MINUN": dict(item="Petaya Berry", ability="Minus", nature="Timid",
        evs=dict(spa=252, spd=4, spe=252), ivs=None,
        moves=["MOVE_ENCORE", "MOVE_SUBSTITUTE", "MOVE_BATON_PASS", "MOVE_THUNDERBOLT"],
        set_name="Encore Substitute Pass"),
    "SPECIES_YANMA": dict(item="Liechi Berry", ability="Compound Eyes", nature="Jolly",
        evs={"atk": 252, "def": 4, "spe": 252}, hp_type="Flying",
        ivs={"hp": 30, "atk": 30, "def": 30, "spa": 30, "spd": 30, "spe": 31},
        moves=["MOVE_SUBSTITUTE", "MOVE_HYPNOSIS", "MOVE_REVERSAL", "MOVE_HIDDEN_POWER"],
        set_name="Substitute Hypnosis"),
    "SPECIES_MAWILE": dict(item="Leftovers", ability="Intimidate", nature="Adamant",
        evs=dict(hp=132, atk=252, spe=124), hp_type="Steel",
        ivs={"hp": 31, "atk": 31, "def": 31, "spa": 31, "spd": 30, "spe": 31},
        moves=["MOVE_SWORDS_DANCE", "MOVE_BRICK_BREAK", "MOVE_HIDDEN_POWER", "MOVE_SUBSTITUTE"],
        set_name="Swords Dance Substitute"),
    "SPECIES_ARIADOS": dict(item="Leftovers", ability="Swarm", nature="Adamant",
        evs={"hp": 48, "atk": 252, "def": 12, "spe": 196}, hp_type="Flying",
        ivs={"hp": 30, "atk": 30, "def": 30, "spa": 30, "spd": 30, "spe": 31},
        moves=["MOVE_AGILITY", "MOVE_SLUDGE_BOMB", "MOVE_SIGNAL_BEAM", "MOVE_HIDDEN_POWER"],
        set_name="Agility"),
    "SPECIES_LICKITUNG": dict(item="Leftovers", ability="Own Tempo", nature="Careful",
        evs=dict(hp=252, atk=4, spd=252), ivs=None,
        moves=["MOVE_CURSE", "MOVE_REST", "MOVE_SLEEP_TALK", "MOVE_BODY_SLAM"],
        set_name="CurseTung"),
    "SPECIES_DRAGONAIR": dict(item="Leftovers", ability="Shed Skin", nature="Adamant",
        evs=dict(atk=252, spd=4, spe=252), hp_type="Fighting",
        ivs={"hp": 30, "atk": 30, "def": 30, "spa": 30, "spd": 30, "spe": 30},
        moves=["MOVE_DRAGON_DANCE", "MOVE_DOUBLE_EDGE", "MOVE_IRON_TAIL", "MOVE_HIDDEN_POWER"],
        set_name="Dragon Dance"),
}

# Fixed ADV sets for Morty (gym3, NU cap 30), requested verbatim; all Lv30.
# His moves are a trainer-only exception like Whitney's/Winona's. IVs give
# Hidden Power Ghost (Hitmonchan) and Hidden Power Fire (Haunter, Roselia).
MORTY = "TRAINER_PLASTIC_OX_MORTY"
MORTY_COMPETITIVE_TEAM = {
    "SPECIES_HITMONCHAN": dict(item="Leftovers", ability="Keen Eye", nature="Adamant",
        evs=dict(hp=88, atk=252, spe=168), hp_type="Ghost", ivs={"def": 30, "spd": 30},
        moves=["MOVE_EARTHQUAKE", "MOVE_HIDDEN_POWER", "MOVE_MACH_PUNCH", "MOVE_SKY_UPPERCUT"]),
    "SPECIES_PELIPPER": dict(item="Leftovers", ability="Keen Eye", nature="Bold", gender="M",
        evs=dict(hp=236, def_=252, spe=20), ivs={"atk": 0},
        moves=["MOVE_ICE_BEAM", "MOVE_PROTECT", "MOVE_SURF", "MOVE_TOXIC"]),
    "SPECIES_HAUNTER": dict(item="Petaya Berry", ability="Levitate", nature="Timid", gender="F",
        evs=dict(spa=252, spd=4, spe=252), hp_type="Fire", ivs={"atk": 2, "spa": 30, "spe": 30},
        moves=["MOVE_HIDDEN_POWER", "MOVE_PSYCHIC", "MOVE_SUBSTITUTE", "MOVE_THUNDERBOLT"]),
    "SPECIES_ROSELIA": dict(item="Leftovers", ability="Natural Cure", nature="Calm", gender="F",
        evs=dict(hp=252, def_=4, spd=252), hp_type="Fire", ivs={"atk": 2, "spa": 30, "spe": 30},
        moves=["MOVE_GIGA_DRAIN", "MOVE_HIDDEN_POWER", "MOVE_SPIKES", "MOVE_SYNTHESIS"]),
    "SPECIES_RELICANTH": dict(item="Leftovers", ability="Swift Swim", nature="Adamant", gender="M",
        evs=dict(hp=160, atk=252, spe=96), ivs=None,
        moves=["MOVE_EARTHQUAKE", "MOVE_ROCK_SLIDE", "MOVE_SUBSTITUTE", "MOVE_TOXIC"]),
    "SPECIES_KECLEON": dict(item="Leftovers", ability="Color Change", nature="Careful", gender="M",
        happiness=255, evs=dict(hp=252, def_=4, spd=252), ivs=None,
        moves=["MOVE_REST", "MOVE_RETURN", "MOVE_SHADOW_BALL", "MOVE_THUNDER_WAVE"]),
}

# Fixed ADV sets for Winona (Fortree, RU cap 36), requested verbatim. Every
# species is legal at 'fortree'; her moves (Belly Drum, Thunder Wave on
# Octillery, ...) are a trainer-only exception like Whitney's. IVs give
# Hidden Power Electric (Octillery) and Hidden Power Flying (Poliwrath).
WINONA = "TRAINER_PLASTIC_OX_WINONA"
WINONA_COMPETITIVE_TEAM = {
    "SPECIES_OCTILLERY": dict(item="Lum Berry", ability="Suction Cups", nature="Modest",
        gender="F", evs=dict(hp=244, def_=12, spa=252), hp_type="Electric",
        ivs={"atk": 3, "spa": 30},
        moves=["MOVE_FIRE_BLAST", "MOVE_HIDDEN_POWER", "MOVE_SURF", "MOVE_THUNDER_WAVE"]),
    "SPECIES_AGGRON": dict(item="Leftovers", ability="Sturdy", nature="Adamant",
        gender="M", evs=dict(hp=160, atk=252, spd=12, spe=84), ivs=None,
        moves=["MOVE_FOCUS_PUNCH", "MOVE_ROCK_SLIDE", "MOVE_SUBSTITUTE", "MOVE_THUNDER_WAVE"]),
    "SPECIES_CAMERUPT": dict(item="Choice Band", ability="Magma Armor", nature="Adamant",
        gender="M", evs=dict(atk=252, spd=4, spe=252), ivs=None,
        moves=["MOVE_EARTHQUAKE", "MOVE_EXPLOSION", "MOVE_OVERHEAT", "MOVE_ROCK_SLIDE"]),
    "SPECIES_CLEFABLE": dict(item="Leftovers", ability="Cute Charm", nature="Calm",
        gender="F", evs=dict(hp=248, def_=8, spd=252), ivs={"atk": 0},
        moves=["MOVE_ENCORE", "MOVE_SEISMIC_TOSS", "MOVE_SOFT_BOILED", "MOVE_THUNDER_WAVE"]),
    "SPECIES_POLIWRATH": dict(item="Salac Berry", ability="Damp", nature="Adamant",
        gender="M", evs=dict(hp=28, atk=252, def_=20, spe=208), hp_type="Flying",
        ivs={"spa": 30, "spd": 30, "spe": 30},
        moves=["MOVE_BELLY_DRUM", "MOVE_BRICK_BREAK", "MOVE_HIDDEN_POWER", "MOVE_SUBSTITUTE"]),
    "SPECIES_XATU": dict(item="Leftovers", ability="Early Bird", nature="Timid",
        gender="M", evs=dict(hp=252, def_=80, spe=176), ivs={"atk": 0},
        moves=["MOVE_PSYCHIC", "MOVE_REFLECT", "MOVE_REST", "MOVE_THUNDER_WAVE"]),
}
# Fixed ADV sets for Blaine (Cinnabar, UU cap 42), requested verbatim; all Lv42.
# Moves are a trainer-only exception like Whitney's/Winona's/Morty's. IVs give
# Hidden Power Electric (Omastar), Ground (Arcanine: standard 30 SpA/30 SpD
# spread, none was requested) and Ice (Misdreavus).
BLAINE = "TRAINER_PLASTIC_OX_BLAINE"
BLAINE_COMPETITIVE_TEAM = {
    "SPECIES_OMASTAR": dict(item="Leftovers", ability="Shell Armor", nature="Modest",
        evs=dict(hp=252, def_=108, spa=64, spe=84), hp_type="Electric", ivs={"atk": 3, "spa": 30},
        moves=["MOVE_SURF", "MOVE_SPIKES", "MOVE_HIDDEN_POWER", "MOVE_ICE_BEAM"]),
    "SPECIES_VILEPLUME": dict(item="Leftovers", ability="Chlorophyll", nature="Impish",
        evs=dict(hp=252, def_=176, spd=80), ivs=None,
        moves=["MOVE_SWORDS_DANCE", "MOVE_SLUDGE_BOMB", "MOVE_STUN_SPORE", "MOVE_MOONLIGHT"]),
    "SPECIES_ARCANINE": dict(item="Leftovers", ability="Intimidate", nature="Naive",
        evs=dict(atk=80, spa=252, spe=176), hp_type="Ground", ivs={"spa": 30, "spd": 30},
        moves=["MOVE_FIRE_BLAST", "MOVE_CRUNCH", "MOVE_HIDDEN_POWER", "MOVE_EXTREME_SPEED"]),
    "SPECIES_KANGASKHAN": dict(item="Leftovers", ability="Early Bird", nature="Adamant",
        evs=dict(hp=252, atk=24, spd=192, spe=40), ivs=None,
        moves=["MOVE_BODY_SLAM", "MOVE_EARTHQUAKE", "MOVE_COUNTER", "MOVE_REST"]),
    "SPECIES_MISDREAVUS": dict(item="Leftovers", ability="Levitate", nature="Calm",
        evs=dict(hp=248, def_=80, spd=176, spe=4), hp_type="Ice", ivs={"atk": 3, "spe": 30},
        moves=["MOVE_THUNDERBOLT", "MOVE_HIDDEN_POWER", "MOVE_THUNDER_WAVE", "MOVE_PAIN_SPLIT"]),
    "SPECIES_SOLROCK": dict(item="Choice Band", ability="Levitate", nature="Adamant",
        evs=dict(hp=64, atk=252, spe=192), ivs=None,
        moves=["MOVE_ROCK_SLIDE", "MOVE_EARTHQUAKE", "MOVE_EXPLOSION", "MOVE_SHADOW_BALL"]),
}
for _set in [*WINONA_COMPETITIVE_TEAM.values(), *MORTY_COMPETITIVE_TEAM.values(),
             *BLAINE_COMPETITIVE_TEAM.values()]:
    # "def" is a keyword, so dict() literals above spell it def_.
    _set["evs"] = {k.rstrip("_"): v for k, v in _set["evs"].items()}
    _set["ivs"] = {s: (_set["ivs"] or {}).get(s, 31)
                   for s in ("hp", "atk", "def", "spa", "spd", "spe")} if _set["ivs"] else None

OPENING_CHECKPOINTS = {"start", "route103", "route29", "route2south",
                       "ilex", "route2north", "route46"}

# ---------------------------------------------------------------------------
# Set construction
# ---------------------------------------------------------------------------
MOVE_META = P.load_move_meta()
TYPES = P.load_species_types()
ABILITIES = P.load_abilities()
for _alias, _target in P.load_species_aliases().items():
    ABILITIES.setdefault(_alias, ABILITIES.get(_target, []))

# Status / utility moves worth a slot, best first. Used both to derive sets for
# species with no tier-dex entry and to substitute for a move that is not yet
# legal at the trainer's level.
UTILITY_PRIORITY = [
    "MOVE_SPIKES", "MOVE_TOXIC", "MOVE_THUNDER_WAVE", "MOVE_WILL_O_WISP",
    "MOVE_HYPNOSIS", "MOVE_SLEEP_POWDER", "MOVE_STUN_SPORE", "MOVE_CONFUSE_RAY",
    "MOVE_ENCORE", "MOVE_YAWN", "MOVE_ROAR", "MOVE_GROWL", "MOVE_LEER",
    "MOVE_TAIL_WHIP", "MOVE_SWORDS_DANCE", "MOVE_CALM_MIND", "MOVE_AGILITY",
    "MOVE_LEECH_SEED", "MOVE_REFLECT", "MOVE_LIGHT_SCREEN", "MOVE_SAFEGUARD",
    "MOVE_SUBSTITUTE", "MOVE_PROTECT", "MOVE_DOUBLE_TEAM", "MOVE_SAND_ATTACK",
    "MOVE_SWAGGER", "MOVE_SNATCH", "MOVE_BATON_PASS", "MOVE_RECOVER",
    "MOVE_SOFT_BOILED", "MOVE_REST", "MOVE_SLACK_OFF", "MOVE_SCREECH",
    "MOVE_CURSE", "MOVE_PURSUIT", "MOVE_KNOCK_OFF",
]

# Same-role replacements, tried in order when a set move is not legal yet.
ROLE_FALLBACK = {
    "MOVE_HIDDEN_POWER": ["MOVE_RETURN", "MOVE_SWIFT"],
    "MOVE_SUBSTITUTE": ["MOVE_PROTECT", "MOVE_ENDURE"],
    "MOVE_EXPLOSION": ["MOVE_SELF_DESTRUCT", "MOVE_DOUBLE_EDGE"],
    "MOVE_EARTHQUAKE": ["MOVE_ROCK_SLIDE", "MOVE_MAGNITUDE"],
    "MOVE_ROCK_SLIDE": ["MOVE_EARTHQUAKE", "MOVE_ROCK_TOMB"],
    "MOVE_BLAZE_KICK": ["MOVE_HI_JUMP_KICK", "MOVE_CLOSE_COMBAT"],
    "MOVE_HI_JUMP_KICK": ["MOVE_BLAZE_KICK", "MOVE_CLOSE_COMBAT"],
    "MOVE_GIGA_DRAIN": ["MOVE_LEECH_LIFE", "MOVE_ABSORB", "MOVE_MEGA_DRAIN"],
    "MOVE_LEECH_LIFE": ["MOVE_GIGA_DRAIN", "MOVE_ABSORB"],
    "MOVE_MEGA_DRAIN": ["MOVE_GIGA_DRAIN", "MOVE_ABSORB"],
    "MOVE_HYDRO_PUMP": ["MOVE_SURF", "MOVE_WATER_PULSE"],
    "MOVE_SURF": ["MOVE_HYDRO_PUMP", "MOVE_WATER_PULSE"],
    "MOVE_WATER_PULSE": ["MOVE_SURF", "MOVE_HYDRO_PUMP"],
    "MOVE_DRAGON_CLAW": ["MOVE_OUTRAGE", "MOVE_DRAGON_PULSE"],
    "MOVE_OUTRAGE": ["MOVE_DRAGON_CLAW", "MOVE_DRAGON_PULSE"],
    "MOVE_PSYCHIC": ["MOVE_PSYBEAM", "MOVE_CONFUSION"],
    "MOVE_PSYBEAM": ["MOVE_PSYCHIC", "MOVE_CONFUSION"],
    "MOVE_FLAMETHROWER": ["MOVE_FIRE_PUNCH", "MOVE_FIRE_SPIN"],
    "MOVE_FIRE_BLAST": ["MOVE_FLAMETHROWER", "MOVE_FIRE_PUNCH"],
    "MOVE_FIRE_PUNCH": ["MOVE_FLAMETHROWER", "MOVE_WILL_O_WISP"],
    "MOVE_SLUDGE_BOMB": ["MOVE_SLUDGE", "MOVE_POISON_JAB"],
    "MOVE_SLUDGE": ["MOVE_SLUDGE_BOMB", "MOVE_POISON_JAB"],
    "MOVE_ROCK_TOMB": ["MOVE_ROCK_SLIDE", "MOVE_EARTHQUAKE"],
    "MOVE_SHADOW_BALL": ["MOVE_PUNISH", "MOVE_BITTER_MALICE"],
    "MOVE_CRUNCH": ["MOVE_BITE", "MOVE_PURSUIT"],
    "MOVE_IRON_TAIL": ["MOVE_IRON_HEAD", "MOVE_ROCK_SMASH"],
    "MOVE_DOUBLE_EDGE": ["MOVE_RETURN", "MOVE_TAKE_DOWN"],
    "MOVE_AERIAL_ACE": ["MOVE_WING_ATTACK", "MOVE_PURSUIT"],
    "MOVE_BOOMBURST": ["MOVE_HYPER_VOICE", "MOVE_TAKE_DOWN"],
    "MOVE_HYPER_VOICE": ["MOVE_BOOMBURST", "MOVE_TAKE_DOWN"],
}


# Gen 3 attacking-move preference, best first. Used to order the derived sets
# so a Water type reaches for Surf rather than the 130-power Blizzard TM, and a
# Grass type for Giga Drain rather than Solar Beam.
MOVE_RANK = [
    "MOVE_SPITE", "MOVE_HIDDEN_POWER", "MOVE_TOXIC", "MOVE_SUBSTITUTE",
    "MOVE_SURF", "MOVE_GIGA_DRAIN", "MOVE_EARTHQUAKE", "MOVE_ROCK_SLIDE",
    "MOVE_THUNDERBOLT", "MOVE_FLAMETHROWER", "MOVE_ICE_BEAM", "MOVE_PSYCHIC",
    "MOVE_SHADOW_BALL", "MOVE_SLUDGE_BOMB", "MOVE_DRAGON_CLAW", "MOVE_CRUNCH",
    "MOVE_ROCK_TOMB", "MOVE_EARTHQUAKE", "MOVE_BLAZE_KICK", "MOVE_HI_JUMP_KICK",
    "MOVE_CLOSE_COMBAT", "MOVE_LEECH_LIFE", "MOVE_BUG_BITE", "MOVE_AERIAL_ACE",
    "MOVE_WING_ATTACK", "MOVE_PECK", "MOVE_IRON_TAIL", "MOVE_IRON_HEAD",
    "MOVE_ROCK_SMASH", "MOVE_FIRE_PUNCH", "MOVE_ICE_PUNCH", "MOVE_THUNDER_PUNCH",
    "MOVE_MUD_SHOT", "MOVE_MUD_SLAP", "MOVE_WATER_PULSE", "MOVE_HYDRO_PUMP",
    "MOVE_CROSS_CHOP", "MOVE_ROCK_SMASH", "MOVE_BODY_SLAM", "MOVE_DOUBLE_EDGE",
    "MOVE_RETURN", "MOVE_SWIFT", "MOVE_HYPER_VOICE", "MOVE_TAKEDOWN",
    "MOVE_FACADE", "MOVE_REVERSAL", "MOVE_PURSUIT", "MOVE_PURSUIT",
    "MOVE_SCRATCH", "MOVE_TACKLE", "MOVE_POUND", "MOVE_QUICK_ATTACK",
    "MOVE_SOLAR_BEAM", "MOVE_BLIZZARD", "MOVE_FIRE_BLAST", "MOVE_HYPER_BEAM",
    "MOVE_HEADBUTT", "MOVE_SWAGGER", "MOVE_THIEF", "MOVE_KNOCK_OFF",
    "MOVE_SNATCH", "MOVE_FLAMETHROWER", "MOVE_SURF", "MOVE_DIG", "MOVE_BOOMBURST",
]
MOVE_RANK_INDEX = {m: i for i, m in enumerate(dict.fromkeys(MOVE_RANK))}
DEFAULT_RANK = len(MOVE_RANK_INDEX) + 40


def _rank(move: str, power: int) -> tuple:
    return (MOVE_RANK_INDEX.get(move, DEFAULT_RANK - min(power, 40)), -power)

DEFAULT_ITEM_BY_KIND = {
    "physical": "Choice Band", "sweep": "Leftovers", "special": "Leftovers",
    "wall": "Leftovers", "status": "Lum Berry",
}


NATURES = {
    ("atk", "spa"): "Adamant", ("atk", "spd"): "Jolly", ("atk", "spe"): "Adamant",
    ("spa", "atk"): "Modest", ("spa", "spd"): "Modest", ("spa", "spe"): "Timid",
    ("spe", "atk"): "Jolly", ("spe", "spa"): "Naive", ("spe", "spd"): "Naive",
    ("def", "atk"): "Bold", ("def", "spa"): "Bold", ("def", "spe"): "Relaxed",
    ("spd", "atk"): "Impish", ("spd", "spa"): "Calm", ("spd", "spe"): "Careful",
}


def _nature_for(evs: dict) -> str:
    """The nature that matches the spread: the biggest offensive stat up, its
    partner down."""
    if not evs:
        return "Hardy"
    if evs.get("atk", 0) >= 252:
        return "Adamant"
    if evs.get("spa", 0) >= 252:
        return "Timid" if evs.get("spe", 0) >= 200 else "Modest"
    if evs.get("spe", 0) >= 252:
        return "Jolly" if evs.get("atk", 0) >= 80 else "Naive"
    if evs.get("hp", 0) >= 252:
        return "Bold" if evs.get("def", 0) else "Relaxed"
    if evs.get("spd", 0) >= 252:
        return "Careful" if evs.get("spe", 0) else "Impish"
    return "Adamant"


def _evs_for(moves: list[str], species: str) -> dict:
    """Spread EVs from the shape of the set: physical, special, mixed or wall."""
    types = set(TYPES.get(species, []))
    phys = spec = 0
    for m in moves:
        info = MOVE_META.get(m, {})
        if info.get("power", 0) <= 0 or info.get("type") not in types:
            continue
        if info.get("category") == "PHYSICAL":
            phys += 1
        else:
            spec += 1
    defensive = any(MOVE_META.get(m, {}).get("power", 0) == 0 and
                    MOVE_META.get(m, {}).get("effect") in
                    ("SUBSTITUTE", "BIDE", "RECHARGE", "SPECIAL_DEFENSE_UP", "TAUNT")
                    for m in moves)
    if phys and not spec and not defensive:
        return {"hp": 4, "atk": 252, "spe": 252}
    if spec and not phys:
        return {"hp": 4, "spa": 252, "spe": 252}
    if phys and spec:
        return {"hp": 124, "atk": 84, "spa": 84, "spe": 216}
    return {"hp": 252, "def": 252}


def _category(species: str, moves: list[str]) -> str:
    return "physical" if _evs_for(moves, species).get("atk", 0) > 128 else "special"


def derive_set(species: str, level: int) -> dict:
    """Build a legal four-move set from the species' learnset at `level`.

    Used where plastic_ox/gen3_movesets.json has no entry for the species in
    any tier the checkpoint can reach; the shape matches the dex sets the rest
    of the rosters use (STAB, coverage, one utility slot, a second attacker).
    """
    legal = sorted(P.legal_moves(species, level, gen3_only=True))
    meta = MOVE_META
    types = set(TYPES.get(species, []))
    damaging = [m for m in legal if meta.get(m, {}).get("power", 0) > 0]
    stab = sorted((m for m in damaging if meta[m]["type"] in types),
                  key=lambda m: _rank(m, meta[m]["power"]))
    other = sorted((m for m in damaging if meta[m]["type"] not in types),
                   key=lambda m: _rank(m, meta[m]["power"]))
    utility = [m for m in UTILITY_PRIORITY if m in legal]
    moves: list[str] = []
    for m in stab[:2] + other[:2]:
        if m not in moves:
            moves.append(m)
        if len(moves) == 3:
            break
    if utility:
        moves.append(utility[0])
    for m in stab + other:
        if len(moves) == 4:
            break
        if m not in moves:
            moves.append(m)
    moves = moves[:4]
    while len(moves) < 4:                      # tiny learnsets: pad with Tackle
        for m in ("MOVE_TACKLE", "MOVE_POUND"):
            if m in legal and m not in moves:
                moves.append(m)
                break
        else:
            break
    evs = _evs_for(moves, species)
    return {"moves": moves, "ability": (ABILITIES.get(species) or [""])[0],
            "item": DEFAULT_ITEM_BY_KIND[_category(species, moves)],
            "nature": _nature_for(evs), "evs": evs}


def legalise_moves(species: str, level: int, moves: list[str],
                   gen3_only: bool = False) -> tuple[list[str], list[str]]:
    """Keep the legal moves; substitute the closest legal same-role move for
    each one the species cannot legally know at `level`."""
    out: list[str] = []
    notes: list[str] = []
    for move in moves:
        ok, why = P.move_legal(species, move, level, gen3_only)
        if ok:
            out.append(move)
            continue
        replacement = None
        for cand in ROLE_FALLBACK.get(move, []):
            if P.move_legal(species, cand, level, gen3_only)[0]:
                replacement = cand
                break
        if replacement is None:
            for cand in sorted(P.legal_moves(species, level, gen3_only) - set(out),
                               key=lambda m: -MOVE_META.get(m, {}).get("power", 0)):
                if MOVE_META.get(cand, {}).get("power", 0) > 0:
                    replacement = cand
                    break
        if replacement is None:
            for cand in UTILITY_PRIORITY:
                if P.move_legal(species, cand, level, gen3_only)[0] and cand not in out:
                    replacement = cand
                    break
        if replacement is None:
            notes.append(f"dropped {move.removeprefix('MOVE_').title().replace('_', ' ')} ({why})")
            continue
        out.append(replacement)
        notes.append(f"{move.removeprefix('MOVE_').title().replace('_', ' ')} -> "
                     f"{replacement.removeprefix('MOVE_').title().replace('_', ' ')} ({why})")
    seen, uniq = set(), []
    for m in out:
        if m not in seen:
            seen.add(m)
            uniq.append(m)
    return uniq[:4], notes


# Substitute is a boss-battle move: only gym leaders, the Elite Four, the
# champion, rivals and evil-team leaders/admins keep it. Everyone else gets a
# same-role legal move instead (first legal candidate for the species, else
# the best-ranked legal attack the set lacks, else Protect).
# Victory Road and Ridge trainers run authored ADV OU sets (Substitute
# included) even though their class is not a boss class.
SUBSTITUTE_TRAINERS = {"TRAINER_PLASTIC_OX_VICTORYROAD"} | {
    f"TRAINER_PLASTIC_OX_RIDGE_{s}" for s in ("RAIN", "SAND", "STALL", "OFFENSE", "BALANCE")}

SUBSTITUTE_CLASSES = {
    "Leader", "Elite Four", "Elite Four Frlg", "Champion", "Rival",
    "Aqua Leader", "Aqua Admin", "Magma Leader", "Magma Admin",
}
NO_SUBSTITUTE_CANDIDATES = {
    "SPECIES_MAGNEMITE": ["MOVE_THUNDER_WAVE", "MOVE_HIDDEN_POWER", "MOVE_SONIC_BOOM"],
    "SPECIES_PERSIAN": ["MOVE_IRON_TAIL", "MOVE_FAKE_OUT", "MOVE_BITE"],
    "SPECIES_SLOWBRO": ["MOVE_ICE_BEAM", "MOVE_THUNDER_WAVE"],
    "SPECIES_DRAGONITE": ["MOVE_FLAMETHROWER", "MOVE_EARTHQUAKE"],
    "SPECIES_MAGBY": ["MOVE_THUNDER_PUNCH", "MOVE_CROSS_CHOP", "MOVE_FIRE_PUNCH"],
    "SPECIES_CLAMPERL": ["MOVE_TOXIC", "MOVE_REST"],
    "SPECIES_PONYTA": ["MOVE_QUICK_ATTACK", "MOVE_IRON_TAIL", "MOVE_STOMP"],
    "SPECIES_ABRA": ["MOVE_THUNDER_PUNCH", "MOVE_ICE_PUNCH", "MOVE_SHADOW_BALL"],
    "SPECIES_FARFETCHD": ["MOVE_SLASH", "MOVE_RETURN", "MOVE_FURY_CUTTER"],
    "SPECIES_YANMA": ["MOVE_WING_ATTACK", "MOVE_SHADOW_BALL", "MOVE_QUICK_ATTACK"],
    "SPECIES_TROPIUS": ["MOVE_BODY_SLAM", "MOVE_RETURN", "MOVE_AERIAL_ACE"],
    "SPECIES_MANKEY": ["MOVE_ROCK_SLIDE", "MOVE_CROSS_CHOP", "MOVE_KARATE_CHOP"],
    "SPECIES_LEDIAN": ["MOVE_SILVER_WIND", "MOVE_AERIAL_ACE", "MOVE_SWIFT"],
    "SPECIES_HAUNTER": ["MOVE_SHADOW_BALL", "MOVE_HYPNOSIS", "MOVE_GIGA_DRAIN"],
    "SPECIES_ARTICUNO": ["MOVE_REST", "MOVE_REFLECT", "MOVE_ROAR"],
    "SPECIES_JOLTEON": ["MOVE_AGILITY", "MOVE_SHADOW_BALL", "MOVE_THUNDER_WAVE"],
    "SPECIES_MANECTRIC": ["MOVE_THUNDER_WAVE", "MOVE_ROAR"],
    "SPECIES_ESPEON": ["MOVE_MORNING_SUN", "MOVE_REFLECT"],
    "SPECIES_FLYGON": ["MOVE_DRAGON_CLAW", "MOVE_FIRE_BLAST"],
    "SPECIES_RAIKOU": ["MOVE_REFLECT", "MOVE_CRUNCH", "MOVE_ROAR"],
    "SPECIES_ELECTRODE": ["MOVE_THUNDER_WAVE", "MOVE_TAUNT"],
}


def substitute_allowed(header: list[str]) -> bool:
    """True when the trainer header (Class: line) marks a boss battle."""
    for line in header:
        for row in line.splitlines():
            if row.startswith("Class:"):
                return row.split(":", 1)[1].strip() in SUBSTITUTE_CLASSES
    return False


def drop_substitute(species: str, level: int, moves: list[str]) -> list[str]:
    """Replace MOVE_SUBSTITUTE with a legal, same-role move for a non-boss."""
    if "MOVE_SUBSTITUTE" not in moves:
        return moves
    rest = [m for m in moves if m != "MOVE_SUBSTITUTE"]
    pick = None
    for cand in NO_SUBSTITUTE_CANDIDATES.get(species, []):
        if cand not in rest and P.move_legal(species, cand, level, True)[0]:
            pick = cand
            break
    if pick is None:
        for cand in sorted(P.legal_moves(species, level, gen3_only=True) - set(rest),
                           key=lambda m: _rank(m, MOVE_META.get(m, {}).get("power", 0))):
            if MOVE_META.get(cand, {}).get("power", 0) > 0:
                pick = cand
                break
    if pick is None and P.move_legal(species, "MOVE_PROTECT", level, True)[0]:
        pick = "MOVE_PROTECT"
    return [pick if m == "MOVE_SUBSTITUTE" else m for m in moves if m != "MOVE_SUBSTITUTE" or pick]


def build_mon(species: str, level: int, checkpoint: str, salt: int) -> dict:
    """One party slot: a set plus its provenance and any substitutions."""
    if checkpoint in OPENING_CHECKPOINTS:
        return {"species": species, "level": level, "simple": True,
                "set_name": "level-up moves", "set_source": "opening route",
                "notes": []}
    dex = P.dex_for_tier(P.tier_at(checkpoint))
    options = P.sets_for(dex, species)
    source = "derived"
    set_name = "learnset-derived"
    scored = []
    for name, value in sorted(options, key=lambda kv: kv[0]):   # deterministic order
        named = P.resolve_set_moves(value["moves"])
        if len(named) != len(value["moves"]):
            continue                                  # a move we cannot resolve
        candidate, notes = legalise_moves(species, level, named)
        scored.append((4 - len(notes), name, value, candidate, notes))
    # Keep every set that is still competitive, then rotate through them with
    # the slot index so two trainers sharing a species do not share its set.
    best = max((row[0] for row in scored), default=0)
    usable = [row for row in scored if row[0] >= max(best - 1, 3)]
    chosen = usable[salt % len(usable)] if usable else None
    if chosen is not None and chosen[0] >= 3:
        score, set_name, value, moves, notes = chosen
        source = "gen3_movesets.json"
    else:
        value = derive_set(species, level)
        moves, notes = legalise_moves(species, level, list(value["moves"]), gen3_only=True)
        set_name = "learnset-derived"
        source = "derived from the ROM learnset (no tier-dex entry)"
    moves, extra = legalise_moves(species, level, moves)
    notes = notes + [n for n in extra if n not in notes]
    if len(moves) < 4:
        # A dex set can lose a slot to a substitution; top the set back up from
        # the same legal Gen 3 pool the derived sets use.
        for cand in sorted(P.legal_moves(species, level, gen3_only=True) - set(moves),
                           key=lambda m: _rank(m, MOVE_META.get(m, {}).get("power", 0))):
            moves.append(cand)
            if len(moves) == 4:
                break
    if value.get("hpType"):
        notes.append(f"Hidden Power type {value['hpType']} dropped: trainerproc has no "
                     "HP-type field in the .party format")
    if len(moves) < 4:
        notes.append(f"only {len(moves)} legal move(s) in this ROM's learnset; "
                     "trainerproc fills the rest from the level-up learnset")

    abilities = ABILITIES.get(species) or []
    lookup = {a.replace("_", " ").lower(): a for a in abilities}
    wanted = (value.get("ability") or "").replace("_", " ").lower()
    ability = lookup.get(wanted, "")
    if not ability:
        notes.append(f"ability {value.get('ability', '?')} -> {abilities[0] if abilities else '?'} "
                     f"(not a {species} ability)")
        ability = abilities[0] if abilities else ""
    ability = ability.replace("_", " ").title()
    nature = value.get("nature") or "Hardy"
    if nature not in P.load_natures():
        nature = "Hardy"
    evs = {k: v for k, v in (value.get("evs") or _evs_for(moves, species)).items() if v}
    if sum(evs.values()) > 510:
        keep, total = {}, 0
        for k, v in sorted(evs.items(), key=lambda kv: -kv[1]):
            take = min(v, 252, 510 - total)
            if take:
                keep[k] = take
                total += take
        evs = keep
    return {"species": species, "level": level, "moves": moves, "ability": ability,
            "item": value.get("item", "Leftovers"), "nature": nature, "evs": evs,
            "set_name": set_name, "set_source": source, "notes": notes,
            "ivs": value.get("ivs"), "hp_type": value.get("hpType")}


def render_mon(mon: dict) -> str:
    name = mon["species"].removeprefix("SPECIES_").replace("_", "-").title().replace("'", "'")
    name = {"Nidoran-F": "Nidoran♀", "Nidoran-M": "Nidoran♂", "Mr-Mime": "Mr. Mime",
            "Ho-Oh": "Ho-Oh", "Farfetchd": "Farfetch'd"}.get(name, name)
    if mon.get("simple"):
        return f"{name}\nLevel: {mon['level']}"
    if mon.get("gender"):
        name = f"{name} ({mon['gender']})"
    head = f"{name} @ {mon['item']}" if mon["item"] else name
    lines = [head, f"Level: {mon['level']}"]
    if mon["ability"]:
        lines.append(f"Ability: {mon['ability']}")
    if mon.get("shiny"):
        lines.append("Shiny: Yes")
    if mon.get("happiness") is not None:
        lines.append(f"Happiness: {mon['happiness']}")
    if mon["ivs"]:
        stats = ["HP", "Atk", "Def", "SpA", "SpD", "Spe"]
        lines.append("IVs: " + " / ".join(
            f"{mon['ivs'].get(k, 31)} {s}" for k, s in
            zip(("hp", "atk", "def", "spa", "spd", "spe"), stats)))
    if mon["evs"]:
        stats = ["HP", "Atk", "Def", "SpA", "SpD", "Spe"]
        lines.append("EVs: " + " / ".join(
            f"{mon['evs'][k]} {s}" for k, s in
            zip(("hp", "atk", "def", "spa", "spd", "spe"), stats) if k in mon["evs"]))
    lines.append(f"{mon['nature']} Nature")
    # trainerproc has no Hidden Power type field, so a dex set's hpType cannot be
    # expressed in the .party format; the ROM picks the species default.
    lines += [f"- {MOVE_META.get(m, {}).get('name', m.removeprefix('MOVE_').title().replace('_', ' '))}"
              for m in mon["moves"]]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------
HEADER_FIELDS = ("Name:", "Class:", "Pic:", "Gender:", "Music:", "Double Battle:",
                 "AI:", "Battle Type:", "Items:", "Mugshot:", "Multi Party:")


def parse_party(text: str) -> dict[str, str]:
    parts = re.split(r"^=== (\w+) ===$", text, flags=re.MULTILINE)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}


def split_block(body: str) -> tuple[list[str], list[str]]:
    header, mons = [], []
    for block in re.split(r"\n\n+", body.strip()):
        if block.splitlines()[0].startswith(HEADER_FIELDS):
            header.append(block)
        else:
            mons.append(block)
    return header, mons


# Keep the established competitive set rotation when opening-route trainers
# are added. Their simple parties do not use the salt, but including their
# names in the sorted index would reshuffle later trainers' set selections.
NEW_OPENING_TRAINERS = {"TRAINER_PLASTIC_OX_ROUTE2_BEN",
                        "TRAINER_PLASTIC_OX_ROUTE2_WADE",
                        "TRAINER_PLASTIC_OX_ROUTE29_ELLA",
                        "TRAINER_PLASTIC_OX_ROUTE_ILEX_FINN",
                        "TRAINER_PLASTIC_OX_ROUTE_ILEX_MAYA"}
# Keep existing set selections stable when extending the Johto roster.
JOHTO_TRAINERS = json.loads((ROOT / 'plastic_ox/alpha/johto_outdoors/trainers.json').read_text())
ROSTERS.update({name: (data['checkpoint'], [tuple(mon) for mon in data['roster']])
                for name, data in JOHTO_TRAINERS.items()})
# Trainers added after a salt layout shipped get a fixed salt so adding them
# never reshuffles every other generated party.
LATE_SALTS = {"TRAINER_PLASTIC_OX_TOWERGRUNT3": 3000,
              "TRAINER_PLASTIC_OX_KIMONO_TROUPE": 3015,
              "TRAINER_PLASTIC_OX_ECRUTEAK_KADO": 3003,
              "TRAINER_PLASTIC_OX_ECRUTEAK_YUI": 3006,
              "TRAINER_PLASTIC_OX_ECRUTEAK_GENZO": 3009,
              "TRAINER_PLASTIC_OX_ECRUTEAK_RIN": 3012,
              "TRAINER_PLASTIC_OX_DOJO_KENJI": 3018,
              "TRAINER_PLASTIC_OX_DOJO_NOB": 3021}
# Blackthorn Gym staff and the Meteor Falls 1F 2R pair (2026-11-30) come after
# every salt above, so adding them reshuffles nobody.
LATE_SALTS.update({name: 3200 + 3 * i for i, name in enumerate([
    "TRAINER_PLASTIC_OX_BLACKTHORN_TOBIN", "TRAINER_PLASTIC_OX_BLACKTHORN_MAREN",
    "TRAINER_PLASTIC_OX_BLACKTHORN_KEIRAN", "TRAINER_PLASTIC_OX_BLACKTHORN_ANSEL",
    "TRAINER_PLASTIC_OX_BLACKTHORN_SERA", "TRAINER_NICOLAS_1", "TRAINER_JOHN_AND_JAY_1"])})
# The Dojo students (2026-12-02) follow those.
LATE_SALTS.update({"TRAINER_PLASTIC_OX_DOJO_RYOTA": 3221, "TRAINER_PLASTIC_OX_DOJO_DAISUKE": 3224})
# The southern-sea trainers (Routes 20 and 21) arrived after that, in map order.
LATE_SALTS.update({name: 3024 + 3 * i for i, name in enumerate([
    "TRAINER_WADE", "TRAINER_CARTER", "TRAINER_SPENCER", "TRAINER_BETH",
    "TRAINER_CLAUDE", "TRAINER_NOLAN", "TRAINER_JACK", "TRAINER_JEROME", "TRAINER_ROLAND",
    "TRAINER_DEAN", "TRAINER_TARA", "TRAINER_MISSY", "TRAINER_ALICE",
    "TRAINER_BARRY", "TRAINER_KATIE", "TRAINER_DARRIN"])})
# Route 45's mountain trainers reuse Emerald ids whose Route 112/114 maps are
# not part of the region (2026-11-30), after every salt above.
LATE_SALTS.update({name: 3240 + 3 * i for i, name in enumerate([
    "TRAINER_LENNY", "TRAINER_BRICE", "TRAINER_DAISUKE"])})
# Kanto trainers moved off FRLG ids, in south_isles.KANTO_TRAINERS order.
LATE_SALTS.update({"TRAINER_PLASTIC_OX_" + name: 3072 + 3 * i for i, name in enumerate([
    "CINNABAR_QUINN", "CINNABAR_ERIK", "CINNABAR_AVERY", "CINNABAR_RAMON", "CINNABAR_DEREK",
    "CINNABAR_DUSTY", "CINNABAR_ZAC", "MANSION_ARNIE", "MANSION_SIMON", "MANSION_BRAYDON",
    "MANSION_LEWIS", "MANSION_IVAN"])})
# Retired trainers keep their place in the salt order, so dropping them from
# ROSTERS never reshuffles the trainers sorted after them.
RETIRED_SALT_SLOTS = {f"TRAINER_PLASTIC_OX_KIMONO{s}"
                      for s in ("VAPOREON", "JOLTEON", "FLAREON", "ESPEON", "UMBREON")}
SALT_KEYS = ROSTERS.keys() | RETIRED_SALT_SLOTS
TRAINER_SALT = {name: i * 3 for i, name in enumerate(sorted(SALT_KEYS - NEW_OPENING_TRAINERS - JOHTO_TRAINERS.keys() - LATE_SALTS.keys()))}
TRAINER_SALT.update({name: 3 * (len(SALT_KEYS - {"TRAINER_PLASTIC_OX_KIMONO_TROUPE", "TRAINER_PLASTIC_OX_DOJO_KENJI", "TRAINER_PLASTIC_OX_DOJO_NOB"}) - len(NEW_OPENING_TRAINERS) - len(JOHTO_TRAINERS) + i)
                     for i, name in enumerate(sorted(NEW_OPENING_TRAINERS))})
TRAINER_SALT.update({name: data['id'] * 3 for name, data in JOHTO_TRAINERS.items()})
TRAINER_SALT.update(LATE_SALTS)


# Actual map groups, rather than checkpoint groups: Route 2 spans two
# checkpoints, while Route 1, Route 31 and Route 104 are separate maps.
# The first listed trainer is the boss. Forest/park follow the same pacing.
ROUTE_GROUPS = {
    "Route101": ["ROUTE101"],
    "Route1_Frlg": ["ROUTE1"],
    "Route2_Frlg": ["ROUTE2_WADE", "ROUTE2_BEN"],
    "Route31_hns": ["ROUTE31"],
    "Route104": ["ROUTE104"],
    "Route29_hns": ["ROUTE29", "ROUTE29_ELLA"],
    "IlexForest_hns": ["ROUTE_ILEX", "ROUTE_ILEX_FINN", "ROUTE_ILEX_MAYA"],
    "Route46_hns": ["ROUTE46", "ROUTE46_ERIN"],
    "Route24_hns": ["ROUTE24_ROCKET", "ROUTE24"],
    "Route25_hns": ["ROUTE25", "ROUTE25_DUDLEY", "ROUTE25_ELLEN", "ROUTE25_JOE",
                     "ROUTE25_LAURA", "ROUTE25_LLOYD", "ROUTE25_PAT"],
    "Route44_hns": ["ROUTE44", "ROUTE44_ALLEN", "ROUTE44_CYBIL", "ROUTE44_EDGAR",
                     "ROUTE44_VANCE", "ROUTE44_WILTON", "ROUTE44_ZACH"],
    # Grunt1 at (12, 20) is the last Rocket on the main B2F path,
    # immediately before Miguel/tablets. Grunt4 is in an earlier side branch.
    "MtMoon": ["MOON_TEAM_ROCKET_GRUNT", "MOON_TEAM_ROCKET_GRUNT_2",
               "MOON_TEAM_ROCKET_GRUNT_3", "MOON_TEAM_ROCKET_GRUNT_4",
               "MOON_YOUNGSTER_JOSH", "MOON_LASS_IRIS", "MOON_LASS_MIRIAM",
               "MOON_BUG_CATCHER_KENT", "MOON_BUG_CATCHER_ROBBY",
               "MOON_HIKER_MARCOS", "MOON_SUPER_NERD_JOVAN",
               "MOON_SUPER_NERD_MIGUEL", "MOONGRUNT1", "MOONGRUNT2"],
    "Route33_hns": ["PU_ROUTE33"],
    "Route35_hns": ["PU_ROUTE35"],
    "Route36_hns": ["PU_ROUTE36", "JOHTO_ALAN"],
    "Route37_hns": ["JOHTO_GREG", "JOHTO_ANN_ANNE"],
    "NationalPark_Normal_hns": ["PU_PARK", "JOHTO_BEVERLY", "JOHTO_JACK", "JOHTO_KRISE"],
    # Reused vanilla ids keep their own names (see the southern-sea ROSTERS).
    "Route21_North_Frlg": ["TRAINER_WADE", "TRAINER_CARTER", "TRAINER_SPENCER", "TRAINER_BETH"],
    "Route21_South_Frlg": ["TRAINER_CLAUDE", "TRAINER_NOLAN", "TRAINER_JACK", "TRAINER_JEROME",
                           "TRAINER_ROLAND"],
    # Route 20 is one map, two legs: Cinnabar to Seafoam (cinnabar checkpoint)
    # and Seafoam to Mossdeep (mossdeep checkpoint), each with its own boss.
    "Route20_Frlg": ["TRAINER_DEAN", "TRAINER_TARA", "TRAINER_MISSY", "TRAINER_ALICE"],
    "Route20_Frlg_East": ["TRAINER_BARRY", "TRAINER_KATIE", "TRAINER_DARRIN"],
    "Route45_hns": ["TRAINER_LENNY", "TRAINER_BRICE", "TRAINER_DAISUKE"],
}
ROUTE_GROUPS = {area: [name if name.startswith("TRAINER_") else "TRAINER_PLASTIC_OX_" + name
                       for name in names]
                for area, names in ROUTE_GROUPS.items()}
ROUTE_BOSSES = {names[0] for names in ROUTE_GROUPS.values()}
ROUTE_TRAINERS = {name for names in ROUTE_GROUPS.values() for name in names}


def minimum_level(checkpoint: str) -> int:
    """Never regress below the preceding gym segment's finishing level."""
    return {"LC": 1, "PU": 13, "NU": 20, "RU": 30, "UU": 36,
            "UUBL": 42, "OU": 50}[P.tier_at(checkpoint)]


# Ben's old roster duplicates the separate Route 1 trainer; Wade is Route 2's
# later, stronger boss. Keep Ben's early checkpoint and distinct local species.
ROSTERS["TRAINER_PLASTIC_OX_ROUTE2_BEN"] = ("route2south", [
    ("SPECIES_MANKEY", 6), ("SPECIES_EKANS", 6), ("SPECIES_GROWLITHE", 6)])
for area, names in ROUTE_GROUPS.items():
    boss_checkpoint, boss_roster = ROSTERS[names[0]]
    boss_floor = max(level for name in names for species, level in ROSTERS[name][1])
    ROSTERS[names[0]] = boss_checkpoint, [(species, max(level, boss_floor))
                                        for species, level in boss_roster]
    boss_species = {species for species, level in boss_roster}
    for index, trainer in enumerate(names[1:]):
        checkpoint, roster = ROSTERS[trainer]
        candidates = [(species, level) for species, level in roster
                      if species not in boss_species]
        # Erin has just two distinct species; Finn also naturally has two.
        count = min(3 if index % 2 == 0 else 2, len(candidates))
        assert count >= 2, (area, trainer, candidates)
        ROSTERS[trainer] = checkpoint, candidates[:count]

# Ecruteak Gym staff: NU-ceiling teams of two or three, below Morty's 27-30.
# They are talked to, not sight-battled, in the shadow maze; the Kimono troupe
# keeps its declared signature exception.
ROSTERS["TRAINER_PLASTIC_OX_ECRUTEAK_KADO"] = ("gym3", [
    ("SPECIES_CHIMECHO", 25), ("SPECIES_DUSKULL", 24), ("SPECIES_MURKROW", 24)])
ROSTERS["TRAINER_PLASTIC_OX_ECRUTEAK_YUI"] = ("gym3", [
    ("SPECIES_VENOMOTH", 26), ("SPECIES_GOLBAT", 25)])
ROSTERS["TRAINER_PLASTIC_OX_ECRUTEAK_GENZO"] = ("gym3", [
    ("SPECIES_PUPITAR", 27), ("SPECIES_SABLEYE", 26), ("SPECIES_TORKOAL", 25)])
ROSTERS["TRAINER_PLASTIC_OX_ECRUTEAK_RIN"] = ("gym3", [
    ("SPECIES_HAUNTER", 27), ("SPECIES_DUSKULL", 26), ("SPECIES_PIDGEOT", 27)])

# Blackthorn Gym staff: OU teams of two or three below CLAIR's 58-59, in
# walking order (first landing, east turn, the pair before her dais).
ROSTERS["TRAINER_PLASTIC_OX_BLACKTHORN_TOBIN"] = ("blackthorn", [
    ("SPECIES_ALTARIA", 54), ("SPECIES_LANTURN", 54)])
ROSTERS["TRAINER_PLASTIC_OX_BLACKTHORN_MAREN"] = ("blackthorn", [
    ("SPECIES_MILOTIC", 55), ("SPECIES_SHARPEDO", 54), ("SPECIES_WHISCASH", 54)])
ROSTERS["TRAINER_PLASTIC_OX_BLACKTHORN_KEIRAN"] = ("blackthorn", [
    ("SPECIES_FLYGON", 55), ("SPECIES_AERODACTYL", 55), ("SPECIES_ARCANINE", 55)])
ROSTERS["TRAINER_PLASTIC_OX_BLACKTHORN_ANSEL"] = ("blackthorn", [
    ("SPECIES_DRAGONITE", 56), ("SPECIES_SKARMORY", 56)])
ROSTERS["TRAINER_PLASTIC_OX_BLACKTHORN_SERA"] = ("blackthorn", [
    ("SPECIES_KINGDRA", 57), ("SPECIES_LAPRAS", 56), ("SPECIES_ALTARIA", 56)])
# Meteor Falls 1F 2R, the cave's two fights on the way down to Blackthorn:
# rescaled from vanilla Lv 37-39 to the OU stretch after Saffron.
ROSTERS["TRAINER_NICOLAS_1"] = ("saffron", [
    ("SPECIES_ALTARIA", 53), ("SPECIES_FLYGON", 53), ("SPECIES_GLALIE", 52)])
ROSTERS["TRAINER_JOHN_AND_JAY_1"] = ("saffron", [
    ("SPECIES_MEDICHAM", 54), ("SPECIES_HARIYAMA", 54), ("SPECIES_PELIPPER", 53)])

for trainer, (checkpoint, roster) in list(ROSTERS.items()):
    floor = minimum_level(checkpoint)
    ROSTERS[trainer] = checkpoint, [(species, max(level, floor))
                                  for species, level in roster]


def expected_party_size(trainer: str) -> int:
    return len(ROSTERS[trainer][1])


def main() -> int:
    text = PARTY.read_text()
    parsed = parse_party(text)
    problems: list[str] = []
    built: dict[str, dict] = {}
    # --only T1,T2 regenerates just those parties and leaves every other block
    # (and its report entry) as checked in.
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))

    for trainer, (checkpoint, roster) in sorted(ROSTERS.items()):
        if trainer in AUTHORED_LEAGUE or (only is not None and trainer not in only):
            continue
        if trainer in AUTHORED_TRAINERS:
            built[trainer] = {"checkpoint": None, "kept": "authored; plastic_ox/tools/authored_trainers.party",
                              "monsters": [m.splitlines()[0]
                                           for m in split_block(parsed[trainer])[1]]}
            continue
        if trainer not in parsed:
            problems.append(f"{trainer}: not present in trainers.party")
            continue
        legal = P.legal_for(checkpoint)
        how = P.obtainable_at(checkpoint)
        cap = P.cap_at(checkpoint)
        allowed = set(SIGNATURE_EXCEPTIONS.get(trainer, []))
        mons = []
        for index, (species, level) in enumerate(roster):
            if not minimum_level(checkpoint) <= level <= cap:
                problems.append(f"{trainer}: level {level} outside progression range")
            if species not in legal and species not in allowed:
                problems.append(f"{trainer}[{index}]: {species} is not obtainable at "
                                f"'{checkpoint}' (tier {P.tier_of(species)})")
            if level > cap:
                problems.append(f"{trainer}[{index}]: level {level} exceeds the "
                                f"{checkpoint} cap of {cap}")
            if trainer == WINONA:
                mon = dict(WINONA_COMPETITIVE_TEAM[species], species=species,
                           level=level, set_source="fixed Winona gym roster", notes=[])
            elif trainer == MORTY:
                mon = dict(MORTY_COMPETITIVE_TEAM[species], species=species,
                           level=level, set_source="fixed Morty gym roster", notes=[])
            elif trainer == BLAINE:
                mon = dict(BLAINE_COMPETITIVE_TEAM[species], species=species,
                           level=level, set_source="fixed Blaine gym roster", notes=[])
            elif trainer == "TRAINER_PLASTIC_OX_WHITNEY":
                mon = dict(WHITNEY_COMPETITIVE_TEAM[species], species=species,
                           level=level, set_source="ADV PU fixed gym roster",
                           notes=[])
            else:
                mon = build_mon(species, level, checkpoint, TRAINER_SALT[trainer] + index)
            if mon.get("moves") and not substitute_allowed(split_block(parsed[trainer])[0]):
                mon["moves"] = drop_substitute(species, level, mon["moves"])
            mon["why_available"] = how.get(species, "signature exception")
            mon["tier"] = P.tier_of(species)
            mon["flagged"] = species not in legal
            mons.append(mon)
        built[trainer] = {"checkpoint": checkpoint, "cap": cap,
                          "tier": P.tier_at(checkpoint), "monsters": mons}

    for trainer in ([] if only is not None else KEEP_AS_IS):
        if trainer not in parsed:
            problems.append(f"{trainer}: expected in trainers.party but missing")
        built[trainer] = {"checkpoint": None, "kept": KEEP_AS_IS[trainer],
                          "monsters": [m.splitlines()[0]
                                       for m in split_block(parsed[trainer])[1]]}

    if "--check" in sys.argv:
        REPORT.write_text(json.dumps({"trainers": built}, indent=1) + "\n")
        for p in problems:
            print("PROBLEM:", p)
        print(f"{len(problems)} problem(s); {len(built)} trainers described")
        return 1 if problems else 0

    # Surgical replacement: only the trainer blocks that were regenerated are
    # touched, so the other 855 entries stay byte-for-byte identical.
    out = text
    for trainer, data in built.items():
        if data.get("checkpoint") is None:
            continue
        header, _old = split_block(parsed[trainer])
        body = "\n" + "\n\n".join(header + [render_mon(m) for m in data["monsters"]]) + "\n\n"
        pattern = re.compile(rf"(^=== {trainer} ===$)(.*?)(?=^=== |\Z)", re.MULTILINE | re.S)
        out, count = pattern.subn(lambda m: m.group(1) + body, out, count=1)
        assert count == 1, f"could not rewrite {trainer}"
    PARTY.write_text(out)
    if only is not None:
        report = json.loads(REPORT.read_text())
        report["trainers"].update(built)
        built = report["trainers"]
        print(f"rewrote {len(only)} trainer parties in {PARTY}")
    else:
        print(f"rewrote {sum(d.get('checkpoint') is not None for d in built.values())} trainer parties in {PARTY}")
    REPORT.write_text(json.dumps({"trainers": built}, indent=1) + "\n")
    for p in problems:
        print("PROBLEM:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
