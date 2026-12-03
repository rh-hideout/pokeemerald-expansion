#ifndef GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H
#define GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H

#include "constants/plastic_ox_story.h"

// Persistent imported events and future Sage trainer victories. Byte-aligned
// virtual range stored in appended SaveBlock3 bytes; never cleared by the RTC.
#define POX_EVENT_FLAGS_START 0xB00
#define POX_EVENT_FLAGS_COUNT 128
#define POX_SAGE_TRAINER_FLAGS_START (POX_EVENT_FLAGS_START + 64)

// Extended Plastic Ox flags: the default home for new persistent flags.
// Appended SaveBlock3 bytes with their own magic, so existing saves start
// with all of them clear. Allocate in order; see the plastic-ox-flags skill
// and plastic_ox/tools/audit_flags.py. Never renumber a released ID.
#define POX_EXT_FLAGS_START 0xB80
#define POX_EXT_FLAGS_COUNT 1024
// Win flags for Plastic Ox trainers with ids 975+ (TRAINER_FLAG in flags.h):
// Kanto trainers moved off FRLG trainer ids. 128 slots, 0xBC0-0xC3F.
#define POX_KANTO_TRAINER_FLAGS_START (POX_EXT_FLAGS_START + 64)
#define POX_KANTO_TRAINER_FLAGS_COUNT 128
#define POX_KANTO_TRAINER_ID_START 975
#define FLAG_POX_MANSION_SWITCH (POX_EVENT_FLAGS_START + 0)
#define FLAG_POX_CINNABAR_QUIZ_1 (POX_EVENT_FLAGS_START + 1)
#define FLAG_POX_CINNABAR_QUIZ_2 (POX_EVENT_FLAGS_START + 2)
#define FLAG_POX_CINNABAR_QUIZ_3 (POX_EVENT_FLAGS_START + 3)
#define FLAG_POX_CINNABAR_QUIZ_4 (POX_EVENT_FLAGS_START + 4)
#define FLAG_POX_CINNABAR_QUIZ_5 (POX_EVENT_FLAGS_START + 5)
#define FLAG_POX_CINNABAR_QUIZ_6 (POX_EVENT_FLAGS_START + 6)

// FRLG hidden-item flags need persistent storage in the Emerald build. Their
// original IDs collide with Hoenn flags, so GetFlagPointer routes this virtual
// range to SaveBlock3 without changing SaveBlock1's established offsets.
#define POX_KANTO_HIDDEN_FLAGS_START 0xA00
#define POX_KANTO_HIDDEN_FLAGS_COUNT 191
#define POX_KANTO_HIDDEN_FLAGS_END (POX_KANTO_HIDDEN_FLAGS_START + POX_KANTO_HIDDEN_FLAGS_COUNT - 1)

// Both games name an Ultra Ball in Victory Road 1F identically. Keep the
// imported Kanto item separate from Emerald's original item.
#define FLAG_POX_KANTO_HIDDEN_ITEM_VICTORY_ROAD_1F_ULTRA_BALL (POX_KANTO_HIDDEN_FLAGS_START + 37)

// Plastic Ox alpha flags (emerald build only).
//
// New flags: use the POX_EXT_FLAGS block above unless something needs a low
// SaveBlock1 ID. "python3 plastic_ox/tools/audit_flags.py --free" lists every
// usable ID; the plastic-ox-flags skill explains the pools.
//
// Historic allocation: documented-unused general flags 0x264-0x2BB (full),
// then audited unused Emerald flags listed below. FLAGS_COUNT (= DAILY_FLAGS_END + 1)
// sizes the save-block flag array, so anything at or above it would write
// out of bounds, and the 0x500+ / 0x920+ sub-ranges belong to trainer and
// daily flags.

#define POX_FLAGS_START 0x264

// Unused daily flags, cleared by the existing RTC daily update. No save resize.
#define FLAG_POX_DAILY_R29_LUM    0x923
#define FLAG_POX_DAILY_R46_SITRUS 0x924
#define FLAG_POX_DAILY_R46_LIECHI 0x925
#define FLAG_POX_DAILY_R44_SALAC  0x926
#define FLAG_POX_DAILY_R44_PETAYA 0x927
#define FLAG_POX_DAILY_R35_PERSIM 0x928
#define FLAG_POX_DAILY_PARK_CONTEST 0x929
#define FLAG_POX_DAILY_R37_SITRUS 0x933

// Gate-local crowd visibility, recalculated before spawning map objects.
#define FLAG_POX_HIDE_PARK_CONTEST_CROWD FLAG_TEMP_1
#define FLAG_POX_HIDE_PARK_WARDEN FLAG_TEMP_2

// Scripts may set/clear this to keep frame-sensitive field sequences at 1x.
#define FLAG_PREVENT_OVERWORLD_SPEEDUP 0x27F

// Story beats, one per completed beat (see plastic_ox/alpha/STORY_TRIGGERS.md).
#define FLAG_POX_STORY_STARTER   (POX_FLAGS_START + 0x00)
#define FLAG_POX_STORY_ILEX      (POX_FLAGS_START + 0x01)
#define FLAG_POX_STORY_MTMOON    (POX_FLAGS_START + 0x02)
#define FLAG_POX_STORY_WEATHER   (POX_FLAGS_START + 0x03)
#define FLAG_POX_STORY_MANSION   (POX_FLAGS_START + 0x04)
#define FLAG_POX_STORY_SILPH     (POX_FLAGS_START + 0x05)
#define FLAG_POX_TRIGGERS_ENABLED (POX_FLAGS_START + 0x06)

