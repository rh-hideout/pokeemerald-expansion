---
title: Route 34
slug: route34-hns
kind: Route
act: 4
stage: "12 — Saffron to Blackthorn"
depth: supporting
wiki: route34-hns
maps: [Route34_hns]
flags: [FLAG_POX_STORY_SPACE_CENTER, FLAG_POX_TRIGGERS_ENABLED, FLAG_POX_HIDDEN_ROUTE34_17, FLAG_POX_HIDDEN_ROUTE34_18]
items: [ITEM_SUPER_POTION, ITEM_RARE_CANDY]
status: drafted
---

# Route 34

## Snapshot

Saffron's north road. It replaced the empty Kanto Route 5 on the way to Meteor Falls: **Saffron → Route 34 → Route 115 → Meteor Falls → Blackthorn**. The player walks through Saffron's north gate room (`Gate_SaffronCity_Route5_hns`) and out of Route 34's old Ilex gatehouse at the bottom of the route `(30–33,67)`, then climbs a Johto field of grass, fences, a pond and headbutt trees to the north path `(25–28,0)`, which runs on as tall grass across the seam into Route 115. Thirteen objects, no trainers, signs for a country that has moved. The emotional note is *bureaucratic anticlimax*: a border post that still checks papers for a border nobody can find, on the last ordinary road before the mountains.

## Plot points

1. **The road opens with the city.** Both ends are gated on `FLAG_POX_STORY_SPACE_CENTER` plus `FLAG_POX_HIDE_SILPH_GIOVANNI` (Giovanni beaten). A SILPH scientist holds the Saffron gatehouse until then: the guard in Saffron's north gate room (`PoxRegion_saffron_route34_Guard`, region_v7 `GATE_ROOMS`) and the seam trigger `PoxRegion_route34_route115_a` on the north edge (`SEAM_TRAILS`, connection offset 6). Bruno never gates this road; Silph does.
2. **The old Act I door is shut.** `Route116` no longer has an `up` connection or a warp into Route 34. Route 34 is reached only from Saffron, so its OU encounters can't leak into Act I.
3. **The south strip is cut off.** Below the gatehouse, rows 77–89 (`x 20–29`) are a separate pocket: water and trees separate it from the road. Its objects (three cooltrainers `(20,84)`, `(22,87)`, `(25,84)` and the talking ball `(29,84)`) are now unreachable. Move them up or delete them.
4. **The day-care is real (done).** Route 117 is not in the region, so its interior `Route117_PokemonDayCare` is now Route 34's day-care: the door at `(33,31)` leads in and its exits return there. The old man at `(31,34)` (`LOCALID_ROUTE34_DAYCAREMAN`) runs `Route34_EventScript_DaycareMan`: his own idle line, then the engine's shared day-care man script (compatibility, egg hand-over). Sign 2 "DAY-CARE: now serving both regions" is now true.
5. **The signs describe the donor map.** `(29,8)` says "North: ILEX FOREST. South: anywhere." and `(33,65)` says "GOLDENROD CITY straight ahead." The real neighbours are Route 115 north and Saffron south. `(23,50)` promises trainers on a map with none.
6. **Item balls talk.** `(26,53)` and `(33,21)` use `OBJ_EVENT_GFX_POKE_BALL` for hiker lines and share a line. Replace the sprites and split the voices.

**Must not:** recap Silph; mention Silph, the League, the system or Bill; claim the route reaches Ilex Forest or Goldenrod; let the keeper explain breeding mechanics; explain the convergence; give the border joke to a fourth NPC.

## Key interactions

| Interaction | Where | Trigger / state | Current behavior | Target behavior |
| --- | --- | --- | --- | --- |
| Saffron gatehouse | doors `(30–33,67)` ↔ `Gate_SaffronCity_Route5_hns` | guard refuses until `FLAG_POX_STORY_SPACE_CENTER` | walk through the gate room to Saffron's north door `(28,5)` | keep |
| Route 115 seam | tall grass `(25–28,0–3)` | `PoxRegion_route34_route115_a`, same flag | walk north across the map connection onto Route 115's grass `(19–22,79)` | keep |
| Day-care | sign `(27,28)`, man `(31,34)`, door `(33,31)` | always | working Gen 3 day-care (deposit 2, level by steps, paid retrieval, eggs, hatching) | keep; `plastic_ox/demo/test_daycare.py` |
| Item-ball hikers | `(26,53)`, `(33,21)` | always | POKE_BALL sprite, duplicate line | hiker sprites, distinct lines |
| Orphaned south strip | rows 77–89 | unreachable | three cooltrainers and a talking ball nobody can reach | move them onto the road or delete them |
| Hidden items | `(47,38)` Super Potion, `(17,17)` Rare Candy | `FLAG_POX_HIDDEN_ROUTE34_17`, `_18` | hidden pickups | keep both; a candy is fine in the late game |

