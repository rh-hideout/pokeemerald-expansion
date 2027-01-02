#include <stdarg.h>
#include "global.h"
#include "battle.h"
#include "battle_controllers.h"
#include "battle_message.h"
#include "event_data.h"
#include "fieldmap.h"
#include "field_message_box.h"
#include "list_menu.h"
#include "load_save.h"
#include "main.h"
#include "main_menu.h"
#include "malloc.h"
#include "menu.h"
#include "menu_helpers.h"
#include "money.h"
#include "move.h"
#include "naming_screen.h"
#include "new_game.h"
#include "overworld.h"
#include "palette.h"
#include "region_map.h"
#include "script.h"
#include "script_menu.h"
#include "string_util.h"
#include "strings.h"
#include "text.h"
#include "window.h"
#include "test/in_game.h"
#include "constants/event_object_movement.h"
#include "constants/test_runner.h"

#define INVALID(fmt, ...) Test_ExitWithResult(TEST_RESULT_INVALID, sourceLine, "%s:%d: " fmt, gTestRunnerState.test->filename, sourceLine, ##__VA_ARGS__)
#define INVALID_IF(c, fmt, ...) do { if (c) Test_ExitWithResult(TEST_RESULT_INVALID, sourceLine, "%s:%d: " fmt, gTestRunnerState.test->filename, sourceLine, ##__VA_ARGS__); } while (0)

struct PrintedText
{
    u8 windowId;
    u8 x;
    u8 y;
    bool8 freeText:1;
    union {
        const u8 *as_const;
        u8 *as_mut;
    } text;
    struct PrintedText *next;
};

struct InGameTestState
{
    u32 currentCommandIndex;
    u32 checkProgressCommandIndex;
    u16 currentCommandOffset;
    u16 reloadCommandOffset;
    union __attribute__((packed)) CommandState {
        struct { u16 frames; } delay;
        struct { u8 frames; } holdKeys;
        struct { u8 state; } waitFade;
        struct { u8 waitTextPrintersState; } menuSelect;
        struct { u8 waitTextPrintersState; } menuQuantity;
        struct { u8 state; u8 index; } walk;
        struct { u8 state; } startMenuBegin;
        struct { u8 state; } debugMenuBegin;
    } currentCommandState;
    bool8 readKeys:1;
    bool8 runGiven:1;
    bool8 runWhen:1;
    bool8 runThen:1;
    bool8 didInitialWarp:1;
    bool8 didWarp:1;
    // WARNING: currentMenuInput is lagged by a frame.
    enum MenuInputType currentMenuInputType:8;
    s32 currentMenuInputValue;
    s32 currentMenuInputPage;
    uintptr_t currentMenuInputContext;
    struct PrintedText *printedTextHead;
    u8 commands[];
};

// HINT: 'STATE' is placed into whatever EWRAM is unassigned by the rest
// of the ROM. This allows 'commands' to grow to 'MaxCommandIndex'
// without requiring any specific amount of EWRAM to be dedicated to
// overworld tests. Because the linker isn't aware of the size of this
// object we have our own checks that exit with 'ERROR' if there's not
// enough EWRAM.
extern struct InGameTestState __ewram_end;

static u32 MaxCommandIndex(void)
{
    return EWRAM_END - ((uintptr_t)&__ewram_end + sizeof(__ewram_end));
}

#define STATE __ewram_end

bool32 InGameTest_RunGiven(void) { return STATE.runGiven; }
bool32 InGameTest_RunWhen(void) { return STATE.runWhen; }
bool32 InGameTest_RunThen(void) { return STATE.runThen; }

static u32 DirectionToDpad(u32 direction)
{
    switch (direction)
    {
    case DIR_SOUTH: return DPAD_DOWN;
    case DIR_NORTH: return DPAD_UP;
    case DIR_WEST:  return DPAD_LEFT;
    case DIR_EAST:  return DPAD_RIGHT;
    }

    u32 sourceLine = SourceLine(0);
    INVALID("DirectionToDpad: invalid direction %d", direction);
}

static bool32 Overworld_Ready(void)
{
    return gMain.callback1 == CB1_Overworld
        && gMain.callback2 == CB2_Overworld;
}

static bool32 Overworld_PlayerInputReady(void)
{
    return gMain.callback1 == CB1_Overworld
        && gMain.callback2 == CB2_Overworld
        && !ArePlayerFieldControlsLocked();
}

static void NextCommand(u32 size)
{
    STATE.currentCommandIndex += size;
    memset(&STATE.currentCommandState, 0, sizeof(STATE.currentCommandState));
}

#define NEXT_CMD do { NextCommand(sizeof(*cmd)); } while (0)

#define CMD_ARGS(...) const struct __attribute__((packed)) { u8 opcode; RECURSIVELY(R_FOR_EACH(APPEND_SEMICOLON, __VA_ARGS__)) } *const cmd = (const void *)&STATE.commands[STATE.currentCommandIndex]

static u32 Cmd_End(u32, union CommandState *)
{
    CMD_ARGS();
    (void)cmd; // HINT: Nothing to 'NEXT_CMD' to.

    STATE.readKeys = FALSE;
    STATE.runGiven = STATE.runWhen = FALSE;
    STATE.runThen = TRUE;
    void (*function)(void) = gTestRunnerState.test->data;
    function();

    SetMainCallback2(CB2_TestRunner);
    return 0;
}

static u32 Cmd_Reload(u32, union CommandState *)
{
    CMD_ARGS();

    STATE.readKeys = FALSE;
    STATE.runGiven = STATE.runWhen = TRUE;
    STATE.runThen = FALSE;
    STATE.currentCommandIndex = 0;
    STATE.currentCommandOffset = 0;
    void (*function)(void) = gTestRunnerState.test->data;
    function();
    if (STATE.currentCommandIndex < MaxCommandIndex())
        STATE.commands[STATE.currentCommandIndex] = IGT_OP_END;

    // HINT: 'NEXT_CMD' is covered by setting 'currentCommandIndex'.
    (void)cmd;
    STATE.currentCommandIndex = 0;
    STATE.readKeys = TRUE;

    return 0;
}

