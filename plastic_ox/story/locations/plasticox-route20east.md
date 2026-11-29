---
title: Route 20East
slug: plasticox-route20east
kind: Route
act: 3
stage: "10 — Seafoam passage"
depth: full
wiki: plasticox-route20east
maps: [PlasticOx_Route20East]
flags: []
trainers: [TRAINER_KATIE, TRAINER_DARRIN, TRAINER_BARRY]
status: drafted
---

# Route 20East

> **2026-11-29: superseded by the FRLG Route 20.** The live sea passage is now the whole
> donor map `Route20_Frlg` (`MAP_ROUTE20`, 120×20): Cinnabar ↔ its west edge (offset 0),
> its east edge ↔ Mossdeep (offset −10), all in `south_isles.SEAMS`. Its own rocks keep the
> two sides apart (no surf-around): from Cinnabar the only door is `(72,14)` →
> Seafoam 1F's east entrance, so the cave runs east to west as designed; the cave's west
> entrance returns to `(60,8)`, on the Mossdeep side. The warden, angler, sign and
> trainers moved onto `Route20_Frlg`; `PlasticOx_Route20West` / `East` are unreachable.
> Harness: `plastic_ox/demo/test_south_sea.py`.

## Snapshot

The eastern half of the Seafoam passage: open water from the cave's east mouth to
Mossdeep's western beach. The player surfaces at `(6,14)` and swims east across a
map connection straight into Mossdeep's west water (Route 20 East rows 0–19 meet
Mossdeep rows 10–29). Three swimmers work the lane: the last trainers of the
sea leg before Mossdeep's Gym and Space Center.

## Plot points

1. **Out of the cave, not around it.** The cave mouth at `(6,14)` (Seafoam `1F`
   warp 4) is the only way in from the west: the map has no west connection,
   so Route 20 West's water never meets this lane. The "no surf-around" rule
   holds by geometry.
2. **The east edge is open sea.** Since 2026-11-28 the old portal
   (`PoxRegion_sea_mossdeep_a`, gated on `FLAG_POX_STORY_MANSION`) is gone. A
   right connection to `MAP_MOSSDEEP_CITY` (offset −10) carries the player across
   in either direction with no flag and no message (`south_isles.SEAMS`). The
   tilesets differ, so each side draws plain water past its edge
   (`src/plastic_ox_borders.c` `sSeamZones`).
3. **Reveal-ladder step 10 is a gap, not a scene.** Seafoam is the exploration
   breath between Cinnabar's archives and Mossdeep's Space Center. Nothing here
   advances the mystery; the route must not add a lore NPC or a washed-up clue.