## Dialogue guidance

- **Who speaks:** people loitering at a border that no longer means anything: a day-care keeper with no day-care, a policeman who finally has traffic and resents it, a picnicker asleep on the line, travellers carrying gear north to the falls.
- **Register:** dry, self-interrupting, embarrassed at their own jokes; one border joke per screen. The road is busy now that Saffron is open, and nobody here knows how the city's business is going.

> PICNICKER: The line runs under the blanket. Half of me is north, half is south, and neither half is getting up.

> DAY-CARE MAN: People ask if we take eggs. We take coats. There is a hook by the door and a very good dog.

> POLICEMAN: Months with nobody, and now everyone's heading for the falls at once. I liked it better when the city was shut.

- **Do not:** say "convergence"; name Ilex Forest or Goldenrod as neighbours; mention Silph, Bruno or the League; let the day-care man describe breeding mechanics; turn the border into a riddle.

## Inspiration

- **A downgraded border crossing.** The old customs hut, two languages on a rusting sign, one official still checking papers for a country that moved its border in 1991. Converts into the policeman, the day-care man and "South: anywhere".
- **Johto's Route 34.** The day-care road with wild Ditto in the grass. Keep the Ditto and the day-care's silhouette; drop Goldenrod.

## Implementation hooks

- Wiki page / map: `route34-hns.html`; `Route34_hns` (`MAP_ROUTE34_HNS`, layout 60×90, `gTileset_Johto_General_Hns`, `MUS_RG_ROUTE24`).
- Topology: `saffron_route34` (`GATE_ROOMS`) and `route34_route115` (`TRAILS` + `SEAM_TRAILS`, anchor `(36,40)`) in `plastic_ox/alpha/region_v7.py`; the grass is laid by `plastic_ox/alpha/mossdeep_north_road.py`. Scripts are generated into `data/scripts/plastic_ox_region.inc`. `Route116`'s old connection and warp are removed there too.
- Scripts: `data/maps/Route34_hns/scripts.inc`, with objects `Route34_EventScript_Npc1`…`Npc13` and signs `Route34_EventScript_Sign1`…`Sign4`.
- Flags / items: `FLAG_POX_HIDDEN_ROUTE34_17` (Super Potion `(47,38)`), `FLAG_POX_HIDDEN_ROUTE34_18` (Rare Candy `(17,17)`); no `TRAINER_*` objects on the map.
- Encounters: OU band, owned by `plastic_ox/encounter_tables/apply_route34_115_v1.py` (`gPoxOURoute34Hns`): grass Lv 44–48 with 20% Ditto, Surf Lv 44–48, fishing Lv 40–48, and Headbutt `sPoxRoute34Headbutt` for the nine `MB_HEADBUTT_TREE` tiles (e.g. `(26,26)`).
- Known gaps: the orphaned south strip; two `OBJ_EVENT_GFX_POKE_BALL` NPCs; all four signs describe donor geography; sign 4 advertises trainers that do not exist; no sign yet names the road at either end.

## Open questions

- Should Route 34 get trainers to match Route 115's OU band, or stay a breather between Saffron and the beach dojo? Recommend a breather: Route 115 already has ten.
- Move the south-strip cooltrainers up onto the road, or delete them?
- Day-care: resolved, wired as a real one. The deposited Pokémon stand in the fenced flower yard east of the house at `(41,30)` and `(43,30)` (`LOCALID_ROUTE34_DAYCARE_MON_0/1`, `FLAG_TEMP_1/2`, shown by `Route34_EventScript_ShowDaycareMons` from the generated arrival callback).