static u32 Cmd_Delay(u32, union CommandState *s)
{
    CMD_ARGS(u16 frames);

    if (s->delay.frames++ >= cmd->frames)
        NEXT_CMD;

    return 0;
}

static u32 Cmd_PressKeys(u32 prevKeys, union CommandState *)
{
    CMD_ARGS(u16 keys);

    if (prevKeys == 0)
    {
        NEXT_CMD;
        return cmd->keys;
    }
    else
    {
        return 0;
    }
}

static u32 Cmd_HoldKeys(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS(u16 keys, u8 frames);

    if (prevKeys == cmd->keys)
    {
        if (++s->holdKeys.frames >= cmd->frames)
            NEXT_CMD;
    }

    return cmd->keys;
}

static u32 Cmd_WaitFadeIn(u32, union CommandState *s)
{
    CMD_ARGS();

    switch (s->waitFade.state)
    {
    case 0: // Wait for the fade to start.
        if (gPaletteFade.targetY == 0 && gPaletteFade.active)
            s->waitFade.state++;
        break;
    case 1: // Wait for the fade to end.
        if (!gPaletteFade.active)
            NEXT_CMD;
        break;
    }

    return 0;
}

static u32 TryWaitTextPrinters(u32 prevKeys, u8 *waitTextPrintersState)
{
    if (gPaletteFade.active)
    {
        *waitTextPrintersState = 0;
        return 0;
    }

    switch (TextPrinterState())
    {
    case TEXT_PRINTER_INACTIVE:
        // If the game would only accept exactly A or B for 30 frames,
        // try an A press to advance.
        if (gMain.testedKeys == (A_BUTTON | B_BUTTON))
        {
            if (*waitTextPrintersState < 30)
                (*waitTextPrintersState)++;
            if (*waitTextPrintersState == 30 && prevKeys == 0)
            {
                (*waitTextPrintersState)++;
                return A_BUTTON;
            }
        }
        else
        {
            *waitTextPrintersState = 0;
        }
        break;

    case TEXT_PRINTER_ACTIVE:
        *waitTextPrintersState = 0;
        // Hold A to try and speed up.
        return A_BUTTON;

    case TEXT_PRINTER_AWAIT_PRESS:
        *waitTextPrintersState = 0;
        if (prevKeys == 0)
            return A_BUTTON;
        break;
    }

    return 0;
}

static u32 RowOfPrintedText(const struct PrintedText *printedText)
{
    u32 row = 0;
    for (const struct PrintedText *current = STATE.printedTextHead; current; current = current->next)
    {
        if (current->windowId != printedText->windowId)
            continue;
        if (current->x != printedText->x)
            continue;
        if (current->y < printedText->y)
            row++;
    }
    return row;
}

static u32 ColumnOfPrintedText(const struct PrintedText *printedText)
{
    u32 column = 0;
    for (const struct PrintedText *current = STATE.printedTextHead; current; current = current->next)
    {
        if (current->windowId != printedText->windowId)
            continue;
        if (current->y != printedText->y)
            continue;
        // Exclude the cursor.
        if (current->text.as_const[0] == CHAR_BLACK_TRIANGLE)
            continue;
        if (current->x < printedText->x)
            column++;
    }
    return column;
}

#define INDEX_NOT_FOUND (-1)

static bool32 StringEqualRange(const u8 *begin, const u8 *end, const u8 *text)
{
    while (begin < end)
    {
        if (*begin == EXT_CTRL_CODE_BEGIN)
        {
            begin += 1 + GetExtCtrlCodeLength(*(begin + 1));
        }
        else
        {
            if (*begin != *text)
                return FALSE;
            begin++;
            text++;
        }
    }

    return *text == EOS;
}

// Search for 'text' in 'gridText', treating newlines and 'CLEAR_TO's as
// separators.
static s32 GridTextIndex(const u8 *gridText, const u8 *text)
{
    s32 index = 0;

    const u8 *begin = gridText;
    const u8 *end = begin;
    for (;;)
    {
        if (*end == EOS)
        {
            if (StringEqualRange(begin, end, text))
            {
                return index;
            }
            else
            {
                return INDEX_NOT_FOUND;
            }
        }
        else if (*end == EXT_CTRL_CODE_BEGIN)
        {
            if (*(end + 1) == EXT_CTRL_CODE_CLEAR_TO)
            {
                if (StringEqualRange(begin, end, text))
                {
                    return index;
                }
                else
                {
                    index++;
                    begin = end + 1 + GetExtCtrlCodeLength(*(end + 1));
                    end = begin;
                }
            }
            else
            {
                end = end + 1 + GetExtCtrlCodeLength(*(end + 1));
            }
        }
        else if (*end == CHAR_NEWLINE)
        {
            if (StringEqualRange(begin, end, text))
            {
                return index;
            }
            else
            {
                index++;
                begin = end + 1;
                end = begin;
            }
        }
        else
        {
            end++;
        }
    }
}

static s32 PartyTextIndex(const u8 *text)
{
    for (u32 i = 0; i < PARTY_SIZE; i++)
    {
        if (GetMonData(&gParties[B_TRAINER_PLAYER][i], MON_DATA_SPECIES) == SPECIES_NONE)
            break;
        u8 nickname[POKEMON_NAME_LENGTH + 1];
        GetMonData(&gParties[B_TRAINER_PLAYER][i], MON_DATA_NICKNAME, nickname);
        if (StringCompare(nickname, text) == 0)
            return i;
    }
    return INDEX_NOT_FOUND;
}

