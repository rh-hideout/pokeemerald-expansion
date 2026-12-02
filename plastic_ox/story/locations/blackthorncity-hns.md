---
title: Blackthorn City
slug: blackthorncity-hns
kind: City
act: 5
stage: "14 — Blackthorn and Clair"
depth: full
wiki: blackthorncity-hns
maps: [BlackthornCity_hns]
also_maps: [PlasticOx_ClairGym]
flags: [FLAG_POX_STORY_SPACE_CENTER, FLAG_BADGE08_GET, FLAG_SYS_GAME_CLEAR]
badges: [8]
trainers: [TRAINER_PLASTIC_OX_CLAIR]
status: drafted
---

# Blackthorn City

## Snapshot

A 59 × 60 valley city that is the last stop on the northern road: arrived from `MeteorFalls_1F_1R` through the old Ice Path mouth at `(42,22)`, left downhill by walking off the south road (x 20–23) onto `Route45_hns`. Gym 8 is here, and it is the only appointment in town — Clair, six OU Pokémon at Lv.58–59, and then nothing: no villain, no machine, no reveal. The emotional note is *closing time at altitude*: a working mountain town that will finish its day whether or not the player wins.

## Plot points

1. **Arrival is a cave mouth.** Meteor Falls' east stair `(27,18)` comes out of the HNS Ice Path mouth at `(42,22)` (warp 7), a plain warp pair owned by `plastic_ox/alpha/blackthorn.py`. The north is already behind the Saffron gates, so it has no gate of its own. There is no cutscene and no gate dialogue — the city simply starts.
2. **The Gym has a real door and a doorman.** The Gym's own front door `(24,26)` is warp 2. A young trainer beside it at `(23,27)` runs `Pox_ClairGuide`, which requires `FLAG_POX_STORY_SPACE_CENTER` and otherwise falls through to `Pox_NotReady` — "There is still something to do before you can continue. Ask the local guide." He *is* the local guide. Rewrite that refusal as a doorman with a schedule, and the joke lands as bureaucracy instead of a broken predicate.
3. **Badge 8: Clair.** `PlasticOx_ClairGym` `(20,5)` `Pox_Clair`, at the top of the HNS lava hall (`LAYOUT_BLACKTHORN_CITY_GYM_HNS`): four bridges come down one at a time as the player steps on each marked row (`VAR_POX_BLACKTHORN_GYM_STATE`), past five Gym trainers (TOBIN, MAREN, KEIRAN, ANSEL, SERA; OU Lv 54–57). She fights `TRAINER_PLASTIC_OX_CLAIR` (Gyarados, Jolteon, Swampert, Tyranitar, Medicham, Flygon; Leftovers across the team, Lum Berry on Tyranitar), then sets `FLAG_BADGE08_GET` and prints the shared gym line `Pox_Text_Badge`. **Reveal-ladder step 15.** Nothing is explained here on purpose.
4. **Badge 8 does not finish the gate.** The League gate at Ecruteak west checks all eight badge flags, and Clair's may be earned before badge 7. If the player wins here holding seven, the doorman's revisit line (`Pox_Done`: "You've taken care of things here. Good luck on the next road!") is actively wrong — the town must send them back to Saffron's Fighting Dojo, not onward.
5. **The one line that must change state.** `Pox_LeagueRoad` at `(25,27)` tells every visitor "The LEAGUE gate is west of ECRUTEAK. Bring all eight BADGES." — including the player who just collected the eighth. Branch it on `FLAG_BADGE08_GET` (and on the seventh badge flag) so the town acknowledges the ending it is standing next to.
6. **The downhill exit.** The south road (x 20–23) runs straight onto Route 45 through its native HNS map connection (`region_v7.SEAM_TRAILS['blackthorn_route45']`, offset −6). The bottom row carries `PoxRegion_blackthorn_route45_a` triggers that step the player back before the Space Center flag and fall through after it. This is the fast return into the early world and the only exit that is not Meteor Falls.

**Must not:** stage a Rocket appearance, a reactivated machine, or a post-Silph recap; require Bruno before Clair or recap Silph (it is always finished by now); name Bill or the adaptive system; say "convergence"; tell the player the League gate is Clair's reward rather than the eighth badge's.

## Key interactions