4. **Three swimmers, no table.** KATIE `(27,10)`, DARRIN `(40,11)` and BARRY
   `(45,9)` (the route's six-Pokémon boss) stand where FRLG put Route 20's
   eastern swimmers and speak FRLG's lines. They are fought after Seafoam, so
   their teams sit at the mossdeep checkpoint (UUBL, Lv 44–47). The water itself
   still has no encounter table; the Seafoam floors carry the wild Pokémon.
5. **Mossdeep is next.** The beach is the town's west shore, in front of the
   Gym 6 and Space Center chapter.

**Must not:** name Bill, Silph, the adaptive system, or the Space Center
findings; add a Rocket, a shipwreck, or a researcher; put an item on the water;
explain why the ferry is off.

## Key interactions

| Interaction | Where | Trigger / state | Current behavior | Target behavior |
| --- | --- | --- | --- | --- |
| Seafoam east mouth | `PlasticOx_Route20East` `(6,14)` | always | warp to `MAP_SEAFOAM_ISLANDS_1F` warp 4 | keep; the cave must be the only way in from the west |
| Mossdeep crossing | east edge, rows 0–19 | always | map connection to `MossdeepCity` rows 10–29, both ways | shipped 2026-11-28 |
| Swimmers | `(27,10)`, `(40,11)`, `(45,9)` | sight | `TRAINER_KATIE`, `TRAINER_DARRIN`, `TRAINER_BARRY` (boss) with FRLG's Shirley / Darrin / Barry lines | shipped 2026-11-28 |
| Wild Pokémon | whole map | — | no encounter table | keep; Seafoam carries them |
| Map identity | `map.json` | — | `REGION_HOENN`, music `MUS_RG_ROUTE3` on a Kanto sea lane | align region/music with the other Kanto sea routes |

## Dialogue guidance

- The only voices are the three swimmers' FRLG battle lines. Do not add a
  talker to make the map feel busy.
- If a voice is ever added, it should be a working one at the edge of the
  passage — a diver checking a marker buoy, a ferry spotter on the Mossdeep
  beach, a fisherman who cannot believe the water is this empty. One line, and
  it should be about weather or work, never the plot.
- The register is wind, distance, and a little boredom. Short lines if any.

> DIVER (proposed): Two hours down and the only thing I found was a boot. Not
> mine, either.

> FERRY SPOTTER (proposed): You came out of the cave? Then you're the first
> thing I've seen all morning.

> FISHER (proposed): Not a nibble since the water changed. I keep coming out
> anyway. It's quieter than the harbour.

- **Do not:** give the sea a mystery, a survivor, a message in a bottle, or a
  legendary silhouette. Seafoam and Mossdeep carry those beats.

## Inspiration

- **Hoenn's open-water routes (127–129):** long blue lanes where the map itself
  is the encounter, and the relief of land is the reward. The difference here is
  that Plastic Ox keeps the lane empty, so the relief is Mossdeep.
- **Real ferry passages:** the half-hour between two islands where the deck is
  cold, the water is loud, and nobody speaks. That silence is the texture.
- **Diving and marker buoys:** orange floats, a channel marker, a bell buoy —
  visual furniture that says "shipping lane" without a single NPC.
- **Lighthouse logic:** Mossdeep's Space Center should be visible on the horizon
  as a white line before the player lands; the route exists to make that
  approach feel earned.
- **Dialogue conversion:** if the map ever gets a voice, it is a job on the
  water — a diver, a spotter, a fisherman — and the topic is the day, not the
  world.

## Implementation hooks

- Wiki page: `plasticox-route20east.html`
- Maps: `PlasticOx_Route20East` (`MAP_PLASTIC_OX_ROUTE20_EAST`), 47×20, layout
  `LAYOUT_PLASTIC_OX_ROUTE20_EAST`
- Warp: `(6,14)` → `MAP_SEAFOAM_ISLANDS_1F` warp 4
- Seam: right connection to `MAP_MOSSDEEP_CITY`, offset −10 (Mossdeep's left
  connection back, offset 10), owned by `plastic_ox/alpha/south_isles.py` `SEAMS`;
  no flag
- Trainers: `south_isles.SEA_TRAINERS` (placement, `PoxIsles_Trainer*` scripts);
  parties in `plastic_ox/tools/apply_trainer_teams_v2.py` ROSTERS; harness
  `plastic_ox/demo/test_south_sea.py`
- Audited 2026-11-27 with the Cinnabar / Seafoam / Mossdeep dialogue pass and left empty on purpose; on 2026-11-28 the Mossdeep portal became a sea connection and three swimmers were added at the maintainer's request.
- Known gaps: no encounter table; `REGION_HOENN` on a Kanto sea lane, and
  `MUS_RG_ROUTE3` is the Kanto Route 3 theme.

## Open questions

- Should the lane get a fishing table so the empty water still rewards a Surf
  user, or stay deliberately barren to keep Seafoam the only sea content?
- Align `REGION_HOENN` and the Route 3 music with the other Kanto sea routes, or
  treat the Hoenn metadata as harmless donor residue?
- If the Mossdeep landing is the first view of the town, should a landmark (the
  Space Center dome) be visible from the water tile instead of only after the
  warp?