static s32 MenuTextIndex(enum MenuInputType type, uintptr_t context, const u8 *text)
{
    u32 sourceLine = SourceLine(0);
    s32 index;

    switch (type)
    {
    case MENU_INPUT_NONE:
        return INDEX_NOT_FOUND;

    case MENU_INPUT_MENU:
    {
        for (const struct PrintedText *current = STATE.printedTextHead; current; current = current->next)
        {
            if (current->windowId != STATE.currentMenuInputContext)
                continue;
            if (StringCompareWithoutExtCtrlCodes(current->text.as_const, text) != 0)
                continue;
            return RowOfPrintedText(current);
        }
        return INDEX_NOT_FOUND;
    }

    case MENU_INPUT_GRIDMENU:
    {
        for (const struct PrintedText *current = STATE.printedTextHead; current; current = current->next)
        {
            if (current->windowId != STATE.currentMenuInputContext)
                continue;
            if (StringCompareWithoutExtCtrlCodes(current->text.as_const, text) != 0)
                continue;
            return RowOfPrintedText(current) * GetGridMenuColumns() + ColumnOfPrintedText(current);
        }
        return INDEX_NOT_FOUND;
    }

    case MENU_INPUT_LISTMENU:
    case MENU_INPUT_BAG:
    {
        const struct ListMenu *list = (void *)gTasks[context].data;
        INVALID_IF(list->template.isDynamic, "MENU_INPUT_LISTMENU isDynamic unimplemented");
        for (u32 i = 0; i < list->template.totalItems; i++)
        {
            // XXX: Use StringExpandPlaceholdersLength.
            u8 expandedText_[32];
            StringExpandPlaceholders(expandedText_, list->template.items[i].name);
            if (StringCompareWithoutExtCtrlCodes(expandedText_, text) == 0)
                return i;
        }
        return INDEX_NOT_FOUND;
    }

    case MENU_INPUT_QUANTITY:
        return INDEX_NOT_FOUND;

    case MENU_INPUT_PARTY:
        // TODO: What if the party menu isn't showing the player party,
        // e.g. in a partner battle.
        if ((index = PartyTextIndex(text)) != INDEX_NOT_FOUND)
            return index;
        if (StringCompare(gText_Confirm2, text) == 0)
            return PARTY_SIZE;
        else if (StringCompare(gText_Cancel, text) == 0)
            return PARTY_SIZE + 1;
        return INDEX_NOT_FOUND;

    case MENU_INPUT_BATTLE_ACTION:
        return GridTextIndex(gText_BattleMenu, text);

    case MENU_INPUT_BATTLE_MOVE:
    {
        struct ChooseMoveStruct *chooseMoveStruct = (void *)context;
        for (u32 i = 0; i < gNumberOfMovesToChoose; i++)
        {
            if (StringCompare(GetMoveName(chooseMoveStruct->moves[i]), text) == 0)
                return i;
        }
        return INDEX_NOT_FOUND;
    }

    case MENU_INPUT_BATTLE_YES_NO:
        return GridTextIndex(gText_BattleYesNoChoice, text);

    case MENU_INPUT_KEYBOARD:
    {
        KeyboardChars *keyboardChars = (void *)context;
        if (StringLength(text) == 1)
        {
            for (u32 j = 0; j < KBROW_COUNT; j++)
            {
                for (u32 i = 0; i < KBCOL_COUNT; i++)
                {
                    if (StringCompareN(&(*keyboardChars)[j][i], text, 1) == 0)
                        return (j << 16) | i;
                }
            }
        }
        else
        {
            u32 maxColumn = 0;
            for (u32 j = 0; j < KBROW_COUNT; j++)
            {
                for (u32 i = maxColumn; i < KBCOL_COUNT; i++)
                {
                    if ((*keyboardChars)[j][i] != CHAR_SPACE)
                    {
                        maxColumn = i + 1;
                    }
                }
            }
            // NOTE: "BACK" and "OK" are sprites, so the text may not
            // match exactly.
            if (StringCompare(COMPOUND_STRING("BACK"), text) == 0)
            {
                return (1 << 16) | maxColumn;
            }
            else if (StringCompare(COMPOUND_STRING("OK"), text) == 0)
            {
                return (2 << 16) | maxColumn;
            }
        }
        return INDEX_NOT_FOUND;
    }

    case MENU_INPUT_REGION_MAP:
        for (u32 i = 0; i < gRegionMapEntriesCount; i++)
        {
            if (StringCompare(gRegionMapEntries[i].name, text) == 0)
                return (gRegionMapEntries[i].y << 16) | gRegionMapEntries[i].x;
        }
        return INDEX_NOT_FOUND;

    case MENU_INPUT_STORAGE_PARTY:
        if ((index = PartyTextIndex(text)) != INDEX_NOT_FOUND)
            return index;
        // TODO: Expose the string from 'src/pokemon_storage_system.c'.
        if (StringCompare(COMPOUND_STRING("[Cancel]"), text) == 0)
            return PARTY_SIZE;
        return INDEX_NOT_FOUND;

    case MENU_INPUT_STORAGE_BOX:
        for (u32 i = 0; i < ARRAY_COUNT(gPokemonStoragePtr->boxes[STATE.currentMenuInputPage]); i++)
        {
            struct BoxPokemon *boxMon = &gPokemonStoragePtr->boxes[STATE.currentMenuInputPage][i];
            if (GetBoxMonData(boxMon, MON_DATA_SPECIES) == SPECIES_NONE)
                continue;
            u8 nickname[POKEMON_NAME_LENGTH + 1];
            GetBoxMonData(boxMon, MON_DATA_NICKNAME, nickname);
            if (StringCompare(nickname, text) == 0)
                return i;
        }
        if (StringCompare(COMPOUND_STRING("PARTY POKéMON"), text) == 0)
        {
            return IN_BOX_COUNT + 0;
        }
        else if (StringCompare(COMPOUND_STRING("CLOSE BOX"), text) == 0)
        {
            return IN_BOX_COUNT + 1;
        }
        else if (StringCompare(gPokemonStoragePtr->boxNames[STATE.currentMenuInputPage], text) == 0)
        {
            return IN_BOX_COUNT + IN_BOX_COLUMNS;
        }
        return INDEX_NOT_FOUND;
    }

    return INDEX_NOT_FOUND;
}