// Pallet opening: persistent introduction and retryable supply gift.
#define FLAG_POX_LAB_INTRO (POX_FLAGS_START + 0x07)
#define FLAG_POX_STARTER_SUPPLIES (POX_FLAGS_START + 0x08)
#define FLAG_POX_ELM_TMS (POX_FLAGS_START + 0x09)
#define FLAG_POX_ELM_EXP_ALL (POX_FLAGS_START + 0x0A)
#define FLAG_POX_EXP_ALL (POX_FLAGS_START + 0x0B)

// Trigger-build-only NPCs hidden in the walkable build (and re-hidden/removed
// by their story beats in the trigger build).
#define FLAG_POX_HIDE_R29_GUARD         (POX_FLAGS_START + 0x0C) // beat 0: R29 gate guard leaves once starter is chosen
#define FLAG_POX_HIDE_MTMOON_GRUNT_1    (POX_FLAGS_START + 0x0D) // beat 5: Rocket I
#define FLAG_POX_HIDE_MTMOON_GRUNT_2    (POX_FLAGS_START + 0x0E)
#define FLAG_POX_HIDE_MTMOON_SCIENTIST  (POX_FLAGS_START + 0x0F)
#define FLAG_POX_HIDE_LAVENDER_GRUNT_1  (POX_FLAGS_START + 0x10) // beat 12: Rocket II tower floors
#define FLAG_POX_HIDE_LAVENDER_GRUNT_2  (POX_FLAGS_START + 0x11)
#define FLAG_POX_HIDE_SILPH_GRUNT_1     (POX_FLAGS_START + 0x12) // beat 16: Rocket III
#define FLAG_POX_HIDE_SILPH_GRUNT_2     (POX_FLAGS_START + 0x13)
#define FLAG_POX_HIDE_SILPH_GRUNT_3     (POX_FLAGS_START + 0x14)
#define FLAG_POX_HIDE_SILPH_GIOVANNI    (POX_FLAGS_START + 0x15)
#define FLAG_POX_HIDE_SAFFRON_GATE_NPC  (POX_FLAGS_START + 0x16) // retired: reserve ID; northern OU access uses Space Center

// Battle-demo NPCs hidden in the walkable/trigger alpha builds; visible only
// in the PLASTIC_OX_BUILD=battle build (see Makefile, src/new_game.c).
#define FLAG_POX_HIDE_BATTLE_OAK_PALLET  (POX_FLAGS_START + 0x17) // Oak in PalletTown (ADV OU team gift)
#define FLAG_POX_HIDE_BATTLE_OAK_LAB     (POX_FLAGS_START + 0x18) // Oak in Oak's Lab (ADV OU team gift)
#define FLAG_POX_HIDE_BATTLE_LANCE       (POX_FLAGS_START + 0x19) // Lance in OldaleTown (battle trigger)

// Item balls / hidden items for imported maps. This run is full at +59;
// additions must use the audited supplemental range, never continue into 0x2BC.
#define POX_HIDDEN_ITEMS_BASE           (POX_FLAGS_START + 0x1C) // 0x280; run ends at 0x2BB

// Wave 1C (Leg A) item placements.
#define FLAG_POX_HIDDEN_R29_POTION             (POX_HIDDEN_ITEMS_BASE + 0)
#define FLAG_POX_HIDDEN_R30_POTION_1           (POX_HIDDEN_ITEMS_BASE + 1)
#define FLAG_POX_HIDDEN_R30_POTION_2           (POX_HIDDEN_ITEMS_BASE + 2)
#define FLAG_POX_HIDDEN_R31_POKEBALL           (POX_HIDDEN_ITEMS_BASE + 3)
#define FLAG_POX_HIDDEN_R31_ANTIDOTE           (POX_HIDDEN_ITEMS_BASE + 4)
#define FLAG_POX_HIDDEN_R46_REVIVE             (POX_HIDDEN_ITEMS_BASE + 5)
#define FLAG_POX_HIDDEN_DARKCAVE_POTION        (POX_HIDDEN_ITEMS_BASE + 6)
#define FLAG_POX_HIDDEN_DARKCAVE_REVIVE        (POX_HIDDEN_ITEMS_BASE + 7)
#define FLAG_POX_HIDDEN_DARKCAVE_MAXREVIVE     (POX_HIDDEN_ITEMS_BASE + 8)
#define FLAG_POX_HIDDEN_DARKCAVE_ELIXIR        (POX_HIDDEN_ITEMS_BASE + 9)
#define FLAG_POX_HIDDEN_DARKCAVE_MAXETHER      (POX_HIDDEN_ITEMS_BASE + 10)
#define FLAG_POX_HIDDEN_DARKCAVE_BLACKFLUTE    (POX_HIDDEN_ITEMS_BASE + 11)
#define FLAG_POX_HIDDEN_CHERRYGROVE_NUGGET_1   (POX_HIDDEN_ITEMS_BASE + 12)
#define FLAG_POX_HIDDEN_CHERRYGROVE_NUGGET_2   (POX_HIDDEN_ITEMS_BASE + 13)


