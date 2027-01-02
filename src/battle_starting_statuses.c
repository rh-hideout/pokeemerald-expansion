#include "global.h"
#include "assertf.h"
#include "battle_starting_statuses.h"
#include "battle.h"
#include "battle_util.h"
#include "battle_controllers.h"
#include "battle_setup.h"
#include "battle_main.h"
#include "battle_scripts.h"
#include "battle_anim.h"
#include "pokemon.h"
#include "item.h"
#include "util.h"
#include "text.h"
#include "sound.h"
#include "task.h"
#include "event_data.h"
#include "link.h"
#include "malloc.h"
#include "field_weather.h"

#define TAILWIND_TURNS ((B_TAILWIND_TURNS >= GEN_5) ? 4 : 3)

static bool32 SetStartingWeatherStatus(enum BattleWeather weather, bool32 isPermanent);
static bool32 SetStartingFieldTerrain(enum BattleTerrain terrain, u8 *timer, u16 time);
static bool32 SetStartingFieldStatus(u32 flag, u32 message, u32 anim, u8 *timer, u16 time);
static bool32 SetStartingSideStatus(u32 flag, enum BattleSide side, u32 message, u32 anim, u16 *timer, u16 time);
static bool32 SetStartingHazardStatus(enum Hazards hazard, u32 targetSide, u8 layers, enum StartingStatusStringID messageId);
static u32 GetFirstBattlerOnSide(enum BattleSide side);

