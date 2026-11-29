---
title: Route 20West
slug: plasticox-route20west
kind: Route
act: 3
stage: "9 — Cinnabar and the Mansion"
depth: full
wiki: plasticox-route20west
maps: [PlasticOx_Route20West]
also_maps: [SeafoamIslands_1F_Frlg, SeafoamIslands_B1F_Frlg, SeafoamIslands_B2F_Frlg, SeafoamIslands_B3F_Frlg, SeafoamIslands_B4F_Frlg]
flags: [FLAG_POX_TRIGGERS_ENABLED, FLAG_POX_STOPPED_SEAFOAM_B3F_CURRENT, FLAG_POX_STOPPED_SEAFOAM_B4F_CURRENT]
trainers: [TRAINER_TARA, TRAINER_DEAN, TRAINER_MISSY, TRAINER_ALICE]
status: implemented
---

# Route 20West

> **2026-11-29: superseded by the FRLG Route 20.** The live sea passage is now the whole
> donor map `Route20_Frlg` (`MAP_ROUTE20`, 120×20): Cinnabar ↔ its west edge (offset 0),
> its east edge ↔ Mossdeep (offset −10), all in `south_isles.SEAMS`. Its own rocks keep the
> two sides apart (no surf-around): from Cinnabar the only door is `(72,14)` →
> Seafoam 1F's east entrance, so the cave runs east to west as designed; the cave's west
> entrance returns to `(60,8)`, on the Mossdeep side. The warden, angler, sign and
> trainers moved onto `Route20_Frlg`; `PlasticOx_Route20West` / `East` are unreachable.
> Harness: `plastic_ox/demo/test_south_sea.py`.

## Snapshot

A 66×20 strip of open ocean between Cinnabar's south shore and the black rock that holds Seafoam Islands' western door. The player surfs in across the west edge straight from Cinnabar's east quay (a map connection, same 20 rows), crosses north-east past four shoals and three bare islets, and leaves the sea at `(60,8)`, the only landing on the map. It is the doorstep of the Seafoam passage, and its emotional note is exposure: after a chapter of mansion corridors, all this map has is wind, salt, four swimmers and an angler.

## Plot points