// Wave 2 (Legs B+C) items/hidden.
#define FLAG_POX_HIDDEN_ILEXFOREST_13            (POX_HIDDEN_ITEMS_BASE + 14)
#define FLAG_POX_HIDDEN_ILEXFOREST_14            (POX_HIDDEN_ITEMS_BASE + 15)
#define FLAG_POX_HIDDEN_ILEXFOREST_15            (POX_HIDDEN_ITEMS_BASE + 16)
#define FLAG_POX_HIDDEN_ILEXFOREST_16            (POX_HIDDEN_ITEMS_BASE + 17)
#define FLAG_POX_HIDDEN_ILEXFOREST_7             (POX_HIDDEN_ITEMS_BASE + 18)
#define FLAG_POX_HIDDEN_ILEXFOREST_8             (POX_HIDDEN_ITEMS_BASE + 19)
#define FLAG_POX_HIDDEN_ILEXFOREST_9             (POX_HIDDEN_ITEMS_BASE + 20)
#define FLAG_POX_HIDDEN_MTMOON_CAVE_21           (POX_HIDDEN_ITEMS_BASE + 21)
#define FLAG_POX_HIDDEN_ROUTE14_23               (POX_HIDDEN_ITEMS_BASE + 22)
#define FLAG_POX_HIDDEN_ROUTE2_1                 (POX_HIDDEN_ITEMS_BASE + 23)
#define FLAG_POX_HIDDEN_ROUTE2_19                (POX_HIDDEN_ITEMS_BASE + 24)
#define FLAG_POX_HIDDEN_ROUTE2_5                 (POX_HIDDEN_ITEMS_BASE + 25)
#define FLAG_POX_HIDDEN_ROUTE34_17               (POX_HIDDEN_ITEMS_BASE + 26)
#define FLAG_POX_HIDDEN_ROUTE34_18               (POX_HIDDEN_ITEMS_BASE + 27)
#define FLAG_POX_HIDDEN_ROUTE3_20                (POX_HIDDEN_ITEMS_BASE + 28)
#define FLAG_POX_HIDDEN_ROUTE4_1                 (POX_HIDDEN_ITEMS_BASE + 29)
#define FLAG_POX_HIDDEN_ROUTE4_22                (POX_HIDDEN_ITEMS_BASE + 30)
#define FLAG_POX_HIDDEN_ROUTE4_5                 (POX_HIDDEN_ITEMS_BASE + 31)

// Wave 3: unique item flags (old definitions aliased wave-2 items).
#define FLAG_POX_HIDDEN_NATIONALPARK_NORMAL_14   (POX_HIDDEN_ITEMS_BASE + 32)
#define FLAG_POX_HIDDEN_ROUTE24_18               (POX_HIDDEN_ITEMS_BASE + 33)
#define FLAG_POX_HIDDEN_ROUTE25_19               (POX_HIDDEN_ITEMS_BASE + 34)
#define FLAG_POX_HIDDEN_ROUTE36_15               (POX_HIDDEN_ITEMS_BASE + 35)
#define FLAG_POX_HIDDEN_ROUTE38_16               (POX_HIDDEN_ITEMS_BASE + 36)
#define FLAG_POX_HIDDEN_ROUTE38_17               (POX_HIDDEN_ITEMS_BASE + 37)

// Wave 2 (Legs B+C) items/hidden.
#define FLAG_POX_HIDDEN_ROUTE6_3                 (POX_HIDDEN_ITEMS_BASE + 38)

