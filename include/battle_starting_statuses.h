#ifndef GUARD_BATTLE_STARTING_STATUSES_H
#define GUARD_BATTLE_STARTING_STATUSES_H

#include "constants/battle_util.h"

//  Enum,                                             fieldName,                     Type, max value
#define STARTING_STATUS_DEFINITIONS(F) \
    /* Terrains */                                                                                                                             \
    F(STARTING_STATUS_ELECTRIC_TERRAIN,               electricTerrain,               (u32, 1)) /* Electric Terrain (Permanent) */              \
    F(STARTING_STATUS_ELECTRIC_TERRAIN_TEMPORARY,     electricTerrainTemporary,      (u32, 1)) /* Electric Terrain Temporary (5 turns) */      \
    F(STARTING_STATUS_MISTY_TERRAIN,                  mistyTerrain,                  (u32, 1)) /* Misty Terrain (Permanent) */                 \
    F(STARTING_STATUS_MISTY_TERRAIN_TEMPORARY,        mistyTerrainTemporary,         (u32, 1)) /* Misty Terrain Temporary (5 turns) */         \
    F(STARTING_STATUS_GRASSY_TERRAIN,                 grassyTerrain,                 (u32, 1)) /* Grassy Terrain (Permanent) */                \
    F(STARTING_STATUS_GRASSY_TERRAIN_TEMPORARY,       grassyTerrainTemporary,        (u32, 1)) /* Grassy Terrain Temporary (5 turns) */        \
    F(STARTING_STATUS_PSYCHIC_TERRAIN,                psychicTerrain,                (u32, 1)) /* Psychic Terrain (Permanent) */               \
    F(STARTING_STATUS_PSYCHIC_TERRAIN_TEMPORARY,      psychicTerrainTemporary,       (u32, 1)) /* Psychic Terrain Temporary (5 turns) */       \
    /* Rooms */                                                                                                                                \
    F(STARTING_STATUS_TRICK_ROOM,                     trickRoom,                     (u32, 1)) /* Trick Room (Permanent) */                    \
    F(STARTING_STATUS_TRICK_ROOM_TEMPORARY,           trickRoomTemporary,            (u32, 1)) /* Trick Room Temporary (5 turns) */            \
    F(STARTING_STATUS_MAGIC_ROOM,                     magicRoom,                     (u32, 1)) /* Magic Room (Permanent) */                    \
    F(STARTING_STATUS_MAGIC_ROOM_TEMPORARY,           magicRoomTemporary,            (u32, 1)) /* Magic Room Temporary (5 turns) */            \
    F(STARTING_STATUS_WONDER_ROOM,                    wonderRoom,                    (u32, 1)) /* Wonder Room (Permanent) */                   \
    F(STARTING_STATUS_WONDER_ROOM_TEMPORARY,          wonderRoomTemporary,           (u32, 1)) /* Wonder Room Temporary (5 turns) */           \
    /* Tailwind */                                                                                                                             \
    F(STARTING_STATUS_TAILWIND_PLAYER,                tailwindPlayer,                (u32, 1)) /* Tailwind Player (Permanent) */               \
    F(STARTING_STATUS_TAILWIND_PLAYER_TEMPORARY,      tailwindPlayerTemporary,       (u32, 1)) /* Tailwind Player Temporary (4/3 turns) */     \
    F(STARTING_STATUS_TAILWIND_OPPONENT,              tailwindOpponent,              (u32, 1)) /* Tailwind Opponent (Permanent) */             \
    F(STARTING_STATUS_TAILWIND_OPPONENT_TEMPORARY,    tailwindOpponentTemporary,     (u32, 1)) /* Tailwind Opponent Temporary (4/3 turns) */   \
    /* Mud Sport */                                                                                                                            \
    F(STARTING_STATUS_MUD_SPORT,                      mudSport,                      (u32, 1)) /* Mud Sport (Permanent) */                     \
    F(STARTING_STATUS_MUD_SPORT_TEMPORARY,            mudSportTemporary,             (u32, 1)) /* Mud Sport Temporary (5 turns) */             \
    /* Water Sport */                                                                                                                          \
    F(STARTING_STATUS_WATER_SPORT,                    waterSport,                    (u32, 1)) /* Water Sport (Permanent) */                   \
    F(STARTING_STATUS_WATER_SPORT_TEMPORARY,          waterSportTemporary,           (u32, 1)) /* Water Sport Temporary (5 turns) */           \
    /* Gravity */                                                                                                                              \
    F(STARTING_STATUS_GRAVITY,                        gravity,                       (u32, 1)) /* Gravity (Permanent) */                       \
    F(STARTING_STATUS_GRAVITY_TEMPORARY,              gravityTemporary,              (u32, 1)) /* Gravity Temporary (5 turns) */               \
    /* Fairy Lock */                                                                                                                           \
    F(STARTING_STATUS_FAIRY_LOCK,                     fairyLock,                     (u32, 1)) /* Fairy Lock (Permanent) */                    \
    F(STARTING_STATUS_FAIRY_LOCK_TEMPORARY,           fairyLockTemporary,            (u32, 1)) /* Fairy Lock Temporary (2 turns) */            \
    /* Mist */                                                                                                                                 \
    F(STARTING_STATUS_MIST_PLAYER,                    mistPlayer,                    (u32, 1)) /* Mist Player (Permanent) */                   \
    F(STARTING_STATUS_MIST_PLAYER_TEMPORARY,          mistPlayerTemporary,           (u32, 1)) /* Mist Player Temporary (5 turns) */           \
    F(STARTING_STATUS_MIST_OPPONENT,                  mistOpponent,                  (u32, 1)) /* Mist Opponent (Permanent) */                 \
    F(STARTING_STATUS_MIST_OPPONENT_TEMPORARY,        mistOpponentTemporary,         (u32, 1)) /* Mist Opponent Temporary (5 turns) */         \
    /* Safeguard */                                                                                                                            \
    F(STARTING_STATUS_SAFEGUARD_PLAYER,               safeguardPlayer,               (u32, 1)) /* Safeguard Player (Permanent) */              \
    F(STARTING_STATUS_SAFEGUARD_PLAYER_TEMPORARY,     safeguardPlayerTemporary,      (u32, 1)) /* Safeguard Player Temporary (5 turns) */      \
    F(STARTING_STATUS_SAFEGUARD_OPPONENT,             safeguardOpponent,             (u32, 1)) /* Safeguard Opponent (Permanent) */            \
    F(STARTING_STATUS_SAFEGUARD_OPPONENT_TEMPORARY,   safeguardOpponentTemporary,    (u32, 1)) /* Safeguard Opponent Temporary (5 turns) */    \
    /* Reflect */                                                                                                                              \
    F(STARTING_STATUS_REFLECT_PLAYER,                 reflectPlayer,                 (u32, 1)) /* Reflect Player (Permanent) */                \
    F(STARTING_STATUS_REFLECT_PLAYER_TEMPORARY,       reflectPlayerTemporary,        (u32, 1)) /* Reflect Player Temporary (5 turns) */        \
    F(STARTING_STATUS_REFLECT_OPPONENT,               reflectOpponent,               (u32, 1)) /* Reflect Opponent (Permanent) */              \
    F(STARTING_STATUS_REFLECT_OPPONENT_TEMPORARY,     reflectOpponentTemporary,      (u32, 1)) /* Reflect Opponent Temporary (5 turns) */      \
    /* Light Screen */                                                                                                                         \
    F(STARTING_STATUS_LIGHT_SCREEN_PLAYER,            lightScreenPlayer,             (u32, 1)) /* Light Screen Player (Permanent) */           \
    F(STARTING_STATUS_LIGHT_SCREEN_PLAYER_TEMPORARY,  lightScreenPlayerTemporary,    (u32, 1)) /* Light Screen Player Temporary (5 turns) */   \
    F(STARTING_STATUS_LIGHT_SCREEN_OPPONENT,          lightScreenOpponent,           (u32, 1)) /* Light Screen Opponent (Permanent) */         \
    F(STARTING_STATUS_LIGHT_SCREEN_OPPONENT_TEMPORARY, lightScreenOpponentTemporary, (u32, 1)) /* Light Screen Opponent Temporary (5 turns) */ \
    /* Aurora Veil */                                                                                                                          \
    F(STARTING_STATUS_AURORA_VEIL_PLAYER,             auroraVeilPlayer,              (u32, 1)) /* Aurora Veil Player (Permanent) */            \
    F(STARTING_STATUS_AURORA_VEIL_PLAYER_TEMPORARY,   auroraVeilPlayerTemporary,     (u32, 1)) /* Aurora Veil Player Temporary (5 turns) */    \
    F(STARTING_STATUS_AURORA_VEIL_OPPONENT,           auroraVeilOpponent,            (u32, 1)) /* Aurora Veil Opponent (Permanent) */          \
    F(STARTING_STATUS_AURORA_VEIL_OPPONENT_TEMPORARY, auroraVeilOpponentTemporary,   (u32, 1)) /* Aurora Veil Opponent Temporary (5 turns) */  \
    /* Pledge */                                                                                                                               \
    F(STARTING_STATUS_RAINBOW_PLAYER,                 rainbowPlayer,                 (u32, 1)) /* Rainbow Player (Permanent) */                \
    F(STARTING_STATUS_RAINBOW_PLAYER_TEMPORARY,       rainbowPlayerTemporary,        (u32, 1)) /* Rainbow Player Temporary (4 turns) */        \
    F(STARTING_STATUS_RAINBOW_OPPONENT,               rainbowOpponent,               (u32, 1)) /* Rainbow Opponent (Permanent) */              \
    F(STARTING_STATUS_RAINBOW_OPPONENT_TEMPORARY,     rainbowOpponentTemporary,      (u32, 1)) /* Rainbow Opponent Temporary (4 turns) */      \
    F(STARTING_STATUS_SEA_OF_FIRE_PLAYER,             seaOfFirePlayer,               (u32, 1)) /* Sea Of Fire Player (Permanent) */            \
    F(STARTING_STATUS_SEA_OF_FIRE_PLAYER_TEMPORARY,   seaOfFirePlayerTemporary,      (u32, 1)) /* Sea Of Fire Player Temporary (4 turns) */    \
    F(STARTING_STATUS_SEA_OF_FIRE_OPPONENT,           seaOfFireOpponent,             (u32, 1)) /* Sea Of Fire Opponent (Permanent) */          \
    F(STARTING_STATUS_SEA_OF_FIRE_OPPONENT_TEMPORARY, seaOfFireOpponentTemporary,    (u32, 1)) /* Sea Of Fire Opponent Temporary (4 turns) */  \
    F(STARTING_STATUS_SWAMP_PLAYER,                   swampPlayer,                   (u32, 1)) /* Swamp Player (Permanent) */                  \
    F(STARTING_STATUS_SWAMP_PLAYER_TEMPORARY,         swampPlayerTemporary,          (u32, 1)) /* Swamp Player Temporary (4 turns) */          \
    F(STARTING_STATUS_SWAMP_OPPONENT,                 swampOpponent,                 (u32, 1)) /* Swamp Opponent (Permanent) */                \
    F(STARTING_STATUS_SWAMP_OPPONENT_TEMPORARY,       swampOpponentTemporary,        (u32, 1)) /* Swamp Opponent Temporary (4 turns) */        \
    /* Hazards */                                                                                                                              \
    F(STARTING_STATUS_SPIKES_PLAYER_L1,               spikesPlayerL1,                (u32, 1)) /* Spikes Player Layer 1 */                     \
    F(STARTING_STATUS_SPIKES_PLAYER_L2,               spikesPlayerL2,                (u32, 1)) /* Spikes Player Layer 2 */                     \
    F(STARTING_STATUS_SPIKES_PLAYER_L3,               spikesPlayerL3,                (u32, 1)) /* Spikes Player Layer 3 */                     \
    F(STARTING_STATUS_SPIKES_OPPONENT_L1,             spikesOpponentL1,              (u32, 1)) /* Spikes Opponent Layer 1 */                   \
    F(STARTING_STATUS_SPIKES_OPPONENT_L2,             spikesOpponentL2,              (u32, 1)) /* Spikes Opponent Layer 2 */                   \
    F(STARTING_STATUS_SPIKES_OPPONENT_L3,             spikesOpponentL3,              (u32, 1)) /* Spikes Opponent Layer 3 */                   \
    F(STARTING_STATUS_TOXIC_SPIKES_PLAYER_L1,         toxicSpikesPlayerL1,           (u32, 1)) /* Toxic Spikes Player Layer 1 */               \
    F(STARTING_STATUS_TOXIC_SPIKES_PLAYER_L2,         toxicSpikesPlayerL2,           (u32, 1)) /* Toxic Spikes Player Layer 2 */               \
    F(STARTING_STATUS_TOXIC_SPIKES_OPPONENT_L1,       toxicSpikesOpponentL1,         (u32, 1)) /* Toxic Spikes Opponent Layer 1 */             \
    F(STARTING_STATUS_TOXIC_SPIKES_OPPONENT_L2,       toxicSpikesOpponentL2,         (u32, 1)) /* Toxic Spikes Opponent Layer 2 */             \
    F(STARTING_STATUS_STICKY_WEB_PLAYER,              stickyWebPlayer,               (u32, 1)) /* Sticky Web Player */                         \
    F(STARTING_STATUS_STICKY_WEB_OPPONENT,            stickyWebOpponent,             (u32, 1)) /* Sticky Web Opponent */                       \
    F(STARTING_STATUS_STEALTH_ROCK_PLAYER,            stealthRockPlayer,             (u32, 1)) /* Stealth Rock Player */                       \
    F(STARTING_STATUS_STEALTH_ROCK_OPPONENT,          stealthRockOpponent,           (u32, 1)) /* Stealth Rock Opponent */                     \
    F(STARTING_STATUS_SHARP_STEEL_PLAYER,             sharpSteelPlayer,              (u32, 1)) /* Sharp Steel Player */                        \
    F(STARTING_STATUS_SHARP_STEEL_OPPONENT,           sharpSteelOpponent,            (u32, 1)) /* Sharp Steel Opponent */                      \
    /* Weathers */                                                                                                                             \
    F(STARTING_STATUS_WEATHER_SUN,                    weatherSun,                    (u32, 1)) /* Permanent Sun */                             \
    F(STARTING_STATUS_WEATHER_SUN_TEMPORARY,          weatherSunTemporary,           (u32, 1)) /* Temporary Sun */                             \
    F(STARTING_STATUS_WEATHER_RAIN,                   weatherRain,                   (u32, 1)) /* Permanent Rain */                            \
    F(STARTING_STATUS_WEATHER_RAIN_TEMPORARY,         weatherRainTemporary,          (u32, 1)) /* Temporary Rain */                            \
    F(STARTING_STATUS_WEATHER_SANDSTORM,              weatherSandstorm,              (u32, 1)) /* Permanent Sandstorm */                       \
    F(STARTING_STATUS_WEATHER_SANDSTORM_TEMPORARY,    weatherSandstormTemporary,     (u32, 1)) /* Temporary Sandstorm */                       \
    F(STARTING_STATUS_WEATHER_HAIL,                   weatherHail,                   (u32, 1)) /* Permanent Hail */                            \
    F(STARTING_STATUS_WEATHER_HAIL_TEMPORARY,         weatherHailTemporary,          (u32, 1)) /* Temporary Hail */                            \
    F(STARTING_STATUS_WEATHER_SNOW,                   weatherSnow,                   (u32, 1)) /* Permanent Snow */                            \
    F(STARTING_STATUS_WEATHER_SNOW_TEMPORARY,         weatherSnowTemporary,          (u32, 1)) /* Temporary Snow */                            \
    F(STARTING_STATUS_WEATHER_FOG,                    weatherFog,                    (u32, 1)) /* Permanent Fog */                             \
    F(STARTING_STATUS_WEATHER_FOG_TEMPORARY,          weatherFogTemporary,           (u32, 1)) /* Temporary Fog */                             \