1. **Leaving Cinnabar.** Since 2026-11-28 there is no portal and no flag: Cinnabar's east edge is a right connection to this map's west edge (offset 0, `south_isles.SEAMS`), so the player surfs off the quay and keeps swimming, before or after BLAINE. The tilesets differ, so Cinnabar draws plain sea past its edge (`src/plastic_ox_borders.c` `sSeamZones`). STRENGTH (the Mansion's key) is still what gets a player through Seafoam. The route itself adds no information, only distance.
2. **Arrival resets the dungeon.** `PoxRegion_Arrival_PlasticOx_Route20West` calls `Route20_EventScript_ResetSeafoamBouldersForB3F` and `...ForB4F` while `FLAG_POX_STOPPED_SEAFOAM_B3F_CURRENT` / `...B4F` are unset, clearing the boulder hide-flags (`FLAG_POX_HIDE_SEAFOAM_1F_BOULDER_1` and its neighbours). In play: leave the cave before the current is stopped and the rocks are back where they started. Once the flag is set, the reset no longer fires.
3. **One door.** The map's single warp at `(60,8)` is an `MB_NON_ANIMATED_DOOR` in the rock, landing at `MAP_SEAFOAM_ISLANDS_1F` warp 3; the rock above it is the map's only dry land.
4. **No bypass, structurally.** The only connection is the west edge back to Cinnabar; the east edge has none, so there is no surf line to `PlasticOx_Route20East`. v7's "no surf-around" rule is enforced by an invisible map edge, not by anything the player can see.
5. **Swimmers.** TARA `(8,11)`, DEAN `(23,10)` (the route's six-Pokémon boss), MISSY `(34,7)` and ALICE `(54,11)` stand where FRLG put Route 20's western swimmers and speak FRLG's Melissa / Dean / Nora / Tiffany lines. Cinnabar checkpoint: UU, Lv 39–42 (`apply_trainer_teams_v2.py` ROSTERS).

**Must not:** name Bill, Silph, the adaptive system, or the Weather Institute; stage a Rocket appearance; explain the current reset in system language; spoil what waits inside Seafoam or on the eastern half; or give the cave mouth a level-name sign ("SEAFOAM ISLANDS →").

## Key interactions

The landing holds one angler and one sign; the cave has one worker at each door. One warp, one coord event, one arrival script.

| Interaction | Where | Trigger / state | Current behavior | Target behavior |
| --- | --- | --- | --- | --- |
| Seafoam cave mouth | `(60,8)` warp | always | warp to `MAP_SEAFOAM_ISLANDS_1F` warp 3; the signpost drawn at `(64,8)` now reads "SEAFOAM ISLANDS - WEST DOOR / No landing past this rock. / Watch the swell." (`PoxIsles_CaveSign`) | shipped |
| Angler | `(58,11)` `PoxIsles_Angler` | always | wind, a dry line, the cave breathing on the ebb | shipped |
| Ice cutter | Seafoam 1F `(4,18)` `PoxIsles_IceCutter` | `FLAG_POX_STOPPED_SEAFOAM_B4F_CURRENT` | cuts ice for the Mossdeep boats; says the water "takes the rocks back" if you leave early; once the lower current is stopped, hears the quiet | shipped |
| Swimmer | Seafoam 1F `(34,18)` `PoxIsles_Swimmer` | always | flat water to Mossdeep; the launch tower shows before the beach | shipped |
| B4F signs and sage | Seafoam B4F `(14,18)`, `(30,2)`; `PoxSeafoam_ArticunoSage` | always | the boulder hint is scratched into the rock, the current warning is a tin plate on a rope; the sage keeps Articuno "the cold and the quiet" | shipped |
| Cinnabar crossing | west edge, rows 0–19 | always | map connection to `CinnabarIsland_Frlg`, both ways | shipped 2026-11-28 |
| Swimmers | `(8,11)`, `(23,10)`, `(34,7)`, `(54,11)` | sight | `TRAINER_TARA`, `TRAINER_DEAN` (boss), `TRAINER_MISSY`, `TRAINER_ALICE` | shipped 2026-11-28 |
| Arrival reset | map load | `FLAG_POX_STOPPED_SEAFOAM_B3F_CURRENT` / `...B4F` unset | restores the Seafoam boulders; the ice cutter says so in his own words | shipped |
| Open water | x 0–47 | always | `MB_OCEAN_WATER`, no current; Surf and fishing roll `gPoxUURoute20West` | one visible reason for the one-wayness: current, rock field, or drop |
| Shoals | `(24,6)` `(42,9)` `(16,14)` sand, `(32,13)` shallow bank | always | `MB_SAND` and `MB_SHALLOW_WATER`, decorative | two become landmarks: a bait digger's spot, a hidden find |
| Rock islets | `(2,8)` `(13,9)` `(8,13)` | always | plain `MB_NORMAL` rock, no object | one gets a marker or a nesting bird; no more |
| Donor duplicate | `Route20_Frlg` | unreachable | 120×20, eleven trainer objects, two Seafoam warps, its own copy of the reset | retire (see Open questions) |

- **Seafoam warden** (HIKER, 61,9, beside the west door): stepping onto the door's approach (60,9) without STRENGTH (the STRENGTH KEY or a party Pokemon that knows it) gets the player turned back: the boulders inside seal the passage. With STRENGTH the step is free. Talking to him gives a short word about the shifted boulders.

## Dialogue guidance

- **Who speaks:** today nobody. If voices are added they belong to the rock, not the water: a bait digger on the shoals, a diver working a float line, a fisherman waiting out the swell, and one sign. The swimmers' FRLG battle lines are the only challenges.
- **Register:** short, practical, weathered. People talk about swell, cold, what the tide left, whether the cave is breathing in or out. Numbers and named things (hours, metres, which way the wind turned) carry the texture; nobody explains the world.
- **Before / after:** the water reads the same before and after Seafoam. The one shift is the reset — a diver describing the cave "spitting the boulders back" is saying out loud what the arrival script already does.
- **The sign is not a system message:** distance, weather, consequence — never a map name with an arrow under it.

> BAIT DIGGER: The tide leaves the crabs under the black rock. It leaves the hooks too. I take the crabs.

> DIVER: The cave pulls on the ebb. If you feel it pulling, you are already too close to the door.

> FISHERMAN: Two hours out of Cinnabar and the wind turned. My line has been dry since the turn.

> SIGN: SEAFOAM ISLANDS / West door. No landing past this rock. Watch the swell.

- **Do not:** mention the Mansion, Entei, Blaine, Bill, Silph, or "the system"; describe the reset as a mechanic; write a challenge line for a battle that cannot start; give two speakers the same warning; or make the sea haunted.

## Inspiration

- **Kagoshima Bay under Sakurajima** — black volcanic rock, warm shallows at the edge of cold water, ash in the wind, fishermen who read the mountain before the sky. Converts into the Lavaridge rock on the islets and the bait digger's trade.
- **Jeju and Pembrokeshire sea caves** — a blowhole that inhales before it spits, a swell window measured in minutes, a local rule about not entering on the push. Converts into the cave-mouth sign and the diver's tide knowledge.
- **Ama free divers** — one breath, a float line, a knife, a basket, cold that arrives in the fingers first. Converts into the diver as a worker, not a swimmer: she is not here to race the player.
- **Small-boat offshore fishing** — handlines, chum, a bonito troll, a skipper who stops talking when the birds go quiet. Converts into the fisherman and into the route's only plausible reward: something left on a rock, not handed over.
- **FireRed/LeafGreen Route 20's rhythm** — a long water road dotted with swimmers and one rock at the far end holding Seafoam. Keep the dots, lose the battles: the swimmers become two people on the shoals and one boat, and the silence is the point.

## Implementation hooks

- Wiki page `plasticox-route20west.html`; map `PlasticOx_Route20West` (`MAP_PLASTIC_OX_ROUTE20_WEST`, layout `LAYOUT_PLASTIC_OX_ROUTE20_WEST`, 66×20, HNS primary tileset with the Lavaridge secondary, `MAPSEC_ROUTE_20`, `REGION_HOENN`, `WEATHER_SUNNY`, `MUS_RG_ROUTE3`).
- Scripts: `data/maps/PlasticOx_Route20West/scripts.inc` holds only the `ON_TRANSITION` call to `PoxRegion_Arrival_PlasticOx_Route20West`; the arrival lives in `data/scripts/plastic_ox_region.inc`; the reset labels `Route20_EventScript_ResetSeafoamBouldersForB3F` / `...ForB4F` are defined in the donor `data/maps/Route20_Frlg/scripts.inc`.
- Gates: none; the Cinnabar side is a plain map connection.
- Trainers: `south_isles.SEA_TRAINERS` places them (`PoxIsles_Trainer*`); parties in `apply_trainer_teams_v2.py`. Encounters: `gPoxUURoute20West` (installed by `south_isles.install_sea_encounters`), cinnabar checkpoint UU, cap 42. Surf Lv37–41 TENTACRUEL / PELIPPER / LANTURN; fishing keeps the v5.5 rule (Old Rod MAGIKARP; Super Rod SEAKING, KINGLER, OCTILLERY, SEADRA, LANTURN). Route 20 East stays barren by its note.
- Dialogue: `plastic_ox/alpha/south_isles.py` (`PoxIsles_Angler`, `PoxIsles_CaveSign`, `PoxIsles_IceCutter`, `PoxIsles_Swimmer`) and `plastic_ox/alpha/seafoam/events.inc` (the sage). Harness: `plastic_ox/demo/test_south_isles.py`.
- Known gaps: the anti-bypass rule is an invisible border rather than a current, rock field, or one-way drop; the arrival silently undoes Seafoam's boulder work; a `REGION_HOENN` header and Lavaridge tileset sit on a Kanto sea map; the unreachable donor `Route20_Frlg` still duplicates this route and owns the reset labels.

## Open questions

- Keep the invisible border as the bypass guard, or add a current line between the shoals and the cave mouth? Recommend the current — v7 asks for a visible reason and the shoals already anchor it.
- Retire the donor `Route20_Frlg`, or keep it as the home of the reset labels? Its only live role is holding two labels; recommend moving them into the Plastic-Ox region file and retiring the donor.
- Should leaving Seafoam really undo the boulder work? The ice cutter now says it aloud; the mechanic itself is unchanged.
- ~~Encounters?~~ Retuned for the act-3 party: UU sea table, same species band as Route 21 (2026-11-27).