static u32 GridKeys(u32 currentXY, u32 targetXY)
{
    u32 currentX = currentXY & 0xFFFF;
    u32 currentY = currentXY >> 16;
    u32 targetX = targetXY & 0xFFFF;
    u32 targetY = targetXY >> 16;
    u32 keys = 0;
    if (currentX < targetX)
        keys |= DPAD_RIGHT;
    else if (currentX > targetX)
        keys |= DPAD_LEFT;
    if (currentY < targetY)
        keys |= DPAD_DOWN;
    else if (currentY > targetY)
        keys |= DPAD_UP;
    return keys;
}

static u32 Cmd_MenuSelect(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS(uintptr_t selector);

    if (STATE.currentMenuInputType == MENU_INPUT_NONE)
        return TryWaitTextPrinters(prevKeys, &s->menuQuantity.waitTextPrintersState);

    if (prevKeys != 0)
        return 0;

    s32 index;
    switch (cmd->selector >> 24)
    {
    // Pointers.
    case 0x02:
    case 0x03:
    case 0x08:
    case 0x09:
        index = MenuTextIndex(STATE.currentMenuInputType, STATE.currentMenuInputContext, (const u8 *)cmd->selector);
        if (index == INDEX_NOT_FOUND)
            return 0;
        break;
    default:
        index = cmd->selector;
        break;
    }

    switch (STATE.currentMenuInputType)
    {
    case MENU_INPUT_MENU:
    case MENU_INPUT_LISTMENU:
    case MENU_INPUT_BAG:
    case MENU_INPUT_BATTLE_YES_NO:
    case MENU_INPUT_PARTY:
    case MENU_INPUT_STORAGE_PARTY:
        if (STATE.currentMenuInputValue < index)
        {
            return DPAD_DOWN;
        }
        else if (STATE.currentMenuInputValue > index)
        {
            return DPAD_UP;
        }
        else
        {
            NEXT_CMD;
            return A_BUTTON;
        }

    case MENU_INPUT_GRIDMENU:
    {
        u32 columns = GetGridMenuColumns();
        if (STATE.currentMenuInputValue + columns < index)
        {
            return DPAD_RIGHT;
        }
        else if (STATE.currentMenuInputValue > index + columns)
        {
            return DPAD_LEFT;
        }
        else if (STATE.currentMenuInputValue < index)
        {
            return DPAD_DOWN;
        }
        else if (STATE.currentMenuInputValue > index)
        {
            return DPAD_UP;
        }
        else
        {
            NEXT_CMD;
            return A_BUTTON;
        }
        break;
    }

    case MENU_INPUT_BATTLE_ACTION:
    case MENU_INPUT_BATTLE_MOVE:
        // 'HandleInputChooseAction'/'HandleInputChooseMove' define the
        // order as top-left, top-right, bottom-left, bottom-right.
        bool32 currentBottom = STATE.currentMenuInputValue & 0b10;
        bool32 indexBottom = index & 0b10;
        bool32 currentRight = STATE.currentMenuInputValue & 0b01;
        bool32 indexRight = index & 0b01;
        if (currentBottom && !indexBottom)
        {
            return DPAD_UP;
        }
        else if (!currentBottom && indexBottom)
        {
            return DPAD_DOWN;
        }
        else if (currentRight && !indexRight)
        {
            return DPAD_LEFT;
        }
        else if (!currentRight && indexRight)
        {
            return DPAD_RIGHT;
        }
        else
        {
            NEXT_CMD;
            return A_BUTTON;
        }
        break;

    case MENU_INPUT_KEYBOARD:
    case MENU_INPUT_REGION_MAP:
    {
        u32 keys = GridKeys(STATE.currentMenuInputValue, index);
        if (keys != 0)
        {
            return keys;
        }
        else
        {
            // TODO: REGION_MAP: Verify that the correct entry is
            // selected. Otherwise a name from another region will get
            // an A press, and it may happen to line up.
            NEXT_CMD;
            return A_BUTTON;
        }
        break;
    }

    case MENU_INPUT_STORAGE_BOX:
        if (STATE.currentMenuInputValue + IN_BOX_COLUMNS <= index)
        {
            return DPAD_DOWN;
        }
        else if (STATE.currentMenuInputValue >= index + IN_BOX_COLUMNS)
        {
            return DPAD_UP;
        }
        else if (STATE.currentMenuInputValue < index)
        {
            return DPAD_RIGHT;
        }
        else if (STATE.currentMenuInputValue > index)
        {
            return DPAD_LEFT;
        }
        else
        {
            NEXT_CMD;
            return A_BUTTON;
        }
        break;

    case MENU_INPUT_NONE:
    case MENU_INPUT_QUANTITY:
        break;
    }

    return 0;
}

#define PAGE_NOT_FOUND (-1)

static s32 MenuTextPage(enum MenuInputType type, uintptr_t context, const u8 *text)
{
    u32 sourceLine = SourceLine(0);

    switch (type)
    {
    case MENU_INPUT_BAG:
        for (u32 i = 0; i < POCKETS_COUNT; i++)
        {
            if (StringCompare(gPocketNamesStringsTable[i], text) == 0)
                return i;
        }
        break;

    case MENU_INPUT_KEYBOARD:
        if (StringCompare(COMPOUND_STRING("lower"), text) == 0)
            return 0;
        else if (StringCompare(COMPOUND_STRING("UPPER"), text) == 0)
            return 1;
        else if (StringCompare(COMPOUND_STRING("others"), text) == 0)
            return 2;
        break;

    case MENU_INPUT_STORAGE_BOX:
        for (u32 i = 0; i < TOTAL_BOXES_COUNT; i++)
        {
            if (StringCompare(gPokemonStoragePtr->boxNames[i], text) == 0)
                return i;
        }
        break;

    case MENU_INPUT_NONE:
    case MENU_INPUT_MENU:
    case MENU_INPUT_GRIDMENU:
    case MENU_INPUT_LISTMENU:
    case MENU_INPUT_QUANTITY:
    case MENU_INPUT_BATTLE_ACTION:
    case MENU_INPUT_BATTLE_MOVE:
    case MENU_INPUT_BATTLE_YES_NO:
    case MENU_INPUT_PARTY:
    case MENU_INPUT_REGION_MAP: // TODO: Multiple regions?
    case MENU_INPUT_STORAGE_PARTY:
        return PAGE_NOT_FOUND;
    }

    INVALID("PAGE(\"%S\") not found", text);
}

