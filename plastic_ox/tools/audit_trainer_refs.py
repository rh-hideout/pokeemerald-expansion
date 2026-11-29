#!/usr/bin/env python3
"""Audit every trainer battle against the trainer it actually loads in the ROM.

Plastic Ox builds the Emerald trainer table (src/data/trainers.party ->
trainers.h; src/data.c picks it with IS_FRLG). FRLG map scripts ported from
pokefirered still call FRLG constants (include/constants/opponents_frlg.h).
Those compile, but the number indexes the *Emerald* table, so
TRAINER_BURGLAR_ARNIE (118) fights LADY BRIANNA. This tool finds:

  FRLG_ID     script uses a constant only defined in opponents_frlg.h
  UNDEFINED   constant defined nowhere
  GENDER      overworld sprite gender disagrees with the trainer's Gender
  NO_PARTY    Emerald constant has no entry in trainers.party
  PIC         a Leader / Elite Four / Champion portrait that names someone else
              (e.g. BLAINE fighting under "Leader Roxanne")
  GENDER      warning only: overworld sprite gender disagrees with Gender:
              (pairs such as Twins or Young Couple legitimately mix)

By default only maps the player can reach are checked (the protected set of
audit_cleanup_artifacts.py); --all checks every map in map_groups.json. Scripts
in data/scripts/*.inc are followed from the object that runs them; code under
".if IS_FRLG" is skipped because the Emerald build never assembles it.

Usage:
  audit_trainer_refs.py                 report; exit 1 on any error (not GENDER)
  audit_trainer_refs.py --all           include unreachable donor maps
  audit_trainer_refs.py --map NAME      one map
  audit_trainer_refs.py --json          machine-readable
  audit_trainer_refs.py --summary       counts per map only
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KNOWN = Path(__file__).resolve().parent / "audit_trainer_refs_known.json"
DEF_RE = re.compile(r"^#define\s+(TRAINER_[A-Z0-9_]+)\s+(\d+)\b", re.M)
LABEL_RE = re.compile(r"^([A-Za-z0-9_]+)::?\s*$")
BATTLE_RE = re.compile(r"^\s*trainerbattle\w*\s+(?:TRAINER_BATTLE_\w+\s*,\s*(?:\w+\s*,\s*)?)?(TRAINER_(?!BATTLE_)[A-Z0-9_]+)")
GOTO_RE = re.compile(r"^\s*(?:goto|call)(?:_if\w*)?\s+(?:[^,]*,\s*)*([A-Za-z0-9_]+)\s*$")

FEMALE_GFX = re.compile(
    r"WOMAN|LASS|GIRL|BEAUTY|PICNICKER|TWIN|TEALA|NURSE|CHANNELER|KIMONO|"
    r"_F(_|$)|HEX_MANIAC|MOM|CRUSH|LADY|AROMA|PARASOL|BATTLE_GIRL|"
    r"MISTY|ERIKA|SABRINA|ROXANNE|FLANNERY|WINONA|LIZA|PHOEBE|GLACIA|AGATHA|"
    r"LORELEI|WHITNEY|JASMINE|CLAIR|KAREN|JANINE|MAY|DAISY|SAPPHIRE")
NEUTRAL_GFX = re.compile(r"VAR_|ITEM_BALL|POKE_BALL|BOULDER|ROCK|TREE|SIGN|SPECIES")


def emerald_defines() -> dict[str, int]:
    text = (ROOT / "include/constants/opponents.h").read_text()
    return {n: int(v) for n, v in DEF_RE.findall(text)}


def frlg_defines() -> dict[str, int]:
    text = (ROOT / "include/constants/opponents_frlg.h").read_text()
    return {n: int(v) for n, v in DEF_RE.findall(text)}


def parse_party(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    cur = None
    for line in path.read_text().splitlines():
        m = re.match(r"^=== (TRAINER_[A-Z0-9_]+) ===", line)
        if m:
            cur = out.setdefault(m.group(1), {})
            continue
        if cur is not None:
            m = re.match(r"^(Name|Class|Gender|Pic):\s*(.*)$", line)
            if m:
                cur[m.group(1).lower()] = m.group(2).strip()
            elif not line.strip():
                pass
    return out


PAIR_CLASSES = {"Twins", "Young Couple", "Old Couple", "Sis And Bro", "Sr And Jr", "Interviewer",
                "Twins Frlg", "Young Couple Frlg", "Sis And Bro Frlg", "Cool Couple Frlg", "Crush Kin Frlg"}
PERSON_PIC = re.compile(r"^(?:Leader|Elite Four|Champion) ([A-Za-z]+)")


def pic_owner_mismatch(info: dict) -> str | None:
    m = PERSON_PIC.match(info.get("pic", ""))
    if not m or m.group(1) in ("Rival",):
        return None
    owner = m.group(1).upper()
    name = info.get("name", "").upper()
    return None if owner in name or name in ("TATE&LIZA",) and owner == "TATE" else owner


def reachable_maps() -> set[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import audit_cleanup_artifacts  # noqa: E402
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        report = audit_cleanup_artifacts.audit()
    return set(report["protected"])


def built_maps() -> set[str]:
    groups = json.loads((ROOT / "data/maps/map_groups.json").read_text())
    names = set()
    for g in groups.get("group_order", []):
        names.update(groups.get(g, []))
    return names


def script_battles(path: Path) -> dict[str, list[str]]:
    """label -> trainer constants battled in that label or labels it jumps to."""
    direct: dict[str, list[str]] = {}
    jumps: dict[str, list[str]] = {}
    label = None
    # .if/.else/.endif stack: True where the branch is compiled for Emerald.
    live = [True]
    for line in path.read_text(errors="replace").splitlines():
        s = line.strip()
        if s.startswith(".if"):
            cond = s[3:].strip()
            on = not (cond == "IS_FRLG" or cond.startswith("IS_FRLG ") or cond == "IS_FRLG == TRUE")
            if cond in ("!IS_FRLG", "IS_FRLG == FALSE"):
                on = True
            live.append(live[-1] and on)
            continue
        if s.startswith(".else"):
            parent = live[-2] if len(live) > 1 else True
            live[-1] = parent and not live[-1]
            continue
        if s.startswith(".endif"):
            if len(live) > 1:
                live.pop()
            continue
        if not live[-1]:
            continue
        m = LABEL_RE.match(line)
        if m:
            label = m.group(1)
            direct.setdefault(label, [])
            jumps.setdefault(label, [])
            continue
        if label is None:
            continue
        m = BATTLE_RE.match(line)
        if m:
            direct[label].append(m.group(1))
            continue
        m = GOTO_RE.match(line)
        if m:
            jumps[label].append(m.group(1))
    return {"direct": direct, "jumps": jumps}


def resolve(label: str, tables: list[dict], seen=None) -> list[str]:
    seen = seen or set()
    if label in seen:
        return []
    seen.add(label)
    found: list[str] = []
    for t in tables:
        found += t["direct"].get(label, [])
        for j in t["jumps"].get(label, []):
            found += resolve(j, tables, seen)
    return found


def gfx_gender(gfx: str) -> str | None:
    if NEUTRAL_GFX.search(gfx):
        return None
    return "Female" if FEMALE_GFX.search(gfx.replace("OBJ_EVENT_GFX_", "")) else "Male"


def audit(only_map: str | None = None, everything: bool = False) -> list[dict]:
    em = emerald_defines()
    fr = frlg_defines()
    # names defined only by the FRLG header (an Emerald define of the same name wins)
    frlg_only = {n: v for n, v in fr.items() if n not in em or em[n] != v}
    # number -> Emerald trainer name, for "what it really loads"
    by_id: dict[int, str] = {}
    for n, v in em.items():
        if n in fr and fr[n] == v and n != "TRAINER_NONE":
            continue  # came from the FRLG include
        by_id.setdefault(v, n)
    party = parse_party(ROOT / "src/data/trainers.party")
    shared = [script_battles(p) for p in sorted((ROOT / "data/scripts").glob("*.inc"))]

    findings: list[dict] = []
    maps = sorted(built_maps() if everything else built_maps() & reachable_maps())
    for mname in maps:
        if only_map and mname != only_map:
            continue
        mdir = ROOT / "data/maps" / mname
        mj = mdir / "map.json"
        if not mj.exists():
            continue
        data = json.loads(mj.read_text())
        tables = []
        if (mdir / "scripts.inc").exists():
            tables.append(script_battles(mdir / "scripts.inc"))
        tables += shared
        for idx, obj in enumerate(data.get("object_events") or [], 1):
            script = obj.get("script") or ""
            if not script or script == "0x0":
                continue
            for const in dict.fromkeys(resolve(script, tables)):
                gfx = obj.get("graphics_id", "")
                row = {"map": mname, "local_id": obj.get("local_id", idx), "x": obj.get("x"),
                       "y": obj.get("y"), "gfx": gfx, "script": script, "trainer": const}
                if const in frlg_only:
                    real = by_id.get(frlg_only[const])
                    info = party.get(real, {})
                    findings.append({**row, "kind": "FRLG_ID", "id": frlg_only[const], "loads": real,
                                     "loads_class": info.get("class"), "loads_gender": info.get("gender")})
                    continue
                if const not in em:
                    findings.append({**row, "kind": "UNDEFINED"})
                    continue
                info = party.get(const)
                if info is None:
                    findings.append({**row, "kind": "NO_PARTY"})
                    continue
                owner = pic_owner_mismatch(info)
                if owner:
                    findings.append({**row, "kind": "PIC", "loads": const, "loads_class": info.get("class"),
                                     "loads_gender": info.get("gender"), "pic": info.get("pic")})
                want = gfx_gender(gfx)
                have = info.get("gender")
                if want and have and want != have and info.get("class") not in PAIR_CLASSES:
                    findings.append({**row, "kind": "GENDER", "loads": const,
                                     "loads_class": info.get("class"), "loads_gender": have})
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true",
                    help="gate for pox-check-static: fail only on errors not listed in "
                         "audit_trainer_refs_known.json (and on stale entries there)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    f = audit(a.map, a.all)
    if a.json:
        print(json.dumps(f, indent=1))
    elif a.summary:
        from collections import Counter
        c = Counter((r["map"], r["kind"]) for r in f)
        for (m, k), n in sorted(c.items()):
            print(f"{k:9} {n:3}  {m}")
    else:
        for r in f:
            extra = f" -> loads {r.get('loads')} ({r.get('loads_class')}, {r.get('loads_gender')})" if r.get("loads") else ""
            if r.get("pic"):
                extra += f" pic {r['pic']!r}"
            print(f"{r['kind']:9} {r['map']} obj {r['local_id']} ({r['x']},{r['y']}) {r['gfx']} {r['trainer']}{extra}")
    if a.check:
        known = {(k["map"], k["trainer"]): k["why"] for k in json.loads(KNOWN.read_text())["known"]}
        errors = [r for r in f if r["kind"] != "GENDER"]
        new = [r for r in errors if (r["map"], r["trainer"]) not in known]
        seen = {(r["map"], r["trainer"]) for r in errors}
        stale = [k for k in known if k not in seen]
        for r in new:
            print(f"NEW {r['kind']}: {r['map']} {r['trainer']} -> {r.get('loads')}")
        for m, t in stale:
            print(f"STALE known entry (fixed? remove it): {m} {t}")
        print(f"audit_trainer_refs --check: {len(errors)} error(s), {len(errors) - len(new)} known, "
              f"{len(new)} new, {len(stale)} stale")
        return 1 if new or stale else 0
    kinds = {}
    for r in f:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(f"audit_trainer_refs: {len(f)} finding(s) {kinds}", file=sys.stderr)
    return 1 if any(r["kind"] != "GENDER" for r in f) else 0


if __name__ == "__main__":
    sys.exit(main())