// Wave 4 (Legs F+G) items/hidden.
#define FLAG_POX_HIDDEN_ROUTE12_14               (POX_HIDDEN_ITEMS_BASE + 39)
#define FLAG_POX_HIDDEN_ROUTE12_15               (POX_HIDDEN_ITEMS_BASE + 40)
#define FLAG_POX_HIDDEN_ROUTE12_7                (POX_HIDDEN_ITEMS_BASE + 41)
#define FLAG_POX_HIDDEN_ROUTE12_9                (POX_HIDDEN_ITEMS_BASE + 42)
#define FLAG_POX_HIDDEN_ROUTE21_16               (POX_HIDDEN_ITEMS_BASE + 43)
#define FLAG_POX_HIDDEN_ROUTE21_17               (POX_HIDDEN_ITEMS_BASE + 44)
#define FLAG_POX_HIDDEN_ROUTE21_18               (POX_HIDDEN_ITEMS_BASE + 45)
#define FLAG_POX_HIDDEN_V7_46 (POX_HIDDEN_ITEMS_BASE + 46)
#define FLAG_POX_HIDDEN_V7_47 (POX_HIDDEN_ITEMS_BASE + 47)
#define FLAG_POX_HIDDEN_V7_48 (POX_HIDDEN_ITEMS_BASE + 48)
#define FLAG_POX_HIDDEN_V7_49 (POX_HIDDEN_ITEMS_BASE + 49)
#define FLAG_POX_HIDDEN_V7_50 (POX_HIDDEN_ITEMS_BASE + 50)
#define FLAG_POX_HIDDEN_V7_51 (POX_HIDDEN_ITEMS_BASE + 51)
#define FLAG_POX_HIDDEN_V7_52 (POX_HIDDEN_ITEMS_BASE + 52)
#define FLAG_POX_HIDDEN_V7_53 (POX_HIDDEN_ITEMS_BASE + 53)
#define FLAG_POX_HIDDEN_V7_54 (POX_HIDDEN_ITEMS_BASE + 54)
#define FLAG_POX_HIDDEN_V7_55 (POX_HIDDEN_ITEMS_BASE + 55)
#define FLAG_POX_HIDDEN_V7_56 (POX_HIDDEN_ITEMS_BASE + 56)
#define FLAG_POX_HIDDEN_V7_57 (POX_HIDDEN_ITEMS_BASE + 57)
#define FLAG_POX_STOPPED_SEAFOAM_B3F_CURRENT 0x03C
#define FLAG_POX_STOPPED_SEAFOAM_B4F_CURRENT 0x03D
#define FLAG_POX_HIDE_SEAFOAM_1F_BOULDER_1 0x03E
#define FLAG_POX_HIDE_SEAFOAM_1F_BOULDER_2 0x03F
#define FLAG_POX_HIDE_SEAFOAM_B1F_BOULDER_1 0x040
#define FLAG_POX_HIDE_SEAFOAM_B1F_BOULDER_2 0x041
#define FLAG_POX_HIDE_SEAFOAM_B2F_BOULDER_1 0x042
#define FLAG_POX_HIDE_SEAFOAM_B2F_BOULDER_2 0x043
#define FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_1 0x044
#define FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_2 0x045
#define FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_3 0x046
#define FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_4 0x047
#define FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_5 0x048
#define FLAG_POX_HIDE_SEAFOAM_B3F_BOULDER_6 0x049
#define FLAG_POX_HIDE_SEAFOAM_B4F_BOULDER_1 0x04A
#define FLAG_POX_HIDE_SEAFOAM_B4F_BOULDER_2 0x04B
#define FLAG_POX_FOUGHT_ARTICUNO 0x04C
#define FLAG_POX_HIDE_ARTICUNO 0x04D
#define FLAG_POX_HIDE_SEAFOAM_ISLANDS_1F_ICE_HEAL 0x04E
#define FLAG_POX_HIDE_SEAFOAM_ISLANDS_B1F_REVIVE 0x04F
#define FLAG_POX_HIDE_SEAFOAM_ISLANDS_B1F_WATER_STONE 0x0E9
#define FLAG_POX_HIDE_SEAFOAM_ISLANDS_B2F_BIG_PEARL 0x1AA
#define FLAG_POX_HIDE_SEAFOAM_ISLANDS_B4F_ULTRA_BALL 0x27E
#define FLAG_POX_ROUTE2_ETHER (POX_HIDDEN_ITEMS_BASE + 58)
#define FLAG_POX_ROUTE2_PARALYZE_HEAL (POX_HIDDEN_ITEMS_BASE + 59)
#define FLAG_POX_HIDDEN_V7_60             0x493
#define FLAG_POX_MANSION_1F_CARBOS        0x1DA
#define FLAG_POX_MANSION_1F_ESCAPE_ROPE   0x1DE
#define FLAG_POX_MANSION_1F_PROTEIN       0x1DF
#define FLAG_POX_MANSION_1F_MOON_STONE    0x494

// PU acquisitions and the Route 36 obstruction. Audited unused Emerald flags.
#define FLAG_POX_SUDOWOODO_CLEARED       0x1AB
#define FLAG_POX_MTMOON_MOON_STONE_1     0x1E0
#define FLAG_POX_MTMOON_MOON_STONE_2     0x1E1
#define FLAG_POX_DELIBIRD_RECEIVED       0x1E2
#define FLAG_POX_DELIBIRD_DELIVERED      0x1E3
#define FLAG_POX_CONTEST_PRIZE_PENDING   0x495
#define FLAG_POX_ROUTE24_NUGGET          0x496
#define FLAG_POX_HIDE_DEVON_3F_GUARD     0x497

// Supplemental Plastic Ox flags deliberately repurpose Emerald symbols marked
// unused. Hidden-item flags must additionally satisfy FLAG_HIDDEN_ITEMS_START.
// Keep supplemental allocations synchronized with audit_alpha.py.


// Mt. Moon: independent item flags, shared fossil removal flag.
#define FLAG_POX_MOON_HIDE_MT_MOON_1F_PARALYZE_HEAL 0x498
#define FLAG_POX_MOON_HIDE_MT_MOON_1F_TM09 0x499
#define FLAG_POX_MOON_HIDE_MT_MOON_1F_POTION 0x49A
#define FLAG_POX_MOON_HIDE_MT_MOON_1F_RARE_CANDY 0x49B
#define FLAG_POX_MOON_HIDE_MT_MOON_1F_ESCAPE_ROPE 0x49C
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM 0x49D
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM_2 0x49E
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM_3 0x49F
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM 0x468
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM_2 0x470
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM_3 0x472
#define FLAG_POX_MOON_HIDE_DOME_FOSSIL 0x479
#define FLAG_POX_MOON_HIDE_MT_MOON_B2F_STAR_PIECE 0x4E5
#define FLAG_POX_MOON_HIDE_MT_MOON_B2F_TM46 0x4E6
#define FLAG_POX_MOON_HIDE_MT_MOON_B2F_REVIVE 0x4E7
#define FLAG_POX_MOON_HIDE_MT_MOON_B2F_ANTIDOTE 0x4E8
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B2F_MOON_STONE 0x4E9
#define FLAG_POX_MOON_HIDDEN_ITEM_MT_MOON_B2F_ETHER 0x4EA



