#include "global.h"
#include "event_data.h"
#include "fieldmap.h"
#include "nuzlocke.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "constants/region_map_sections.h"

static bool8 sNuzlockeCatchable;

static const u16 sNuzlockeEncounterVars[] =
{
    VAR_NUZLOCKE_ENCOUNTERS_1,
    VAR_NUZLOCKE_ENCOUNTERS_2,
    VAR_NUZLOCKE_ENCOUNTERS_3,
    VAR_NUZLOCKE_ENCOUNTERS_4,
    VAR_NUZLOCKE_ENCOUNTERS_5,
    VAR_NUZLOCKE_ENCOUNTERS_6,
    VAR_NUZLOCKE_ENCOUNTERS_7,
    VAR_NUZLOCKE_ENCOUNTERS_8,
    VAR_NUZLOCKE_ENCOUNTERS_9,
    VAR_NUZLOCKE_ENCOUNTERS_10,
    VAR_NUZLOCKE_ENCOUNTERS_11,
    VAR_NUZLOCKE_ENCOUNTERS_12,
    VAR_NUZLOCKE_ENCOUNTERS_13,
    VAR_NUZLOCKE_ENCOUNTERS_14,
};

STATIC_ASSERT(ARRAY_COUNT(sNuzlockeEncounterVars) * 16 >= MAPSEC_COUNT, NuzlockeLocationVarsTooSmall);

bool8 IsNuzlockeActive(void)
{
    return FlagGet(FLAG_NUZLOCKE);
}

bool8 IsNuzlockeCatchable(void)
{
    return sNuzlockeCatchable;
}

static u16 GetNuzlockeLocationId(u16 location)
{
    switch (location)
    {
    case MAPSEC_UNDERWATER_124:
        return MAPSEC_ROUTE_124;
    case MAPSEC_UNDERWATER_126:
        return MAPSEC_ROUTE_126;
    case MAPSEC_UNDERWATER_127:
        return MAPSEC_ROUTE_127;
    case MAPSEC_UNDERWATER_128:
        return MAPSEC_ROUTE_128;
    case MAPSEC_UNDERWATER_SOOTOPOLIS:
        return MAPSEC_SOOTOPOLIS_CITY;
    case MAPSEC_UNDERWATER_SEAFLOOR_CAVERN:
        return MAPSEC_SEAFLOOR_CAVERN;
    case MAPSEC_UNDERWATER_SEALED_CHAMBER:
        return MAPSEC_SEALED_CHAMBER;
    case MAPSEC_UNDERWATER_MARINE_CAVE:
        return MAPSEC_MARINE_CAVE;
    case MAPSEC_UNDERWATER_105:
        return MAPSEC_ROUTE_105;
    case MAPSEC_UNDERWATER_125:
        return MAPSEC_ROUTE_125;
    case MAPSEC_UNDERWATER_129:
        return MAPSEC_ROUTE_129;
    case MAPSEC_METEOR_FALLS2:
        return MAPSEC_METEOR_FALLS;
    case MAPSEC_FIERY_PATH2:
        return MAPSEC_FIERY_PATH;
    case MAPSEC_JAGGED_PASS2:
        return MAPSEC_JAGGED_PASS;
    default:
        return location;
    }
}

bool8 IsNuzlockeLocationUsed(u16 location)
{
    u16 locationId;
    u16 varIndex;
    u16 bitMask;

    if (!IsNuzlockeActive())
        return FALSE;

    locationId = GetNuzlockeLocationId(location);
    if (locationId >= MAPSEC_NONE)
        return FALSE;

    varIndex = locationId / 16;
    bitMask = 1 << (locationId % 16);
    return (VarGet(sNuzlockeEncounterVars[varIndex]) & bitMask) != 0;
}

static void MarkNuzlockeLocationUsed(u16 location)
{
    u16 locationId = GetNuzlockeLocationId(location);
    u16 varIndex;
    u16 bitMask;

    if (locationId >= MAPSEC_NONE)
        return;

    varIndex = locationId / 16;
    bitMask = 1 << (locationId % 16);
    VarSet(sNuzlockeEncounterVars[varIndex], VarGet(sNuzlockeEncounterVars[varIndex]) | bitMask);
}

static bool8 PlayerOwnsSpecies(u16 species)
{
    u8 i, box, boxPos;

    if (species == SPECIES_NONE)
        return FALSE;

    species = GET_BASE_SPECIES_ID(species);
    for (i = 0; i < gPlayerPartyCount; i++)
    {
        u16 partySpecies = GetMonData(&gPlayerParty[i], MON_DATA_SPECIES);
        if (partySpecies != SPECIES_NONE && GET_BASE_SPECIES_ID(partySpecies) == species)
            return TRUE;
    }

    for (box = 0; box < TOTAL_BOXES_COUNT; box++)
    {
        for (boxPos = 0; boxPos < IN_BOX_COUNT; boxPos++)
        {
            u16 boxSpecies = GetBoxMonData(GetBoxedMonPtr(box, boxPos), MON_DATA_SPECIES);
            if (boxSpecies != SPECIES_NONE && GET_BASE_SPECIES_ID(boxSpecies) == species)
                return TRUE;
        }
    }

    return FALSE;
}

void NuzlockePrepareWildEncounter(u16 species)
{
    u16 location = gMapHeader.regionMapSectionId;

    sNuzlockeCatchable = FALSE;
    if (!IsNuzlockeActive() || location >= MAPSEC_NONE)
        return;

    if (IsNuzlockeLocationUsed(location) || PlayerOwnsSpecies(species))
        return;

    MarkNuzlockeLocationUsed(location);
    sNuzlockeCatchable = TRUE;
}

void NuzlockeResetEncounter(void)
{
    sNuzlockeCatchable = FALSE;
}

static bool8 IsPlayerPartyMon(struct Pokemon *mon)
{
    u8 i;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        if (mon == &gPlayerParty[i])
            return TRUE;
    }

    return FALSE;
}

void NuzlockeMarkMonDead(struct Pokemon *mon)
{
    bool8 isDead = TRUE;
    u8 i;

    if (!IsNuzlockeActive() || !IsPlayerPartyMon(mon)
     || GetMonData(mon, MON_DATA_SPECIES) == SPECIES_NONE)
        return;

    SetMonData(mon, MON_DATA_DEAD, &isDead);

    for (i = 0; i < PARTY_SIZE; i++)
    {
        u16 species = GetMonData(&gPlayerParty[i], MON_DATA_SPECIES);
        u32 hp = GetMonData(&gPlayerParty[i], MON_DATA_HP);

        if (species != SPECIES_NONE
         && !GetMonData(&gPlayerParty[i], MON_DATA_IS_EGG)
         && hp != 0)
            return;
    }

    FlagClear(FLAG_NUZLOCKE);
}

void NuzlockeHandleFaint(struct Pokemon *mon)
{
    if (GetMonData(mon, MON_DATA_HP) == 0)
        NuzlockeMarkMonDead(mon);
}
