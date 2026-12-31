#ifndef GUARD_FIELD_MOVE_H
#define GUARD_FIELD_MOVE_H

#include "global.h"
#include "item.h"
#include "party_menu.h"
#include "pokemon.h"
#include "constants/field_move.h"
#include "constants/items.h"

struct FieldMoveUnlock
{
   bool32 (*isUnlockedFunc)(enum FieldMove);
   const u8 *lockedMessage;
};

enum FieldMoveUnlockType
{
    CANT_UNLOCK,
    ALWAYS_UNLOCKED,
    BADGE_UNLOCK,
    FIELD_MOVE_UNLOCK_COUNT
};

struct FieldMoveInfo
{
    bool32 (*fieldMoveFunc)(void);
    enum FieldMoveUnlockType unlockType:3;
    enum Move moveID:11;
    u32 partyMsgID:7;
    u32 arg:8;
    u32 hideIfLocked:1;
    u32 padding:3;
};

extern const struct FieldMoveInfo gFieldMoveInfo[];
extern const struct FieldMoveUnlock gFieldMoveUnlocks[];

static inline bool32 SetUpFieldMove(enum FieldMove fieldMove)
{
    return gFieldMoveInfo[fieldMove].fieldMoveFunc();
}

static inline bool32 IsFieldMoveUnlocked(enum FieldMove fieldMove)
{
    return gFieldMoveUnlocks[gFieldMoveInfo[fieldMove].unlockType].isUnlockedFunc(fieldMove);
}

static inline const u8 *FieldMove_GetLockedMessage(enum FieldMove fieldMove)
{
    return gFieldMoveUnlocks[gFieldMoveInfo[fieldMove].unlockType].lockedMessage;
}

static inline enum Move FieldMove_GetMoveId(enum FieldMove fieldMove)
{
    return gFieldMoveInfo[fieldMove].moveID;
}

static inline u32 FieldMove_GetPartyMsgID(enum FieldMove fieldMove)
{
    return gFieldMoveInfo[fieldMove].partyMsgID;
}

static inline bool32 FieldMove_IsVisible(enum FieldMove fieldMove)
{
    return !gFieldMoveInfo[fieldMove].hideIfLocked || IsFieldMoveUnlocked(fieldMove);
}

static inline bool32 CanMonUseFieldMove(struct Pokemon *mon, enum FieldMove fieldMove)
{
    static const enum Item sFieldMoveHMItems[] =
    {
        [FIELD_MOVE_CUT]        = ITEM_HM01,
        [FIELD_MOVE_FLASH]      = ITEM_HM05,
        [FIELD_MOVE_ROCK_SMASH] = ITEM_HM06,
        [FIELD_MOVE_STRENGTH]   = ITEM_HM04,
        [FIELD_MOVE_SURF]       = ITEM_HM03,
        [FIELD_MOVE_FLY]        = ITEM_HM02,
        [FIELD_MOVE_DIVE]       = ITEM_HM08,
        [FIELD_MOVE_WATERFALL]  = ITEM_HM07,
    };
    enum Species species = GetMonData(mon, MON_DATA_SPECIES);
    enum Move move = FieldMove_GetMoveId(fieldMove);

    if (species == SPECIES_NONE || GetMonData(mon, MON_DATA_IS_EGG))
        return FALSE;

    if (MonKnowsMove(mon, move))
        return TRUE;

    return fieldMove < ARRAY_COUNT(sFieldMoveHMItems)
    && CheckBagHasItem(sFieldMoveHMItems[fieldMove], 1)
    && CanLearnTeachableMove(species, move);
}


#endif //GUARD_FIELD_MOVE_H