bool32 TryFieldEffects(enum FieldEffectCases caseId)
{
    bool32 effect = FALSE;

    if (HasAnyBattleFlags(BATTLE_TYPE_SAFARI))
        return FALSE;

    switch (caseId)
    {
    case FIELD_EFFECT_TRAINER_STATUSES:  // starting field/side/etc statuses with a variable
        if (gStartingStatuses.electricTerrain || gStartingStatuses.electricTerrainTemporary)
        {
            effect = SetStartingFieldTerrain(
                            B_TERRAIN_ELECTRIC,
                            &gFieldTimers.terrainTimer,
                            gStartingStatuses.electricTerrain ? 0 : 5
                        );
            gStartingStatuses.electricTerrainTemporary = gStartingStatuses.electricTerrain = FALSE;
            return effect;
        }
        else if (gStartingStatuses.mistyTerrain || gStartingStatuses.mistyTerrainTemporary)
        {
            effect = SetStartingFieldTerrain(
                            B_TERRAIN_MISTY,
                            &gFieldTimers.terrainTimer,
                            gStartingStatuses.mistyTerrain ? 0 : 5
                        );
            gStartingStatuses.mistyTerrainTemporary = gStartingStatuses.mistyTerrain = FALSE;
            return effect;
        }
        else if (gStartingStatuses.grassyTerrain || gStartingStatuses.grassyTerrainTemporary)
        {
            effect = SetStartingFieldTerrain(
                            B_TERRAIN_GRASSY,
                            &gFieldTimers.terrainTimer,
                            gStartingStatuses.grassyTerrain ? 0 : 5
                        );
            gStartingStatuses.grassyTerrainTemporary = gStartingStatuses.grassyTerrain = FALSE;
            return effect;
        }
        else if (gStartingStatuses.psychicTerrain || gStartingStatuses.psychicTerrainTemporary)
        {
            effect = SetStartingFieldTerrain(
                            B_TERRAIN_PSYCHIC,
                            &gFieldTimers.terrainTimer,
                            gStartingStatuses.psychicTerrain ? 0 : 5
                        );
            gStartingStatuses.psychicTerrainTemporary = gStartingStatuses.psychicTerrain = FALSE;
            return effect;
        }
        else if (gStartingStatuses.trickRoom || gStartingStatuses.trickRoomTemporary)
        {
            effect = SetStartingFieldStatus(
                            STATUS_FIELD_TRICK_ROOM,
                            B_MSG_SET_TRICK_ROOM,
                            B_ANIM_TRICK_ROOM,
                            &gFieldTimers.trickRoomTimer, gStartingStatuses.trickRoom ? 0 : 5
                        );
            gStartingStatuses.trickRoomTemporary = gStartingStatuses.trickRoom = FALSE;
            return effect;
        }
        else if (gStartingStatuses.magicRoom || gStartingStatuses.magicRoomTemporary)
        {
            effect = SetStartingFieldStatus(
                            STATUS_FIELD_MAGIC_ROOM,
                            B_MSG_SET_MAGIC_ROOM,
                            B_ANIM_MAGIC_ROOM,
                            &gFieldTimers.magicRoomTimer,
                            gStartingStatuses.magicRoom ? 0 : 5
                        );
            gStartingStatuses.magicRoomTemporary = gStartingStatuses.magicRoom = FALSE;
            return effect;
        }
        else if (gStartingStatuses.wonderRoom || gStartingStatuses.wonderRoomTemporary)
        {
            effect = SetStartingFieldStatus(
                            STATUS_FIELD_WONDER_ROOM,
                            B_MSG_SET_WONDER_ROOM,
                            B_ANIM_WONDER_ROOM,
                            &gFieldTimers.wonderRoomTimer,
                            gStartingStatuses.wonderRoom ? 0 : 5
                        );
            gStartingStatuses.wonderRoomTemporary = gStartingStatuses.wonderRoom = FALSE;
            return effect;
        }
        else if (gStartingStatuses.mudSport || gStartingStatuses.mudSportTemporary)
        {
            effect = SetStartingFieldStatus(
                            STATUS_FIELD_MUDSPORT,
                            B_MSG_SET_MUD_SPORT,
                            B_ANIM_MUD_SPORT,
                            &gFieldTimers.mudSportTimer,
                            gStartingStatuses.mudSport ? 0 : 5
                        );
            gStartingStatuses.mudSportTemporary = gStartingStatuses.mudSport = FALSE;
            return effect;
        }
        else if (gStartingStatuses.waterSport || gStartingStatuses.waterSportTemporary)
        {
            effect = SetStartingFieldStatus(
                            STATUS_FIELD_WATERSPORT,
                            B_MSG_SET_WATER_SPORT,
                            B_ANIM_WATER_SPORT,
                            &gFieldTimers.waterSportTimer,
                            gStartingStatuses.waterSport ? 0 : 5
                        );
            gStartingStatuses.waterSportTemporary = gStartingStatuses.waterSport = FALSE;
            return effect;
        }
        else if (gStartingStatuses.gravity || gStartingStatuses.gravityTemporary)
        {
            effect = SetStartingFieldStatus(
                            STATUS_FIELD_GRAVITY,
                            B_MSG_SET_GRAVITY,
                            B_ANIM_GRAVITY,
                            &gFieldTimers.gravityTimer,
                            gStartingStatuses.gravity ? 0 : 5
                        );
            gStartingStatuses.gravityTemporary = gStartingStatuses.gravity = FALSE;
            return effect;
        }
        else if (gStartingStatuses.fairyLock || gStartingStatuses.fairyLockTemporary)
        {
            effect = SetStartingFieldStatus(
                            STATUS_FIELD_FAIRY_LOCK,
                            B_MSG_SET_FAIRY_LOCK,
                            B_ANIM_FAIRY_LOCK,
                            &gFieldTimers.fairyLockTimer,
                            gStartingStatuses.fairyLock ? 0 : 2
                        );
            gStartingStatuses.fairyLockTemporary = gStartingStatuses.fairyLock = FALSE;
            return effect;
        }
        else if (gStartingStatuses.tailwindPlayer || gStartingStatuses.tailwindPlayerTemporary)
        {
            gCurrentMove = MOVE_TAILWIND;
            effect = SetStartingSideStatus(
                            SIDE_STATUS_TAILWIND,
                            B_SIDE_PLAYER,
                            B_MSG_SET_TAILWIND,
                            B_ANIM_TAILWIND,
                            &gSideTimers[B_SIDE_PLAYER].tailwindTimer,
                            gStartingStatuses.tailwindPlayer ? 0 : TAILWIND_TURNS
                        );
            gStartingStatuses.tailwindPlayerTemporary = gStartingStatuses.tailwindPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.tailwindOpponent || gStartingStatuses.tailwindOpponentTemporary)
        {
            gCurrentMove = MOVE_TAILWIND;
            effect = SetStartingSideStatus(
                            SIDE_STATUS_TAILWIND,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_TAILWIND,
                            B_ANIM_TAILWIND,
                            &gSideTimers[B_SIDE_OPPONENT].tailwindTimer,
                            gStartingStatuses.tailwindOpponent ? 0 : TAILWIND_TURNS
                        );
            gStartingStatuses.tailwindOpponentTemporary = gStartingStatuses.tailwindOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.rainbowPlayer || gStartingStatuses.rainbowPlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_RAINBOW,
                            B_SIDE_PLAYER,
                            B_MSG_SET_RAINBOW,
                            B_ANIM_RAINBOW,
                            &gSideTimers[B_SIDE_PLAYER].rainbowTimer,
                            gStartingStatuses.rainbowPlayer ? 0 : 4
                        );
            gStartingStatuses.rainbowPlayerTemporary = gStartingStatuses.rainbowPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.rainbowOpponent || gStartingStatuses.rainbowOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_RAINBOW,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_RAINBOW,
                            B_ANIM_RAINBOW,
                            &gSideTimers[B_SIDE_OPPONENT].rainbowTimer,
                            gStartingStatuses.rainbowOpponent ? 0 : 4
                        );
            gStartingStatuses.rainbowOpponentTemporary = gStartingStatuses.rainbowOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.seaOfFirePlayer || gStartingStatuses.seaOfFirePlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_SEA_OF_FIRE,
                            B_SIDE_PLAYER,
                            B_MSG_SET_SEA_OF_FIRE,
                            B_ANIM_SEA_OF_FIRE,
                            &gSideTimers[B_SIDE_PLAYER].seaOfFireTimer,
                            gStartingStatuses.seaOfFirePlayer ? 0 : 4
                        );
            gStartingStatuses.seaOfFirePlayerTemporary = gStartingStatuses.seaOfFirePlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.seaOfFireOpponent || gStartingStatuses.seaOfFireOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_SEA_OF_FIRE,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_SEA_OF_FIRE,
                            B_ANIM_SEA_OF_FIRE,
                            &gSideTimers[B_SIDE_OPPONENT].seaOfFireTimer,
                            gStartingStatuses.seaOfFireOpponent ? 0 : 4
                        );
            gStartingStatuses.seaOfFireOpponentTemporary = gStartingStatuses.seaOfFireOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.swampPlayer || gStartingStatuses.swampPlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_SWAMP,
                            B_SIDE_PLAYER,
                            B_MSG_SET_SWAMP,
                            B_ANIM_SWAMP,
                            &gSideTimers[B_SIDE_PLAYER].swampTimer,
                            gStartingStatuses.swampPlayer ? 0 : 4
                        );
            gStartingStatuses.swampPlayerTemporary = gStartingStatuses.swampPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.swampOpponent || gStartingStatuses.swampOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_SWAMP,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_SWAMP,
                            B_ANIM_SWAMP,
                            &gSideTimers[B_SIDE_OPPONENT].swampTimer,
                            gStartingStatuses.swampOpponent ? 0 : 4
                        );
            gStartingStatuses.swampOpponentTemporary = gStartingStatuses.swampOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.mistPlayer || gStartingStatuses.mistPlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_MIST,
                            B_SIDE_PLAYER,
                            B_MSG_SET_MIST_SIDE,
                            B_ANIM_MIST,
                            &gSideTimers[B_SIDE_PLAYER].mistTimer,
                            gStartingStatuses.mistPlayer ? 0 : 5
                        );
            gStartingStatuses.mistPlayerTemporary = gStartingStatuses.mistPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.mistOpponent || gStartingStatuses.mistOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_MIST,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_MIST_SIDE,
                            B_ANIM_MIST,
                            &gSideTimers[B_SIDE_OPPONENT].mistTimer,
                            gStartingStatuses.mistOpponent ? 0 : 5
                        );
            gStartingStatuses.mistOpponentTemporary = gStartingStatuses.mistOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.safeguardPlayer || gStartingStatuses.safeguardPlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_SAFEGUARD,
                            B_SIDE_PLAYER,
                            B_MSG_SET_SAFEGUARD,
                            B_ANIM_SAFEGUARD,
                            &gSideTimers[B_SIDE_PLAYER].safeguardTimer,
                            gStartingStatuses.safeguardPlayer ? 0 : 5
                        );
            gStartingStatuses.safeguardPlayerTemporary = gStartingStatuses.safeguardPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.safeguardOpponent || gStartingStatuses.safeguardOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_SAFEGUARD,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_SAFEGUARD,
                            B_ANIM_SAFEGUARD,
                            &gSideTimers[B_SIDE_OPPONENT].safeguardTimer,
                            gStartingStatuses.safeguardOpponent ? 0 : 5
                        );
            gStartingStatuses.safeguardOpponentTemporary = gStartingStatuses.safeguardOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.reflectPlayer || gStartingStatuses.reflectPlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_REFLECT,
                            B_SIDE_PLAYER,
                            B_MSG_SET_REFLECT,
                            B_ANIM_REFLECT,
                            &gSideTimers[B_SIDE_PLAYER].reflectTimer,
                            gStartingStatuses.reflectPlayer ? 0 : 5
                        );
            gStartingStatuses.reflectPlayerTemporary = gStartingStatuses.reflectPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.reflectOpponent || gStartingStatuses.reflectOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_REFLECT,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_REFLECT,
                            B_ANIM_REFLECT,
                            &gSideTimers[B_SIDE_OPPONENT].reflectTimer,
                            gStartingStatuses.reflectOpponent ? 0 : 5
                        );
            gStartingStatuses.reflectOpponentTemporary = gStartingStatuses.reflectOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.lightScreenPlayer || gStartingStatuses.lightScreenPlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_LIGHTSCREEN,
                            B_SIDE_PLAYER,
                            B_MSG_SET_LIGHT_SCREEN,
                            B_ANIM_LIGHT_SCREEN,
                            &gSideTimers[B_SIDE_PLAYER].lightscreenTimer,
                            gStartingStatuses.lightScreenPlayer ? 0 : 5
                        );
            gStartingStatuses.lightScreenPlayerTemporary = gStartingStatuses.lightScreenPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.lightScreenOpponent || gStartingStatuses.lightScreenOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_LIGHTSCREEN,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_LIGHT_SCREEN,
                            B_ANIM_LIGHT_SCREEN,
                            &gSideTimers[B_SIDE_OPPONENT].lightscreenTimer,
                            gStartingStatuses.lightScreenOpponent ? 0 : 5
                        );
            gStartingStatuses.lightScreenOpponentTemporary = gStartingStatuses.lightScreenOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.auroraVeilPlayer || gStartingStatuses.auroraVeilPlayerTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_AURORA_VEIL,
                            B_SIDE_PLAYER,
                            B_MSG_SET_AURORA_VEIL,
                            B_ANIM_AURORA_VEIL,
                            &gSideTimers[B_SIDE_PLAYER].auroraVeilTimer,
                            gStartingStatuses.auroraVeilPlayer ? 0 : 5
                        );
            gStartingStatuses.auroraVeilPlayerTemporary = gStartingStatuses.auroraVeilPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.auroraVeilOpponent || gStartingStatuses.auroraVeilOpponentTemporary)
        {
            effect = SetStartingSideStatus(
                            SIDE_STATUS_AURORA_VEIL,
                            B_SIDE_OPPONENT,
                            B_MSG_SET_AURORA_VEIL,
                            B_ANIM_AURORA_VEIL,
                            &gSideTimers[B_SIDE_OPPONENT].auroraVeilTimer,
                            gStartingStatuses.auroraVeilOpponent ? 0 : 5
                        );
            gStartingStatuses.auroraVeilOpponentTemporary = gStartingStatuses.auroraVeilOpponent = FALSE;
            return effect;
        }
        // Hazards - Spikes
        else if (gStartingStatuses.spikesPlayerL1)
        {
            effect = SetStartingHazardStatus(HAZARDS_SPIKES, B_SIDE_PLAYER, 1, B_MSG_SET_SPIKES);
            gStartingStatuses.spikesPlayerL1 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.spikesPlayerL2)
        {
            effect = SetStartingHazardStatus(HAZARDS_SPIKES, B_SIDE_PLAYER, 2, B_MSG_SET_SPIKES);
            gStartingStatuses.spikesPlayerL2 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.spikesPlayerL3)
        {
            effect = SetStartingHazardStatus(HAZARDS_SPIKES, B_SIDE_PLAYER, 3, B_MSG_SET_SPIKES);
            gStartingStatuses.spikesPlayerL3 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.spikesOpponentL1)
        {
            effect = SetStartingHazardStatus(HAZARDS_SPIKES, B_SIDE_OPPONENT, 1, B_MSG_SET_SPIKES);
            gStartingStatuses.spikesOpponentL1 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.spikesOpponentL2)
        {
            effect = SetStartingHazardStatus(HAZARDS_SPIKES, B_SIDE_OPPONENT, 2, B_MSG_SET_SPIKES);
            gStartingStatuses.spikesOpponentL2 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.spikesOpponentL3)
        {
            effect = SetStartingHazardStatus(HAZARDS_SPIKES, B_SIDE_OPPONENT, 3, B_MSG_SET_SPIKES);
            gStartingStatuses.spikesOpponentL3 = FALSE;
            return effect;
        }
        // Hazards - Toxic Spikes
        else if (gStartingStatuses.toxicSpikesPlayerL1)
        {
            effect = SetStartingHazardStatus(HAZARDS_TOXIC_SPIKES, B_SIDE_PLAYER, 1, B_MSG_SET_POISON_SPIKES);
            gStartingStatuses.toxicSpikesPlayerL1 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.toxicSpikesPlayerL2)
        {
            effect = SetStartingHazardStatus(HAZARDS_TOXIC_SPIKES, B_SIDE_PLAYER, 2, B_MSG_SET_POISON_SPIKES);
            gStartingStatuses.toxicSpikesPlayerL2 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.toxicSpikesOpponentL1)
        {
            effect = SetStartingHazardStatus(HAZARDS_TOXIC_SPIKES, B_SIDE_OPPONENT, 1, B_MSG_SET_POISON_SPIKES);
            gStartingStatuses.toxicSpikesOpponentL1 = FALSE;
            return effect;
        }
        else if (gStartingStatuses.toxicSpikesOpponentL2)
        {
            effect = SetStartingHazardStatus(HAZARDS_TOXIC_SPIKES, B_SIDE_OPPONENT, 2, B_MSG_SET_POISON_SPIKES);
            gStartingStatuses.toxicSpikesOpponentL2 = FALSE;
            return effect;
        }
        // Hazards - Sticky Web
        else if (gStartingStatuses.stickyWebPlayer)
        {
            effect = SetStartingHazardStatus(HAZARDS_STICKY_WEB, B_SIDE_PLAYER, 1, B_MSG_SET_STICKY_WEB);
            gStartingStatuses.stickyWebPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.stickyWebOpponent)
        {
            effect = SetStartingHazardStatus(HAZARDS_STICKY_WEB, B_SIDE_OPPONENT, 1, B_MSG_SET_STICKY_WEB);
            gStartingStatuses.stickyWebOpponent = FALSE;
            return effect;
        }
        // Hazards - Stealth Rock
        else if (gStartingStatuses.stealthRockPlayer)
        {
            effect = SetStartingHazardStatus(HAZARDS_STEALTH_ROCK, B_SIDE_PLAYER, 1, B_MSG_SET_STEALTH_ROCK);
            gStartingStatuses.stealthRockPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.stealthRockOpponent)
        {
            effect = SetStartingHazardStatus(HAZARDS_STEALTH_ROCK, B_SIDE_OPPONENT, 1, B_MSG_SET_STEALTH_ROCK);
            gStartingStatuses.stealthRockOpponent = FALSE;
            return effect;
        }
        // Hazards - Steelsurge
        else if (gStartingStatuses.sharpSteelPlayer)
        {
            effect = SetStartingHazardStatus(HAZARDS_STEELSURGE, B_SIDE_PLAYER, 1, B_MSG_SET_SHARP_STEEL);
            gStartingStatuses.sharpSteelPlayer = FALSE;
            return effect;
        }
        else if (gStartingStatuses.sharpSteelOpponent)
        {
            effect = SetStartingHazardStatus(HAZARDS_STEELSURGE, B_SIDE_OPPONENT, 1, B_MSG_SET_SHARP_STEEL);
            gStartingStatuses.sharpSteelOpponent = FALSE;
            return effect;
        }
        else if (gStartingStatuses.weatherSun || gStartingStatuses.weatherSunTemporary)
        {
            effect = SetStartingWeatherStatus(BATTLE_WEATHER_SUN, gStartingStatuses.weatherSun);
            gStartingStatuses.weatherSun = gStartingStatuses.weatherSunTemporary = FALSE;
            return effect;
        }
        else if (gStartingStatuses.weatherRain || gStartingStatuses.weatherRainTemporary)
        {
            effect = SetStartingWeatherStatus(BATTLE_WEATHER_RAIN, gStartingStatuses.weatherRain);
            gStartingStatuses.weatherRain = gStartingStatuses.weatherRainTemporary = FALSE;
            return effect;
        }
        else if (gStartingStatuses.weatherSandstorm || gStartingStatuses.weatherSandstormTemporary)
        {
            effect = SetStartingWeatherStatus(BATTLE_WEATHER_SANDSTORM, gStartingStatuses.weatherSandstorm);
            gStartingStatuses.weatherSandstorm = gStartingStatuses.weatherSandstormTemporary = FALSE;
            return effect;
        }
        else if (gStartingStatuses.weatherHail || gStartingStatuses.weatherHailTemporary)
        {
            effect = SetStartingWeatherStatus(BATTLE_WEATHER_HAIL, gStartingStatuses.weatherHail);
            gStartingStatuses.weatherHail = gStartingStatuses.weatherHailTemporary = FALSE;
            return effect;
        }
        else if (gStartingStatuses.weatherSnow || gStartingStatuses.weatherSnowTemporary)
        {
            effect = SetStartingWeatherStatus(BATTLE_WEATHER_SNOW, gStartingStatuses.weatherSnow);
            gStartingStatuses.weatherSnow = gStartingStatuses.weatherSnowTemporary = FALSE;
            return effect;
        }
        else if (gStartingStatuses.weatherFog || gStartingStatuses.weatherFogTemporary)
        {
            effect = SetStartingWeatherStatus(BATTLE_WEATHER_FOG, gStartingStatuses.weatherFog);
            gStartingStatuses.weatherFog = gStartingStatuses.weatherFogTemporary = FALSE;
            return effect;
        }
        break;
    case FIELD_EFFECT_OVERWORLD_TERRAIN:   // terrain starting from overworld weather
        if (B_THUNDERSTORM_TERRAIN == TRUE
         && gFieldTimers.terrain != B_TERRAIN_ELECTRIC
         && GetCurrentWeather() == WEATHER_RAIN_THUNDERSTORM)
        {
            // overworld weather started rain, so just do electric terrain anim
            gFieldTimers.terrain = B_TERRAIN_ELECTRIC;
            gFieldTimers.terrainTimer = 0;
            gBattleCommunication[MULTISTRING_CHOOSER] = B_MSG_TERRAIN_SET_ELECTRIC;
            BattleScriptPushCursorAndCallback(BattleScript_OverworldTerrain);
            effect = TRUE;
        }
        else if (B_OVERWORLD_FOG >= GEN_8
              && (GetCurrentWeather() == WEATHER_FOG_HORIZONTAL || GetCurrentWeather() == WEATHER_FOG_DIAGONAL)
              && gFieldTimers.terrain != B_TERRAIN_MISTY)
        {
            gFieldTimers.terrain = B_TERRAIN_MISTY;
            gFieldTimers.terrainTimer = 0;
            gBattleCommunication[MULTISTRING_CHOOSER] = B_MSG_TERRAIN_SET_MISTY;
            BattleScriptPushCursorAndCallback(BattleScript_OverworldTerrain);
            effect = TRUE;
        }
        break;
    case FIELD_EFFECT_OVERWORLD_WEATHER:
        if (!HasAnyBattleFlags(BATTLE_TYPE_RECORDED))
        {
            switch (GetCurrentWeather())
            {
            case WEATHER_RAIN:
            case WEATHER_RAIN_THUNDERSTORM:
            case WEATHER_DOWNPOUR:
                if (!(gBattleWeather & B_WEATHER_RAIN))
                {
                    gBattleWeather = B_WEATHER_RAIN_NORMAL;
                    gBattleScripting.animArg1 = B_ANIM_RAIN_CONTINUES;
                    effect = TRUE;
                }
                break;
            case WEATHER_SANDSTORM:
                if (!(gBattleWeather & B_WEATHER_SANDSTORM))
                {
                    gBattleWeather = B_WEATHER_SANDSTORM;
                    gBattleScripting.animArg1 = B_ANIM_SANDSTORM_CONTINUES;
                    effect = TRUE;
                }
                break;
            case WEATHER_DROUGHT:
                if (!(gBattleWeather & B_WEATHER_SUN))
                {
                    gBattleWeather = B_WEATHER_SUN_NORMAL;
                    gBattleScripting.animArg1 = B_ANIM_SUN_CONTINUES;
                    effect = TRUE;
                }
                break;
            case WEATHER_SNOW:
                if (!(gBattleWeather & B_WEATHER_ICY_ANY))
                {
                    if (B_OVERWORLD_SNOW >= GEN_9)
                    {
                        gBattleWeather = B_WEATHER_SNOW;
                        gBattleScripting.animArg1 = B_ANIM_SNOW_CONTINUES;
                    }
                    else
                    {
                        gBattleWeather = B_WEATHER_HAIL;
                        gBattleScripting.animArg1 = B_ANIM_HAIL_CONTINUES;
                    }
                    effect = TRUE;
                }
                break;
            case WEATHER_FOG_DIAGONAL:
            case WEATHER_FOG_HORIZONTAL:
                if (B_OVERWORLD_FOG == GEN_4 && !(gBattleWeather & B_WEATHER_FOG))
                {
                    gBattleWeather = B_WEATHER_FOG;
                    gBattleScripting.animArg1 = B_ANIM_FOG_CONTINUES;
                    effect = TRUE;
                }
                break;
            }
        }
        if (effect)
        {
            if (GetConfig(B_OVERWORLD_WEATHER_OVERRIDE) >= GEN_9)
                gBattleStruct->overworldWeatherPresent = TRUE;
            gBattleCommunication[MULTISTRING_CHOOSER] = GetCurrentWeather();
            BattleScriptPushCursorAndCallback(BattleScript_OverworldWeatherStarts);
        }
        break;
    }

    return effect;
}