// Goldenrod item flags: unused persistent slots, below DAILY_FLAGS_START.
#define FLAG_POX_GOLDENROD_ITEM_00 0x900
#define FLAG_POX_GOLDENROD_ITEM_01 0x901
#define FLAG_POX_GOLDENROD_ITEM_02 0x902
#define FLAG_POX_GOLDENROD_ITEM_03 0x903
#define FLAG_POX_GOLDENROD_ITEM_04 0x904
#define FLAG_POX_GOLDENROD_ITEM_05 0x905
#define FLAG_POX_GOLDENROD_ITEM_06 0x906
#define FLAG_POX_GOLDENROD_ITEM_07 0x907
#define FLAG_POX_GOLDENROD_ITEM_08 0x908
#define FLAG_POX_GOLDENROD_ITEM_09 0x909
#define FLAG_POX_GOLDENROD_ITEM_10 0x90A
#define FLAG_POX_GOLDENROD_ITEM_11 0x90B
#define FLAG_POX_GOLDENROD_ITEM_12 0x90C
#define FLAG_POX_GOLDENROD_ITEM_13 0x90D
// End Goldenrod item flags.

// One-time gift from the Devon worker in Rustboro's dormitory.
#define FLAG_POX_RUSTBORO_CHOICE_BAND 0x90E

// Run 7: Underground haircut brothers. 0x911/0x912 are retired (kimono gate and
// Steel Tablet were never built; the stair at Tunnel (12,10) is deliberately open).
#define FLAG_POX_HIDE_HAIRCUT_OLDER   0x90F // set = older brother off duty (map ON_TRANSITION)
#define FLAG_POX_HIDE_HAIRCUT_YOUNGER 0x910 // set = younger brother off duty
#define FLAG_POX_BAD_HAIRCUT_KNOWN    0x913 // set = player has had one bad haircut
#define FLAG_POX_ROUTE36_SLEEPER_MOVED 0x914 // Route 36 eastern road: the sleeping hiker has left (was the Snorlax flag)
#define FLAG_POX_CONTEST_EVERSTONE_PENDING 0x915
#define FLAG_POX_CONTEST_SITRUS_PENDING    0x916
#define FLAG_POX_CONTEST_ORAN_PENDING      0x917

// One-time pickups in Burned Tower. These are unused persistent system slots.
#define FLAG_POX_BURNED_TOWER_FIRE_STONE   0x918
#define FLAG_POX_BURNED_TOWER_ETHER        0x919
#define FLAG_POX_BURNED_TOWER_ULTRA_BALL   0x91A
#define FLAG_POX_BURNED_TOWER_TM12         0x91B
#define FLAG_POX_RADIO_TOP_OPEN            0x91C // reserved: opens both 4F staircases later

#define FLAG_POX_HIDE_POKEMON_MANSION_1F_CARBOS (POX_EVENT_FLAGS_START + 8)
#define FLAG_POX_HIDE_POKEMON_MANSION_1F_ESCAPE_ROPE (POX_EVENT_FLAGS_START + 9)
#define FLAG_POX_HIDE_POKEMON_MANSION_1F_PROTEIN (POX_EVENT_FLAGS_START + 10)
#define FLAG_POX_HIDE_POKEMON_MANSION_2F_CALCIUM (POX_EVENT_FLAGS_START + 11)
#define FLAG_POX_HIDE_POKEMON_MANSION_2F_HP_UP (POX_EVENT_FLAGS_START + 12)
#define FLAG_POX_HIDE_POKEMON_MANSION_2F_ZINC (POX_EVENT_FLAGS_START + 13)
#define FLAG_POX_HIDE_POKEMON_MANSION_3F_IRON (POX_EVENT_FLAGS_START + 14)
#define FLAG_POX_HIDE_POKEMON_MANSION_3F_MAX_POTION (POX_EVENT_FLAGS_START + 15)
#define FLAG_POX_HIDE_POKEMON_MANSION_B1F_FULL_RESTORE (POX_EVENT_FLAGS_START + 16)
#define FLAG_POX_HIDE_POKEMON_MANSION_B1F_SECRET_KEY (POX_EVENT_FLAGS_START + 17)
#define FLAG_POX_HIDE_POKEMON_MANSION_B1F_TM14 (POX_EVENT_FLAGS_START + 18)
#define FLAG_POX_HIDE_POKEMON_MANSION_B1F_TM22 (POX_EVENT_FLAGS_START + 19)
#define FLAG_POX_INTRO_QUAKE_PENDING (POX_EVENT_FLAGS_START + 20) // Cleared after the new-game tremor.
#define FLAG_POX_LEAGUE_REWARD_0 (POX_EVENT_FLAGS_START + 21)
#define FLAG_POX_LEAGUE_REWARD_1 (POX_EVENT_FLAGS_START + 22)
#define FLAG_POX_LEAGUE_REWARD_2 (POX_EVENT_FLAGS_START + 23)
// Starter balls stay hidden after choosing a partner.
#define FLAG_POX_HIDE_TREECKO_BALL (POX_EVENT_FLAGS_START + 24)
#define FLAG_POX_HIDE_SQUIRTLE_BALL (POX_EVENT_FLAGS_START + 25)
#define FLAG_POX_HIDE_CYNDAQUIL_BALL (POX_EVENT_FLAGS_START + 26)
// Underground tournament: permanent rewards, legendary catches and research.
#define FLAG_POX_TOURNAMENT_REWARD_1 (POX_EVENT_FLAGS_START + 27)
#define FLAG_POX_TOURNAMENT_REWARD_2 (POX_EVENT_FLAGS_START + 28)
#define FLAG_POX_TOURNAMENT_REWARD_3 (POX_EVENT_FLAGS_START + 29)
#define FLAG_POX_TOURNAMENT_REWARD_4 (POX_EVENT_FLAGS_START + 30)
#define FLAG_POX_CAUGHT_RAIKOU (POX_EVENT_FLAGS_START + 31)
#define FLAG_POX_CAUGHT_REGIROCK (POX_EVENT_FLAGS_START + 32)
#define FLAG_POX_CAUGHT_REGICE (POX_EVENT_FLAGS_START + 33)
#define FLAG_POX_CAUGHT_REGISTEEL (POX_EVENT_FLAGS_START + 34)
#define FLAG_POX_GROUDON_RESEARCH (POX_EVENT_FLAGS_START + 35)