#define UNPACK_STARTING_STATUS_ENUMS(_enum, ...) _enum,

// Constants for SetStartingStatus
enum StartingStatus
{
    STARTING_STATUS_DEFINITIONS(UNPACK_STARTING_STATUS_ENUMS)
};

#define UNPACK_STARTING_STATUSES_STRUCT(_enum, _fieldName, _typeMaxValue, ...) INVOKE_WITH_(UNPACK_STARTING_STATUSES_STRUCT_, _fieldName, UNPACK_B(_typeMaxValue));
#define UNPACK_STARTING_STATUSES_STRUCT_(_fieldName, _type, ...) _type FIRST(__VA_OPT__(_fieldName:BIT_SIZE(FIRST(__VA_ARGS__)),) _fieldName)

struct StartingStatuses
{
    STARTING_STATUS_DEFINITIONS(UNPACK_STARTING_STATUSES_STRUCT)
    // Expands to:
    // u32 electricTerrain:1;
    // u32 mistyTerrain:1;
    // u32 grassyTerrain:1;
    // u32 psychicTerrain:1;
    // u32 trickRoom:1;
    // u32 magicRoom:1;
    // u32 wonderRoom:1;
    // u32 tailwindPlayer:1;
    // u32 tailwindOpponent:1;
    // u32 rainbowPlayer:1;
    // u32 rainbowOpponent:1;
    // u32 seaOfFirePlayer:1;
    // u32 seaOfFireOpponent:1;
    // u32 swampPlayer:1;
    // u32 swampOpponent:1;
    // etc...
};

bool32 TryFieldEffects(enum FieldEffectCases caseId);
void SetStartingStatus(enum StartingStatus status);
void ResetStartingStatuses(void);
void InitializeStartingStatus();

#endif // GUARD_BATTLE_STARTING_STATUSES_H

