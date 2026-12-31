#include "global.h"
#include "00_custom_qol.h"
#include "event_data.h"
#include "field_message_box.h"
#include "field_move.h"
#include "item.h"
#include "party_menu.h"
#include "pokemon.h"
#include "script.h"
#include "sound.h"
#include "task.h"
#include "constants/items.h"
#include "constants/songs.h"
#include "constants/field_move.h"


static const u16 sStartingMints[] =
{
    ITEM_LONELY_MINT, ITEM_ADAMANT_MINT, ITEM_NAUGHTY_MINT, ITEM_BRAVE_MINT,
    ITEM_BOLD_MINT, ITEM_IMPISH_MINT, ITEM_LAX_MINT, ITEM_RELAXED_MINT,
    ITEM_MODEST_MINT, ITEM_MILD_MINT, ITEM_RASH_MINT, ITEM_QUIET_MINT,
    ITEM_CALM_MINT, ITEM_GENTLE_MINT, ITEM_CAREFUL_MINT, ITEM_SASSY_MINT,
    ITEM_TIMID_MINT, ITEM_HASTY_MINT, ITEM_JOLLY_MINT, ITEM_NAIVE_MINT,
    ITEM_SERIOUS_MINT,
};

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

void CustomQoL_InitNewGame(void)
{
    AddPCItem(ITEM_RARE_CANDY, 999);
    for (u32 i = 0; i < ARRAY_COUNT(sStartingMints); i++)
        AddPCItem(sStartingMints[i], 99);

    AddBagItem(ITEM_EXP_SHARE, 1);
    AddBagItem(ITEM_LINKING_CORD, 1);
    FlagSet(FLAG_CUSTOM_EXP_SHARE);
    FlagSet(FLAG_SYS_B_DASH);
}

static const u8 sText_AutoRunOn[]   = _("Auto-Run: ON");
static const u8 sText_AutoRunOff[]  = _("Auto-Run: OFF");
static const u8 sText_LevelCapOn[]  = _("Level Cap: ON");
static const u8 sText_LevelCapOff[] = _("Level Cap: OFF");

static void Task_CloseCustomQoLMessage(u8 taskId)
{
    if (IsFieldMessageBoxHidden())
    {
        UnlockPlayerFieldControls();
        DestroyTask(taskId);
    }
    else if (JOY_NEW(A_BUTTON | B_BUTTON))
    {
        HideFieldMessageBox();
    }
}

static void ShowCustomQoLPopup(const u8 *text, u16 songId)
{
    LockPlayerFieldControls();
    PlaySE(songId);
    ShowFieldMessage(text);
    CreateTask(Task_CloseCustomQoLMessage, 80);
}

void CustomQoL_HandleOverworldInput(u16 newKeys, u16 heldKeys)
{
    if ((heldKeys & L_BUTTON) && (newKeys & SELECT_BUTTON))
    {
        FlagToggle(FLAG_CUSTOM_LEVEL_CAP);
        if (FlagGet(FLAG_CUSTOM_LEVEL_CAP))
            ShowCustomQoLPopup(sText_LevelCapOn, SE_PC_ON);
        else
            ShowCustomQoLPopup(sText_LevelCapOff, SE_PC_OFF);
        return;
    }

    if ((newKeys & L_BUTTON) && !(heldKeys & SELECT_BUTTON) && FlagGet(FLAG_SYS_B_DASH))
    {
        FlagToggle(FLAG_CUSTOM_AUTO_RUN);
        if (FlagGet(FLAG_CUSTOM_AUTO_RUN))
            ShowCustomQoLPopup(sText_AutoRunOn, SE_SELECT);
        else
            ShowCustomQoLPopup(sText_AutoRunOff, SE_SELECT);
    }
}


bool32 CustomQoL_IsAutoRunning(u16 heldKeys)
{
    return ((heldKeys & B_BUTTON) != 0) != FlagGet(FLAG_CUSTOM_AUTO_RUN);
}

bool32 CustomQoL_CanMonUseFieldMove(struct Pokemon *mon, enum FieldMove fieldMove)
{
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

bool32 CustomQoL_IsLevelCapEnabled(void)
{
    return FlagGet(FLAG_CUSTOM_LEVEL_CAP);
}