// Ecruteak Gym staff victories (trainer IDs 953-956). The 0x4A0 trainer-flag
// run is exactly full at ID 952 and the Sage block stays reserved for Sage
// trainers, so these four wins live in the appended POX event-flag bytes.
#define FLAG_POX_TRAINER_ECRUTEAK_KADO  (POX_EVENT_FLAGS_START + 36)
#define FLAG_POX_TRAINER_ECRUTEAK_YUI   (POX_EVENT_FLAGS_START + 37)
#define FLAG_POX_TRAINER_ECRUTEAK_GENZO (POX_EVENT_FLAGS_START + 38)
#define FLAG_POX_TRAINER_ECRUTEAK_RIN   (POX_EVENT_FLAGS_START + 39)
// Weather Institute, Project Equilibrium trial 1 (TRAINER_PLASTIC_OX_WEATHER_DEVON).
// Trial 2 is TRAINER_PLASTIC_OX_WEATHER's ordinary trainer flag; completion is
// FLAG_POX_STORY_WEATHER, set by the Director.
#define FLAG_POX_TRAINER_WEATHER_DEVON  (POX_EVENT_FLAGS_START + 40)
// National Park: the Safari Zone Warden got his Gold Teeth back (tournament
// round-one prize) and keeps the player on his Thursday contest guest list.
#define FLAG_POX_WARDEN_GUEST (POX_EVENT_FLAGS_START + 41)
// Ecruteak City House 2: the river dredger traded his RELICANTH (INGAME_TRADE_RELICANTH).
#define FLAG_POX_ECRUTEAK_RELICANTH_TRADE (POX_EVENT_FLAGS_START + 42)
// Professor starter rewards (src/plastic_ox_professor_starters.c): one flag
// per starter so the save records exactly which ones the player chose.
#define FLAG_POX_PROF_OAK_BULBASAUR  (POX_EVENT_FLAGS_START + 43)
#define FLAG_POX_PROF_OAK_CHARMANDER (POX_EVENT_FLAGS_START + 44)
#define FLAG_POX_PROF_OAK_SQUIRTLE   (POX_EVENT_FLAGS_START + 45)
#define FLAG_POX_PROF_ELM_CHIKORITA  (POX_EVENT_FLAGS_START + 46)
#define FLAG_POX_PROF_ELM_CYNDAQUIL  (POX_EVENT_FLAGS_START + 47)
#define FLAG_POX_PROF_ELM_TOTODILE   (POX_EVENT_FLAGS_START + 48)
#define FLAG_POX_PROF_BIRCH_TREECKO  (POX_EVENT_FLAGS_START + 49)
#define FLAG_POX_PROF_BIRCH_TORCHIC  (POX_EVENT_FLAGS_START + 50)
#define FLAG_POX_PROF_BIRCH_MUDKIP   (POX_EVENT_FLAGS_START + 51)
// Cerulean Cave summit: RED (TRAINER_PLASTIC_OX_RED, ID 958) was defeated.
// Also hides RED and MEWTWO on MtSilver_SummitDay_hns afterwards.
#define FLAG_POX_TRAINER_RED (POX_EVENT_FLAGS_START + 52)
// Cerulean Cave summit: MEWTWO caught in its post-RED reward battle (any ball
// succeeds). Hides MEWTWO on MtSilver_SummitDay_hns.
#define FLAG_POX_CAUGHT_MEWTWO (POX_EVENT_FLAGS_START + 53)
// Cerulean Cave summit: RED was beaten and is gone until the player wins the
// League again (cleared by PoxLeague_Hall on every Hall of Fame entry). Hides RED.
#define FLAG_POX_RED_RESTING (POX_EVENT_FLAGS_START + 54)
// Route 119 Wingull house: the Fly Key item ball was picked up.
#define FLAG_POX_HIDE_ROUTE119_FLY_KEY (POX_EVENT_FLAGS_START + 55)
// Fly map: visited flags for towns without a usable Emerald FLAG_VISITED_*
// (FLAG_WORLD_MAP_* are FRLG-only and 0 in this build). They reuse the
// visited flags of Hoenn towns that are not part of the v7 region, which keeps
// the POX event-flag range free. Set by PoxFlyMap_MarkVisited on entering.
#define FLAG_POX_VISITED_PALLET      FLAG_VISITED_DEWFORD_TOWN
#define FLAG_POX_VISITED_CHERRYGROVE FLAG_VISITED_LAVARIDGE_TOWN
#define FLAG_POX_VISITED_GOLDENROD   FLAG_VISITED_FALLARBOR_TOWN
#define FLAG_POX_VISITED_ECRUTEAK    FLAG_VISITED_VERDANTURF_TOWN
#define FLAG_POX_VISITED_LAVENDER    FLAG_VISITED_PACIFIDLOG_TOWN
#define FLAG_POX_VISITED_CINNABAR    FLAG_VISITED_PETALBURG_CITY
#define FLAG_POX_VISITED_SAFFRON     FLAG_VISITED_LILYCOVE_CITY
#define FLAG_POX_VISITED_BLACKTHORN  FLAG_VISITED_SOOTOPOLIS_CITY
#define FLAG_POX_VISITED_INDIGO      FLAG_VISITED_EVER_GRANDE_CITY
// Tin Tower roof: Moltres caught after its sage (TRAINER_PLASTIC_OX_MOLTRES_SAGE).
#define FLAG_POX_CAUGHT_MOLTRES (POX_EVENT_FLAGS_START + 56)
// National Park: Thursday (Warden) contest won with 4 badges; KANGASKHAN awaits at the gate.
// Set on every such win and cleared when the Warden hands one over (repeatable).
#define FLAG_POX_CONTEST_KANGASKHAN_PENDING (POX_EXT_FLAGS_START + 11)
// Meteor Falls B1F 2R: JIRACHI caught after its sage (TRAINER_PLASTIC_OX_JIRACHI_SAGE).
// Hides JIRACHI.
#define FLAG_POX_CAUGHT_JIRACHI (POX_EXT_FLAGS_START + 12)
// Ilex Forest shrine: Celebi caught after its sage (TRAINER_PLASTIC_OX_CELEBI_SAGE, needs ITEM_GS_BALL).
// Hides Celebi.
#define FLAG_POX_CAUGHT_CELEBI (POX_EXT_FLAGS_START + 13)
// Goldenrod Radio Tower 5F: ZAPDOS caught after its sage (TRAINER_PLASTIC_OX_ZAPDOS_SAGE).
// Hides ZAPDOS.
#define FLAG_POX_CAUGHT_ZAPDOS (POX_EXT_FLAGS_START + 14)
// Burned Tower B1F: SUICUNE caught after MORTY (TRAINER_PLASTIC_OX_SUICUNE_SAGE); MORTY returns to his gym.
#define FLAG_POX_CAUGHT_SUICUNE (POX_EXT_FLAGS_START + 15)
// Burned Tower B1F: MORTY rang the CLEAR BELL and SUICUNE came back (shows SUICUNE until caught).
#define FLAG_POX_RANG_CLEAR_BELL (POX_EXT_FLAGS_START + 16)
// Ilex Forest shrine: the GS BALL was handed to the Celebi sage (Celebi shows until caught).
#define FLAG_POX_CELEBI_GS_BALL_GIVEN (POX_EXT_FLAGS_START + 17)