static bool32 SetStartingWeatherStatus(enum BattleWeather weather, bool32 isPermanent)
{
    if (gBattleWeather & gBattleWeatherInfo[weather].flag)
        return FALSE;

    gBattleWeather = gBattleWeatherInfo[weather].flag;
    gBattleCommunication[MULTISTRING_CHOOSER] = gBattleWeatherInfo[weather].moveStartMessage;
    gBattleScripting.animArg1 = gBattleWeatherInfo[weather].animation;
    if (GetConfig(B_OVERWORLD_WEATHER_OVERRIDE) >= GEN_9)
        gBattleStruct->overworldWeatherPresent = TRUE;

    if (isPermanent)
        gBattleStruct->weatherDuration = 0;
    else
        gBattleStruct->weatherDuration = 5;

    BattleScriptPushCursorAndCallback(BattleScript_OverworldSSWeatherStarts);
    return TRUE;
}

static bool32 SetStartingFieldTerrain(enum BattleTerrain terrain, u8 *timer, u16 time)
{
    if (gFieldTimers.terrain != terrain)
    {
        gBattleCommunication[MULTISTRING_CHOOSER] = gBattleTerrainInfo[terrain].startMessage;
        gFieldTimers.terrain = terrain;
        gBattleScripting.animArg1 = 0;
        *timer = time;
        BattleScriptPushCursorAndCallback(BattleScript_OverworldTerrain);
        return TRUE;
    }

    return FALSE;
}