static u32 Cmd_MenuPage(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS(uintptr_t selector);

    if (STATE.currentMenuInputType == MENU_INPUT_NONE)
        return TryWaitTextPrinters(prevKeys, &s->menuQuantity.waitTextPrintersState);

    if (prevKeys != 0)
        return 0;

    s32 page;
    switch (cmd->selector >> 24)
    {
    // Pointers.
    case 0x02:
    case 0x03:
    case 0x08:
    case 0x09:
        page = MenuTextPage(STATE.currentMenuInputType, STATE.currentMenuInputContext, (const u8 *)cmd->selector);
        if (page == PAGE_NOT_FOUND)
            return 0;
        break;
    default:
        page = cmd->selector;
        break;
    }

    switch (STATE.currentMenuInputType)
    {
    case MENU_INPUT_BAG:
        if (STATE.currentMenuInputPage < page)
        {
            return DPAD_RIGHT;
        }
        else if (STATE.currentMenuInputPage > page)
        {
            return DPAD_LEFT;
        }
        else
        {
            NEXT_CMD;
            return 0;
        }
        break;

    case MENU_INPUT_KEYBOARD:
        if (STATE.currentMenuInputPage != page)
        {
            return SELECT_BUTTON;
        }
        else
        {
            NEXT_CMD;
            return 0;
        }
        break;

    case MENU_INPUT_STORAGE_BOX:
        if (STATE.currentMenuInputValue != IN_BOX_COUNT + IN_BOX_COLUMNS)
        {
            return DPAD_DOWN;
        }
        else if (STATE.currentMenuInputPage < page)
        {
            return DPAD_RIGHT;
        }
        else if (STATE.currentMenuInputPage > page)
        {
            return DPAD_LEFT;
        }
        else
        {
            NEXT_CMD;
            return 0;
        }
        break;

    case MENU_INPUT_NONE:
    case MENU_INPUT_MENU:
    case MENU_INPUT_GRIDMENU:
    case MENU_INPUT_LISTMENU:
    case MENU_INPUT_QUANTITY:
    case MENU_INPUT_BATTLE_ACTION:
    case MENU_INPUT_BATTLE_MOVE:
    case MENU_INPUT_BATTLE_YES_NO:
    case MENU_INPUT_PARTY:
    case MENU_INPUT_REGION_MAP: // TODO: Multiple regions?
    case MENU_INPUT_STORAGE_PARTY:
        break;
    }

    return 0;
}

static u32 Cmd_MenuQuantity(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS(u16 quantity);

    if (STATE.currentMenuInputType == MENU_INPUT_NONE)
        return TryWaitTextPrinters(prevKeys, &s->menuQuantity.waitTextPrintersState);

    if (prevKeys != 0)
        return 0;

    if (STATE.currentMenuInputValue < cmd->quantity)
    {
        return DPAD_UP;
    }
    else if (STATE.currentMenuInputValue > cmd->quantity)
    {
        return DPAD_DOWN;
    }
    else
    {
        NEXT_CMD;
        return A_BUTTON;
    }
}

static u32 Cmd_Overworld_FaceDirection(u32, union CommandState *)
{
    CMD_ARGS(u8 direction);

    if (!Overworld_PlayerInputReady())
        return 0;

    const struct ObjectEvent *objectEvent = &gObjectEvents[gPlayerAvatar.objectEventId];

    if (objectEvent->facingDirection != cmd->direction)
    {
        return DirectionToDpad(cmd->direction);
    }
    else
    {
        NEXT_CMD;
        return 0;
    }
}

static u32 WalkDirection(u32, union CommandState *s, u32 direction)
{
    CMD_ARGS();

    const struct ObjectEvent *objectEvent = &gObjectEvents[gPlayerAvatar.objectEventId];

    switch (s->walk.state)
    {
    case 0:
        if (Overworld_PlayerInputReady())
        {
            // Prevent a previous warp from advancing the state early.
            STATE.didWarp = FALSE;

            s->walk.state++;
            return DirectionToDpad(direction);
        }
        break;
    case 1:
        if (objectEvent->playerCopyableMovement == COPY_MOVE_WALK
         || objectEvent->playerCopyableMovement == COPY_MOVE_JUMP2 // ledge
         || STATE.didWarp
         || ArePlayerFieldControlsLocked()) // trainer sight/trigger/etc
        {
            s->walk.state++;
        }
        else
        {
            return DirectionToDpad(direction);
        }
        break;
    case 2:
        if (objectEvent->heldMovementFinished)
            NEXT_CMD;
        break;
    }

    return 0;
}

static u32 Cmd_Overworld_WalkSouth(u32 prevKeys, union CommandState *s)
{
    return WalkDirection(prevKeys, s, DIR_SOUTH);
}

static u32 Cmd_Overworld_WalkNorth(u32 prevKeys, union CommandState *s)
{
    return WalkDirection(prevKeys, s, DIR_NORTH);
}

static u32 Cmd_Overworld_WalkWest(u32 prevKeys, union CommandState *s)
{
    return WalkDirection(prevKeys, s, DIR_WEST);
}

static u32 Cmd_Overworld_WalkEast(u32 prevKeys, union CommandState *s)
{
    return WalkDirection(prevKeys, s, DIR_EAST);
}

static u32 Cmd_Overworld_InteractBegin(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS();

    if (!Overworld_Ready())
        return 0;

    if (!ArePlayerFieldControlsLocked())
    {
        return prevKeys == 0 ? A_BUTTON : 0;
    }
    else
    {
        NEXT_CMD;
        return 0;
    }
}

static u32 Cmd_Overworld_InteractEnd(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS();

    if (!Overworld_Ready())
        return 0;

    if (ArePlayerFieldControlsLocked())
    {
        return prevKeys == 0 ? B_BUTTON : 0;
    }
    else
    {
        NEXT_CMD;
        return 0;
    }
}