| Interaction | Where | Trigger / state | Current behavior | Target behavior |
| --- | --- | --- | --- | --- |
| Gym doorman | town `(23,27)` `Pox_ClairGuide` | needs `FLAG_POX_STORY_SPACE_CENTER` | "CLAIR's challenge is this way." then warps to `MAP_PLASTIC_OX_CLAIR_GYM` `(20,57)`, just inside the hall's door; otherwise the generic `Pox_NotReady` | keep the warp, replace the refusal: the door opens when the northern road does, and he says so in hours |
| League-road boy | town `(25,27)` `Pox_LeagueRoad` | always | one static line about Ecruteak and eight badges | three states: under eight, seven-with-Clair-beaten, eight |
| Four bodies, two strings | town `(27,39)`, `(44,31)`, `(12,40)`, `(33,44)` `BlackthornCity_EventScript_Npc3`–`Npc6` | always | "Dragon training takes patience…" and "The mountain air makes every morning sharp…" alternating | four people: feed merchant, guesthouse laundress, a tamer, a baker's black belt |
| Ice Path mouth | town `(42,22)` warp 7 | always | warps to `MeteorFalls_1F_1R` `(27,18)` | keep; add nothing to it |
| Route 45 seam | town south edge `(19–25,59)` `PoxRegion_blackthorn_route45_a` | `FLAG_POX_STORY_SPACE_CENTER` | walk-across map connection; closed arm steps the player back up | keep |
| Houses | `(21,39)` House 1, `(36,41)` House 2, `(10,49)` House 3 | always | grandmother and DRATINI; the laundress; move deleter and move tutor | keep |
| Clair | `PlasticOx_ClairGym` `(20,5)` `Pox_Clair` | `FLAG_POX_STORY_SPACE_CENTER`, then `FLAG_BADGE08_GET` | "Show me what you and your POKéMON have learned!" then `trainerbattle_single`; on win the generic badge box | give her a pre-battle line about the team she is testing, and a badge-8 specific post line |
| Gym door | `PlasticOx_ClairGym` `(20,58)` warp 0 | always | the hall's own door back to town warp 2 `(24,26)` | keep; the old exit attendant is gone |
| Gym trainers | `PlasticOx_ClairGym` `(15,42)`, `(21,42)`, `(30,30)`, `(18,17)`, `(22,17)` | always | `TRAINER_PLASTIC_OX_BLACKTHORN_TOBIN`, `TRAINER_PLASTIC_OX_BLACKTHORN_MAREN`, `TRAINER_PLASTIC_OX_BLACKTHORN_KEIRAN`, `TRAINER_PLASTIC_OX_BLACKTHORN_ANSEL`, `TRAINER_PLASTIC_OX_BLACKTHORN_SERA` (ids 987–991), sight battles, one after-line each | keep; owned by `plastic_ox/alpha/blackthorn.py` |
| Gym statues | `PlasticOx_ClairGym` `(17,55)`, `(23,55)` | `FLAG_BADGE08_GET` | plaque; adds the player's name after the badge | keep |
| Den elder | town `(26,13)` `BlackthornCity_EventScript_DenElder` | hidden by `FLAG_SYS_GAME_CLEAR` | stands in the Dragon's Den door `(26,12)` across the lake and says the POKéMON inside are far too powerful | keep; post-game content lives in `dragonsden-entrance-hns` |
| City services | town `(27,48)` → `MAP_POKEMON_CENTER_JOHTO_HNS`; `(16,48)` → `MAP_BLACKTHORN_CITY_MART_HNS` | always | the shared Johto Center; Blackthorn's own Mart (Ultra Balls, Max Potions, Full Restores, Max Repels) | keep |

## Dialogue guidance

- **The town speaks in closing times.** The last delivery, the last bus, the feed order, the laundry. Weather is the mountain's, and it decides the road. Nobody is excited that the player arrived.
- **Clair** is young, fast, and professionally bored of being the last appointment of everyone's journey. Short sentences, no mysticism, no comfort. She tests a team, not a chosen one, and her one useful line after the badge is logistics: seven stamps is not eight.
- **The doorman** owns a queue and an hour; treat him as staff, not a gatekeeper. **The tamer** talks husbandry — weight, feed, handling — the way a falconer does. **The League-road boy** counts, and counting is his whole personality.
- After `FLAG_BADGE08_GET` the town should relax by one degree: the doorman is off duty, the tamer is less careful with his opinion, and the road boy has stopped counting.