// Names for the legendary sages' own trainer-win flags, TRAINER_FLAG(id) =
// POX_SAGE_TRAINER_FLAGS_START + id - 938. Not new IDs: the battle sets them.
// A beaten sage leaves their post (map-object hide flag) and stands in the
// Ecruteak sage office; five of the first nine open the Tin Tower door.
#define FLAG_POX_BEAT_ENTEI_SAGE     (POX_SAGE_TRAINER_FLAGS_START + 0)  // TRAINER_PLASTIC_OX_ENTEI_SAGE 938
#define FLAG_POX_BEAT_ARTICUNO_SAGE  (POX_SAGE_TRAINER_FLAGS_START + 1)  // 939
#define FLAG_POX_BEAT_RAIKOU_SAGE    (POX_SAGE_TRAINER_FLAGS_START + 11) // 949
#define FLAG_POX_BEAT_REGIROCK_SAGE  (POX_SAGE_TRAINER_FLAGS_START + 12) // 950
#define FLAG_POX_BEAT_REGICE_SAGE    (POX_SAGE_TRAINER_FLAGS_START + 13) // 951
#define FLAG_POX_BEAT_REGISTEEL_SAGE (POX_SAGE_TRAINER_FLAGS_START + 14) // 952
#define FLAG_POX_BEAT_MOLTRES_SAGE   (POX_SAGE_TRAINER_FLAGS_START + 21) // 959
#define FLAG_POX_BEAT_JIRACHI_SAGE   (POX_SAGE_TRAINER_FLAGS_START + 24) // 962
#define FLAG_POX_BEAT_CELEBI_SAGE    (POX_SAGE_TRAINER_FLAGS_START + 25) // 963
#define FLAG_POX_BEAT_ZAPDOS_SAGE    (POX_SAGE_TRAINER_FLAGS_START + 26) // 964

// Route 36: the Ruins of Alph researcher has walked into the gatehouse (he
// lets the player through once FLAG_POX_RUINS_DIG_OPEN is set). Hides him on the route.
#define FLAG_POX_HIDE_RUINS_RESEARCHER (POX_EXT_FLAGS_START + 23)
// Cinnabar Lab: after BLAINE's badge the fossil scientist sent the dig records
// to the Ruins of Alph. Opens the Route 36 gate.
#define FLAG_POX_RUINS_DIG_OPEN (POX_EXT_FLAGS_START + 41)