static u32 Cmd_Overworld_StartMenuBegin(u32, union CommandState *s)
{
    CMD_ARGS();

    if (!Overworld_Ready())
        return 0;

    switch (s->startMenuBegin.state)
    {
    case 0:
        if (GetStartMenuWindowId() == WINDOW_NONE)
        {
            if (Overworld_PlayerInputReady())
                return START_BUTTON;
        }
        else
        {
            s->startMenuBegin.state++;
        }
        break;
    case 1:
        NEXT_CMD;
        break;
    }

    return 0;
}

static u32 Cmd_Overworld_StartMenuEnd(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS();

    if (!Overworld_Ready() // Try to exit any UIs to the OW.
     || GetStartMenuWindowId() != WINDOW_NONE) // Exit the start menu.
    {
        return prevKeys ? 0 : B_BUTTON;
    }
    else
    {
        NEXT_CMD;
        return 0;
    }
}

static u32 Cmd_Overworld_BattleBegin(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS();

    if (!gMain.inBattle)
    {
        // Try to enter the battle.
        if (Overworld_Ready())
            return prevKeys == 0 ? A_BUTTON : 0;
        else
            return 0;
    }
    else if (STATE.currentMenuInputType != MENU_INPUT_BATTLE_ACTION)
    {
        // Wait until the player has control.
        return 0;
    }
    else
    {
        NEXT_CMD;
        return 0;
    }
}

static u32 Cmd_Overworld_BattleEnd(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS();

    if (!Overworld_Ready() || gMain.inBattle)
        return 0;

    if (ArePlayerFieldControlsLocked())
    {
        return prevKeys == 0 ? B_BUTTON : 0;
    }
    else
    {
        NEXT_CMD;
        return 0;
    }
}

static u32 Cmd_DebugMenuBegin(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS();

    if (gMain.inBattle)
    {
        void CB2_BattleDebugMenu(void);
        switch (s->debugMenuBegin.state)
        {
        case 0:
            if (gMain.callback2 == CB2_BattleDebugMenu)
                s->debugMenuBegin.state++;
            else if (STATE.currentMenuInputType == MENU_INPUT_NONE)
                return 0;
            else
                return prevKeys == 0 ? SELECT_BUTTON : 0;
            break;
        case 1:
            if (gMain.callback2 != CB2_BattleDebugMenu)
                NEXT_CMD;
            break;
        }
        return 0;
    }
    else
    {
        switch (s->debugMenuBegin.state)
        {
        case 0:
            if (Overworld_PlayerInputReady())
                s->debugMenuBegin.state++;
            return 0;
        case 1:
            if (!ArePlayerFieldControlsLocked())
            {
                // The debug menu is a little weird, R needs to be held
                // before start is pressed.
                // WARNING: Assumes 'DEBUG_OVERWORLD_TRIGGER_EVENT' is
                // 'pressedStartButton' but this is not checked.
                if (prevKeys == 0)
                    return DEBUG_OVERWORLD_HELD_KEYS;
                else if (prevKeys == DEBUG_OVERWORLD_HELD_KEYS)
                    return DEBUG_OVERWORLD_HELD_KEYS | START_BUTTON;
                else
                    return 0;
            }
            else
            {
                NEXT_CMD;
                return 0;
            }
        }
        return 0;
    }
}

static u32 Cmd_DebugMenuEnd(u32 prevKeys, union CommandState *s)
{
    CMD_ARGS();

    if (gMain.inBattle)
    {
        if (STATE.currentMenuInputType != MENU_INPUT_BATTLE_ACTION
         && STATE.currentMenuInputType != MENU_INPUT_BATTLE_MOVE)
        {
            return prevKeys == 0 ? B_BUTTON : 0;
        }
        else
        {
            NEXT_CMD;
            return 0;
        }
    }
    else
    {
        if (ArePlayerFieldControlsLocked())
        {
            return prevKeys == 0 ? B_BUTTON : 0;
        }
        else
        {
            NEXT_CMD;
            return 0;
        }
    }
}

static const u32 (*sCommands[])(u32 prevKeys, union CommandState *) =
{
    [IGT_OP_END] = Cmd_End,
    [IGT_OP_RELOAD] = Cmd_Reload,
    [IGT_OP_DELAY] = Cmd_Delay,
    [IGT_OP_PRESS_KEYS] = Cmd_PressKeys,
    [IGT_OP_HOLD_KEYS] = Cmd_HoldKeys,
    [IGT_OP_WAIT_FADE_IN] = Cmd_WaitFadeIn,
    [IGT_OP_MENU_SELECT] = Cmd_MenuSelect,
    [IGT_OP_MENU_PAGE] = Cmd_MenuPage,
    [IGT_OP_MENU_QUANTITY] = Cmd_MenuQuantity,
    [IGT_OP_OW_FACE_DIRECTION] = Cmd_Overworld_FaceDirection,
    [IGT_OP_OW_WALK_SOUTH] = Cmd_Overworld_WalkSouth,
    [IGT_OP_OW_WALK_NORTH] = Cmd_Overworld_WalkNorth,
    [IGT_OP_OW_WALK_WEST] = Cmd_Overworld_WalkWest,
    [IGT_OP_OW_WALK_EAST] = Cmd_Overworld_WalkEast,
    [IGT_OP_OW_INTERACT_BEGIN] = Cmd_Overworld_InteractBegin,
    [IGT_OP_OW_INTERACT_END] = Cmd_Overworld_InteractEnd,
    [IGT_OP_OW_START_MENU_BEGIN] = Cmd_Overworld_StartMenuBegin,
    [IGT_OP_OW_START_MENU_END] = Cmd_Overworld_StartMenuEnd,
    [IGT_OP_OW_BATTLE_BEGIN] = Cmd_Overworld_BattleBegin,
    [IGT_OP_OW_BATTLE_END] = Cmd_Overworld_BattleEnd,
    [IGT_OP_DEBUG_MENU_BEGIN] = Cmd_DebugMenuBegin,
    [IGT_OP_DEBUG_MENU_END] = Cmd_DebugMenuEnd,
};