static bool32 SetStartingFieldStatus(u32 flag, u32 message, u32 anim, u8 *timer, u16 time)
{
    if (!(gFieldStatuses & flag))
    {
        gBattleCommunication[MULTISTRING_CHOOSER] = message;
        gFieldStatuses |= flag;
        gBattleScripting.animArg1 = anim;
        *timer = time;

        BattleScriptPushCursorAndCallback(BattleScript_OverworldStatusStarts);

        return TRUE;
    }

    return FALSE;
}

static bool32 SetStartingSideStatus(u32 flag, enum BattleSide side, u32 message, u32 anim, u16 *timer, u16 time)
{
    if (!(gSideStatuses[side] & flag))
    {
        gEffectBattler = gBattlerAttacker = gBattlerTarget = (enum BattlerId)side;
        gBattleCommunication[MULTISTRING_CHOOSER] = message;
        gSideStatuses[side] |= flag;
        gBattleScripting.animArg1 = anim;
        *timer = time;
        BattleScriptPushCursorAndCallback(BattleScript_OverworldStatusStarts);

        return TRUE;
    }

    return FALSE;
}

static bool32 SetStartingHazardStatus(enum Hazards hazard, u32 targetSide, u8 layers, enum StartingStatusStringID messageId)
{
    bool32 effect = FALSE;
    u32 setterSide = (targetSide == B_SIDE_PLAYER) ? B_SIDE_OPPONENT : B_SIDE_PLAYER;

    switch (hazard)
    {
    case HAZARDS_SPIKES:
        if (layers != 0)
        {
            if (!IsHazardOnSide(targetSide, HAZARDS_SPIKES)) // Add only once to the queue
                PushHazardTypeToQueue(targetSide, HAZARDS_SPIKES);
            gSideTimers[targetSide].spikesAmount = layers;
            effect = TRUE;
        }
        break;
    case HAZARDS_TOXIC_SPIKES:
        if (layers != 0)
        {
            if (!IsHazardOnSide(targetSide, HAZARDS_TOXIC_SPIKES))
                PushHazardTypeToQueue(targetSide, HAZARDS_TOXIC_SPIKES);
            gSideTimers[targetSide].toxicSpikesAmount = layers;
            effect = TRUE;
        }
        break;
    case HAZARDS_STICKY_WEB:
        if (!IsHazardOnSide(targetSide, HAZARDS_STICKY_WEB))
        {
            PushHazardTypeToQueue(targetSide, HAZARDS_STICKY_WEB);
            gSideTimers[targetSide].stickyWebBattlerId = 0xFF;
            gSideTimers[targetSide].stickyWebBattlerSide = setterSide;
            effect = TRUE;
        }
        break;
    case HAZARDS_STEALTH_ROCK:
        if (!IsHazardOnSide(targetSide, HAZARDS_STEALTH_ROCK))
        {
            PushHazardTypeToQueue(targetSide, HAZARDS_STEALTH_ROCK);
            effect = TRUE;
        }
        break;
    case HAZARDS_STEELSURGE:
        if (!IsHazardOnSide(targetSide, HAZARDS_STEELSURGE))
        {
            PushHazardTypeToQueue(targetSide, HAZARDS_STEELSURGE);
            effect = TRUE;
        }
        break;
    case HAZARDS_NONE:
    case HAZARDS_MAX_COUNT:
        break;
    }

    if (effect)
    {
        gBattlerAttacker = GetFirstBattlerOnSide(setterSide);
        gBattleScripting.battler = gBattlerAttacker;
        gBattlerTarget = GetFirstBattlerOnSide(targetSide);
        gBattleCommunication[MULTISTRING_CHOOSER] = messageId;
        BattleScriptPushCursorAndCallback(BattleScript_OverworldHazard);
    }

    return effect;
}