// Post-game Dragon's Den (plastic_ox/alpha/import_dragons_den.py).
// Cavern shrine plaza: RAYQUAZA caught.
#define FLAG_POX_CAUGHT_RAYQUAZA (POX_EXT_FLAGS_START + 18)
// Cavern shrine plaza: RAYQUAZA's arrival scene has played.
#define FLAG_POX_DEN_RAYQUAZA_ARRIVED (POX_EXT_FLAGS_START + 19)
// Cavern item balls.
#define FLAG_POX_HIDE_DRAGONS_DEN_PP_MAX (POX_EXT_FLAGS_START + 20)
#define FLAG_POX_HIDE_DRAGONS_DEN_MAX_POTION (POX_EXT_FLAGS_START + 21)
#define FLAG_POX_HIDE_DRAGONS_DEN_DRAGON_FANG (POX_EXT_FLAGS_START + 22)
// End Dragon's Den flags.

// Dark Cave North Side (Blackthorn half): item balls and hidden items.
#define FLAG_POX_DARKCAVE_NORTH_BLACKGLASSES (POX_EXT_FLAGS_START + 36)
#define FLAG_POX_DARKCAVE_NORTH_STARPIECE (POX_EXT_FLAGS_START + 37)
#define FLAG_POX_DARKCAVE_NORTH_BIGMUSHROOM (POX_EXT_FLAGS_START + 38)
#define FLAG_POX_DARKCAVE_NORTH_REVIVE (POX_EXT_FLAGS_START + 39)

// Pokémon League: set from the entry save until the run ends. Locks the field
// Bag, Save, and party Switch/Item while the challenge is live.
#define FLAG_POX_LEAGUE_CHALLENGE (POX_EXT_FLAGS_START + 40)

// Lavender / Pokemon Tower (plastic_ox/alpha/lavender.py).
// Pokemon Tower 7F: FUJI walked home after the three grunts.
#define FLAG_POX_FUJI_RESCUED (POX_EXT_FLAGS_START + 0)
// FUJI's house: hides FUJI until he is rescued (set on transition).
#define FLAG_POX_HIDE_HOUSE_FUJI (POX_EXT_FLAGS_START + 1)
// Pokemon Tower 7F: third Rocket grunt beaten.
#define FLAG_POX_HIDE_LAVENDER_GRUNT_3 (POX_EXT_FLAGS_START + 2)
// Pokemon Tower item balls.
#define FLAG_POX_HIDE_TOWER_3F_ESCAPE_ROPE (POX_EXT_FLAGS_START + 3)
#define FLAG_POX_HIDE_TOWER_4F_ELIXIR (POX_EXT_FLAGS_START + 4)
#define FLAG_POX_HIDE_TOWER_4F_AWAKENING (POX_EXT_FLAGS_START + 5)
#define FLAG_POX_HIDE_TOWER_4F_GREAT_BALL (POX_EXT_FLAGS_START + 6)
#define FLAG_POX_HIDE_TOWER_5F_NUGGET (POX_EXT_FLAGS_START + 7)
#define FLAG_POX_HIDE_TOWER_5F_CLEANSE_TAG (POX_EXT_FLAGS_START + 8)
#define FLAG_POX_HIDE_TOWER_6F_RARE_CANDY (POX_EXT_FLAGS_START + 9)
#define FLAG_POX_HIDE_TOWER_6F_X_ACCURACY (POX_EXT_FLAGS_START + 10)
// End Lavender flags.

// Saffron: Fighting Dojo and Silph Co. (plastic_ox/alpha/saffron.py).
// Fighting Dojo: took HITMONLEE or HITMONCHAN (hides both prize balls).
#define FLAG_POX_DOJO_PRIZE (POX_EXT_FLAGS_START + 24)
// Silph Co. 11F: the PRESIDENT's MASTER BALL was handed over.
#define FLAG_POX_SILPH_MASTER_BALL (POX_EXT_FLAGS_START + 25)
// Silph Co. 11F: hides the PRESIDENT and SECRETARY until Silph is resolved (set on transition).
#define FLAG_POX_HIDE_SILPH_STAFF (POX_EXT_FLAGS_START + 26)
// End Saffron flags.

// Battle Frontier (plastic_ox/alpha/frontier.py).
// OAK gave the FRONTIER INVITE; opens Lavender's south harbor and the Frontier gangway.
#define FLAG_POX_FRONTIER_INVITE (POX_EXT_FLAGS_START + 27)
// MOM has sent the new Champion to OAK's lab (Pallet arrival or a talk at home).
#define FLAG_POX_FRONTIER_MOM_TOLD (POX_EXT_FLAGS_START + 28)
// Frontier: first seven-win LC round.
#define FLAG_POX_FRONTIER_CLEARED_LC (POX_EXT_FLAGS_START + 29)
// Frontier: first seven-win PU round.
#define FLAG_POX_FRONTIER_CLEARED_PU (POX_EXT_FLAGS_START + 30)
// Frontier: first seven-win NU round.
#define FLAG_POX_FRONTIER_CLEARED_NU (POX_EXT_FLAGS_START + 31)
// Frontier: first seven-win RU round.
#define FLAG_POX_FRONTIER_CLEARED_RU (POX_EXT_FLAGS_START + 32)
// Frontier: first seven-win UU round.
#define FLAG_POX_FRONTIER_CLEARED_UU (POX_EXT_FLAGS_START + 33)
// Frontier: first seven-win OU round.
#define FLAG_POX_FRONTIER_CLEARED_OU (POX_EXT_FLAGS_START + 34)
// Frontier: first seven-win UBERS round.
#define FLAG_POX_FRONTIER_CLEARED_UBERS (POX_EXT_FLAGS_START + 35)
// End Battle Frontier flags.

#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H