void TestRunner_BeforeResetHeap(void)
{
    if (gTestRunnerState.test->runner != &gInGameTestRunner) return;

    struct PrintedText *current = STATE.printedTextHead;
    while (current)
    {
        if (current->freeText)
            Free(current->text.as_mut);
        struct PrintedText *next = current->next;
        Free(current);
        current = next;
    }
    STATE.printedTextHead = NULL;

    if (!gTestRunnerState.expectLeaks)
    {
        TestRunner_CheckMemoryLeak();
        TestRunner_CheckTaskLeak();
    }
}

static void DiscardPrintedTextsOnWindow(u32 windowId)
{
    struct PrintedText **next = &STATE.printedTextHead;
    while (*next)
    {
        if ((*next)->windowId == windowId)
        {
            if ((*next)->freeText)
                Free((*next)->text.as_mut);
            struct PrintedText *tmp = (*next)->next;
            Free(*next);
            *next = tmp;
        }
        else
        {
            next = &(*next)->next;
        }
    }
}

static void DiscardPrintedTextOnWindowAtXY(u32 windowId, u32 x, u32 y, struct PrintedText **next)
{
    while (*next)
    {
        if ((*next)->windowId == windowId && (*next)->x == x && (*next)->y == y)
        {
            if ((*next)->freeText)
                Free((*next)->text.as_mut);
            struct PrintedText *tmp = (*next)->next;
            Free(*next);
            *next = tmp;
        }
        else
        {
            next = &(*next)->next;
        }
    }
}

void TestRunner_MenuInputHasFocus(enum MenuInputType type, s32 value, s32 page, uintptr_t context)
{
    if (gTestRunnerState.test->runner != &gInGameTestRunner) return;

    STATE.currentMenuInputType = type;
    STATE.currentMenuInputValue = value;
    STATE.currentMenuInputPage = page;
    STATE.currentMenuInputContext = context;

    // Eagerly discard printed texts where possible.
    if (type == MENU_INPUT_LISTMENU || type == MENU_INPUT_BAG)
    {
        const struct ListMenu *list = (void *)gTasks[context].data;
        DiscardPrintedTextsOnWindow(list->template.windowId);
    }
}

void TestRunner_WindowAdded(u32 windowId)
{
    if (gTestRunnerState.test->runner != &gInGameTestRunner) return;

    DiscardPrintedTextsOnWindow(windowId);
}

void TestRunner_WindowRemoved(u32 windowId)
{
    if (gTestRunnerState.test->runner != &gInGameTestRunner) return;

    DiscardPrintedTextsOnWindow(windowId);
}

static bool32 MustExpandOrAllocateString(const u8 *string)
{
    switch ((uintptr_t)string >> 24)
    {
    case 0x02: // EWRAM
    case 0x03: // IWRAM
        return TRUE;
    }

    enum { MODE_NORMAL, MODE_EXT_CTRL_CODE, MODE_PLACEHOLDER } mode = MODE_NORMAL;
    for (u32 i = 0; string[i] != EOS; i++)
    {
        switch (mode)
        {
        case MODE_NORMAL:
            switch (string[i])
            {
            case CHAR_DYNAMIC:
                return TRUE;
            case EXT_CTRL_CODE_BEGIN:
                mode = MODE_EXT_CTRL_CODE;
                break;
            case PLACEHOLDER_BEGIN:
                mode = MODE_PLACEHOLDER;
                break;
            // Options on multiple lines.
            case CHAR_NEWLINE:
                return TRUE;
            }
            break;

        case MODE_EXT_CTRL_CODE:
            i += GetExtCtrlCodeLength(string[i]);
            mode = MODE_NORMAL;
            break;

        case MODE_PLACEHOLDER:
            switch (string[i])
            {
            case PLACEHOLDER_ID_STRING_VAR_1:
            case PLACEHOLDER_ID_STRING_VAR_2:
            case PLACEHOLDER_ID_STRING_VAR_3:
                return TRUE;
            }
            mode = MODE_NORMAL;
            break;
        }
    }

    return FALSE;
}

void TestRunner_TextPrinterAdded(const struct TextPrinter *textPrinter)
{
    if (gTestRunnerState.test->runner != &gInGameTestRunner) return;

    // Animated text, can't be a menu option.
    // TODO: Think of more filters to reduce memory usage.
    if (textPrinter->textSpeed != 0 && textPrinter->textSpeed != TEXT_SKIP_DRAW)
        return;

    // TODO: If the exact (windowId, x, y) already exists, replace it.
    if (MustExpandOrAllocateString(textPrinter->printerTemplate.currentChar))
    {
        u32 length = StringExpandPlaceholdersLength(textPrinter->printerTemplate.currentChar);
        u8 *text = Alloc(length + 1);
        StringExpandPlaceholders(text, textPrinter->printerTemplate.currentChar);
        // TODO: Fallible 'Alloc': the failure may not matter.
        struct PrintedText *printedText = Alloc(sizeof(*printedText));
        *printedText = (struct PrintedText) {
            .windowId = textPrinter->printerTemplate.windowId,
            .x = textPrinter->printerTemplate.x,
            .y = textPrinter->printerTemplate.y,
            .freeText = TRUE,
            .text.as_mut = text,
            .next = STATE.printedTextHead,
        };
        STATE.printedTextHead = printedText;
        DiscardPrintedTextOnWindowAtXY(printedText->windowId, printedText->x, printedText->y, &printedText->next);

        // Split on newlines. Needed for gText_YesNo.
        for (u32 i = 0; text[i] != EOS; i++)
        {
            if (text[i] != CHAR_NEWLINE)
                continue;

            text[i] = EOS;
            // TODO: Fallible 'Alloc': the failure may not matter.
            printedText = Alloc(sizeof(*printedText));
            *printedText = *STATE.printedTextHead;
            printedText->y += gFonts[textPrinter->printerTemplate.fontId].maxLetterHeight + textPrinter->printerTemplate.lineSpacing;
            printedText->freeText = FALSE;
            printedText->text.as_const = &text[i + 1];
            printedText->next = STATE.printedTextHead;
            STATE.printedTextHead = printedText;
            DiscardPrintedTextOnWindowAtXY(printedText->windowId, printedText->x, printedText->y, &printedText->next);
        }
    }
    else
    {
        // TODO: Fallible 'Alloc': the failure may not matter.
        struct PrintedText *printedText = Alloc(sizeof(*printedText));
        *printedText = (struct PrintedText) {
            .windowId = textPrinter->printerTemplate.windowId,
            .x = textPrinter->printerTemplate.x,
            .y = textPrinter->printerTemplate.y,
            .freeText = FALSE,
            .text.as_const = textPrinter->printerTemplate.currentChar,
            .next = STATE.printedTextHead,
        };
        STATE.printedTextHead = printedText;
    }
}