static u32 GetFirstBattlerOnSide(enum BattleSide side)
{
    for (enum BattlerId battler = 0; battler < gBattlersCount; battler++)
    {
        if (GetBattlerSide(battler) == side && !IsBattlerAlive(battler))
            return battler;
    }

    return GetBattlerAtPosition(side == B_SIDE_PLAYER ? B_POSITION_PLAYER_LEFT : B_POSITION_OPPONENT_LEFT);
}

#define UNPACK_STARTING_STATUS_TO_EWRAM(_enum, _fieldName, ...) case _enum: gStartingStatuses._fieldName = TRUE; break;

void SetStartingStatus(enum StartingStatus status)
{
    switch (status)
    {
    STARTING_STATUS_DEFINITIONS(UNPACK_STARTING_STATUS_TO_EWRAM);
    }
}

#define UNPACK_STARTING_STATUS_RESET(_enum, _fieldName, ...) gStartingStatuses._fieldName = FALSE;

void ResetStartingStatuses(void)
{
    STARTING_STATUS_DEFINITIONS(UNPACK_STARTING_STATUS_RESET);
}

#define UNPACK_STARTING_STATUS_TO_BATTLE(_enum, _fieldName, ...) gStartingStatuses._fieldName = (statusesOpponentA._fieldName || statusesOpponentB._fieldName || gStartingStatuses._fieldName);

void InitializeStartingStatus()
{
    struct StartingStatuses statusesOpponentA = {0};
    struct StartingStatuses statusesOpponentB = {0};

    // Try to set a status to start the battle with
    if (IsTrainerBattle() && !IsSpecialTrainer(TRAINER_BATTLE_PARAM.opponentA))
    {
        statusesOpponentA = GetTrainerStartingStatusFromId(TRAINER_BATTLE_PARAM.opponentA);
        if (TRAINER_BATTLE_PARAM.opponentB != TRAINER_NONE && TRAINER_BATTLE_PARAM.opponentB != 0xFFFF)
        {
            statusesOpponentB = GetTrainerStartingStatusFromId(TRAINER_BATTLE_PARAM.opponentB);
        }
    }
    STARTING_STATUS_DEFINITIONS(UNPACK_STARTING_STATUS_TO_BATTLE);
}