> DOORMAN: She takes one challenger an hour and she doesn't take walk-ins. You're early. Sit, or pace — most people pace.

> CLAIR: I don't care how you got up here. I care whether your sixth Pokémon is still standing when my sixth is.

> TAMER: Dragons don't want fire and they don't want glory. Same feed, same hour, same hands. The rest is reputation.

> LEAGUE BOY: Eight stamps and the gate opens. Seven and you've got a long walk back to a GYM that isn't mine.

> LAUNDRESS: Two loads a day and every one of them smells of cave water. That's METEOR FALLS for you. Sells well, that smell, to people who've never been.

- **Do not:** explain the merge, use "convergence", imply a dragon chose the player, let Clair mention Silph or Bill, or write a Gym guide who recites the badge rule as if it were a mystery.

## Inspiration

- **Kōyasan: the temple town at the end of the cable car.** Guesthouses, one last funicular, everything shutting at five while pilgrims arrive late. Converts directly to the doorman's appointment book, the laundress, and a town whose economy is arrivals.
- **Blaenau Ffestiniog or any slate valley town.** One road in, terraced houses, chapel, weather coming off the mountain, a bus that leaves once. Gives the Mart clerk and the feed merchant their stock and their grudge about the road.
- **A raptor mews at feeding time.** Scales, hoods, jesses, a weight log on a nail. This is how the tamer talks about dragons, and why "patience" is a technical term for him.
- **A sumo stable's morning practice.** Small door, no knocking, silence, the stablemaster decides who enters. Converts to the Gym's door policy and to Clair's refusal to perform for a visitor.
- **GSC's Dragon's Den, kept shut.** During the main story the Den is a door across the lake with an elder in it; nobody gets a test or a scene, and the Gym battle is the whole rite. It opens only in the post-game (see `dragonsden-entrance-hns`).

## Implementation hooks

- Wiki page: `blackthorncity-hns.html`; maps `BlackthornCity_hns` (`MAP_BLACKTHORN_CITY_HNS`) and `PlasticOx_ClairGym` (`MAP_PLASTIC_OX_CLAIR_GYM`).
- Scripts: `data/maps/BlackthornCity_hns/scripts.inc` (`BlackthornCity_EventScript_Npc3`–`Npc6`); `data/maps/BlackthornCity_{House1,House2,House3,Mart}_hns/scripts.inc`; `data/scripts/plastic_ox_story.inc` (`Pox_Clair`, `Pox_ClairGuide`, `Pox_ClairGymExit`, `Pox_LeagueRoad`, `Pox_NotReady`, `Pox_Done`, `Pox_Text_Badge`); `data/scripts/plastic_ox_region.inc` (`PoxRegion_blackthorn_route45_a`, empty `PoxRegion_Arrival_BlackthornCity_hns`).
- Gates: `Pox_ClairGuide` requires `FLAG_POX_STORY_SPACE_CENTER`; the badge is `FLAG_BADGE08_GET`; the League checkpoint is elsewhere and checks all eight.
- Known gaps: `Pox_Text_Badge` is one shared string for all eight Gyms. The town plays `MUS_RG_FUCHSIA` and the Gym `MUS_RG_GYM`: Plastic Ox maps HNS music onto RG tracks (`plastic_ox/alpha/IMPORT_GUIDE.md`), so there is no Johto city theme to use. Clair still has the generic pre-battle and badge lines.

## Open questions

- Should the Gym become a real warp on the building's door with the doorman as flavour, or stay an NPC teleport? Today the most important building in the city has no door, and the exit NPC is the only way out of the Gym.
- Is `FLAG_POX_STORY_SPACE_CENTER` the intended predicate for this door, or a copy-paste from the Saffron gates? The whole northern region already requires it at Meteor Falls, so the extra refusal may be redundant.
- Does Clair staff her Gym with anyone? The Rustboro layout holds one leader and one exit; a bare duel is a defensible statement for Gym 8, but then the layout should look like a dragon hall, not a rock maze.
- When badge 7 is still missing, who explains the gap — the doorman, the road boy, or the Ecruteak checkpoint on the return? Pick one and keep the other two silent.
- Repoint the city music, or is the Kanto route theme a placeholder that ships?
