# 2026-11-30: Silph Co. Rockets, JESSIE and JAMES

Requested by the user: the Rocket at the Silph lift stays a grunt; the other two become
Rocket EXECUTIVES. Lavender's PROTON becomes JESSIE, the last Mt. Moon Rocket becomes JAMES,
each with their own sprites. Silph gets better animation and worldbuilding, including the
Weather Institute's scientist.

## Changes

- **Sprites.** No Jessie or James art existed in the repo or the HNS donor. Found online
  (sources in `plastic_ox/CREDITS.md`): `OBJ_EVENT_GFX_JESSIE` / `_JAMES` (palette tags
  `0x1138` / `0x1139`) and `TRAINER_PIC_JESSIE` / `_JAMES`, appended after
  `TRAINER_PIC_LEADER_CLAIR_HNS`.
- **Lavender** (`lavender.py`): `TOWERGRUNT3` is EXECUTIVE JESSIE (new lines, sprite, female header).
- **Mt. Moon** (`mt_moon/`): `MOON_TEAM_ROCKET_GRUNT_4` at B2F `(37,21)` is EXECUTIVE JAMES.
- **Silph** (`saffron.py`, `build_story.py`): `SILPHGRUNT1` stays a grunt; `SILPHGRUNT2` = JESSIE,
  `SILPHGRUNT3` = JAMES, both calling back to their first fights. Beaten Rockets walk off: the lift
  grunt jogs away, JESSIE runs to the east pad and warps out, JAMES runs north. GIOVANNI turns his
  back before leaving. VALE is held in the 11F lift lobby, then joins the staff at the terminal.
  1F gains a wandering Rocket lookout, a stranded worker and a technician. No new flags.
- Trainer ids, party bodies and flags are unchanged. Header baseline updated for the four renamed trainers.

## Follow-ups

- Teams are unchanged. Themed Jessie/James parties (Arbok/Seviper, Weezing/Victreebel) would
  need a pass through `apply_trainer_teams_v2.py` tier checks.
- Confirm reuse terms for the donor sprites before a public release.