// TODO: Rather than this we could probably get away with hooking fade-
// ins?
void TestRunner_Overworld_BeforeWarp(const struct WarpData *)
{
    if (gTestRunnerState.test->runner != &gInGameTestRunner) return;

    if (!STATE.didInitialWarp)
        STATE.didInitialWarp = TRUE;
    else
        STATE.didWarp = TRUE;
}

static void InGameTest_Run(void *data)
{
    if ((uintptr_t)&__ewram_end + sizeof(__ewram_end) >= EWRAM_END)
        Test_ExitWithResult(TEST_RESULT_ERROR, SourceLine(0), "%s:%d: EWRAM needs at least %db free for sizeof(struct InGameTestState)", gTestRunnerState.test->filename, SourceLine(0), sizeof(struct InGameTestState));

    NewGameInitData();
    gSaveBlock2Ptr->playerGender = TRAINER_GENDER_MALE;
    StringCopy_PlayerName(gSaveBlock2Ptr->playerName, COMPOUND_STRING("Player"));

    // TODO: Fix all leaks in the overworld.
    // e.g. 'gOverworldTilemapBuffer_Bg*'.
    KNOWN_LEAKING;

    memset(&STATE, 0, sizeof(STATE));
    STATE.readKeys = FALSE;
    STATE.runGiven = STATE.runWhen = TRUE;
    STATE.runThen = FALSE;
    void (*function)(void) = data;
    function();
    if (STATE.currentCommandIndex < MaxCommandIndex())
        STATE.commands[STATE.currentCommandIndex] = IGT_OP_END;
    STATE.currentCommandIndex = 0;
    STATE.readKeys = TRUE;

    SetContinueGameWarpStatus();
    SetMainCallback2(CB2_ContinueSavedGame);
}

static bool32 InGameTest_CheckProgress(void *data)
{
    bool32 madeProgress
         = STATE.checkProgressCommandIndex < STATE.currentCommandIndex;
    STATE.checkProgressCommandIndex = STATE.currentCommandIndex;
    return madeProgress;
}

static u32 InGameTest_ReadKeys(u32 prevKeys)
{
    if (!STATE.readKeys)
        return 0;

    u32 currentCommandIndex = STATE.currentCommandIndex;
    u32 keys = sCommands[STATE.commands[currentCommandIndex]](prevKeys, &STATE.currentCommandState);
    if (currentCommandIndex != STATE.currentCommandIndex)
        STATE.didWarp = FALSE;
    STATE.currentMenuInputType = MENU_INPUT_NONE;
    return keys;
}

const struct TestRunner gInGameTestRunner =
{
    .run = InGameTest_Run,
    .checkProgress = InGameTest_CheckProgress,
    .readKeys = InGameTest_ReadKeys,
};

void InGameTest_PushCommand(u32 sourceLine, enum InGameTestOpcode opcode, ...)
{
    va_list va;
    va_start(va, opcode);

    if (STATE.currentCommandOffset++ != STATE.reloadCommandOffset)
    {
        va_end(va);
        return;
    }

    u32 initialCommandIndex = STATE.currentCommandIndex;

    if (STATE.currentCommandIndex + 1 >= MaxCommandIndex()) goto oom;
    STATE.commands[STATE.currentCommandIndex++] = opcode;
    while (TRUE)
    {
        u32 arg;
        switch (va_arg(va, enum InGameTestCommandArgumentType))
        {
        case ARG_END:
            if (STATE.currentCommandIndex == MaxCommandIndex()) goto oom;
            STATE.reloadCommandOffset++;
            va_end(va);
            return;
        case ARG_8:
            if (STATE.currentCommandIndex + 1 >= MaxCommandIndex()) goto oom;
            arg = va_arg(va, u32);
            INVALID_IF(arg > 0xFF, "invalid byte %x", arg);
            STATE.commands[STATE.currentCommandIndex++] = arg;
            break;
        case ARG_16:
            if (STATE.currentCommandIndex + 2 >= MaxCommandIndex()) goto oom;
            arg = va_arg(va, u32);
            INVALID_IF(arg > 0xFFFF, "invalid halfword %x", arg);
            STATE.commands[STATE.currentCommandIndex++] = arg;
            STATE.commands[STATE.currentCommandIndex++] = arg >> 8;
            break;
        case ARG_32:
            if (STATE.currentCommandIndex + 4 >= MaxCommandIndex()) goto oom;
            arg = va_arg(va, u32);
            STATE.commands[STATE.currentCommandIndex++] = arg;
            STATE.commands[STATE.currentCommandIndex++] = arg >> 8;
            STATE.commands[STATE.currentCommandIndex++] = arg >> 16;
            STATE.commands[STATE.currentCommandIndex++] = arg >> 24;
            break;
        }
    }

oom:
    if (initialCommandIndex == 0)
    {
        Test_ExitWithResult(TEST_RESULT_ERROR, sourceLine, "%s:%d: EWRAM needs at least %db free for sizeof(struct InGameTestState)", gTestRunnerState.test->filename, sourceLine, sizeof(struct InGameTestState) + STATE.currentCommandIndex + 1);
    }

    STATE.commands[initialCommandIndex] = IGT_OP_RELOAD;
    STATE.currentCommandIndex = MaxCommandIndex();
    va_end(va);
}
