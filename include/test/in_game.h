/* Embedded DSL for automated testing of in-game mechanics.
 *
 * REFERENCE
 * =========
 *
 * ON_MAP(map, x, y)
 *
 * DELAY(frames)
 * PRESS_KEYS(keys)
 * HOLD_KEYS(keys, frames)
 * WAIT_FADE_IN
 *
 * SELECT(selector)
 * PAGE(selector)
 * QUANTITY(n)
 *
 * FACE(...)
 * WALK(...)
 *
 * INTERACT
 * START_MENU
 * DEBUG_MENU
 * BATTLE */

#ifndef GUARD_TEST_IN_GAME_H
#define GUARD_TEST_IN_GAME_H

#include "test/test.h"
#include "test/overworld_script.h"
#include "overworld.h"

extern const struct TestRunner gInGameTestRunner;

#define IN_GAME_TEST(_name) \
    static void CAT(Test, __LINE__)(void); \
    __attribute__((section(".tests"), used)) static const struct Test CAT(sTest, __LINE__) = \
    { \
        .name = _name, \
        .filename = __FILE__, \
        .runner = &gInGameTestRunner, \
        .sourceLine = __LINE__, \
        .data = (void *)CAT(Test, __LINE__), \
    }; \
    static void CAT(Test, __LINE__)(void)

// TODO: PARAMETRIZE.
#define GIVEN if (InGameTest_RunGiven())
#define WHEN if (InGameTest_RunWhen())
#define THEN if (InGameTest_RunThen())

bool32 InGameTest_RunGiven(void);
bool32 InGameTest_RunWhen(void);
bool32 InGameTest_RunThen(void);

enum InGameTestOpcode
{
    IGT_OP_END,
    IGT_OP_RELOAD,

    // Low-level.
    IGT_OP_DELAY,
    IGT_OP_PRESS_KEYS,
    IGT_OP_HOLD_KEYS,
    IGT_OP_WAIT_FADE_IN,

    // Menus.
    IGT_OP_MENU_SELECT,
    IGT_OP_MENU_PAGE,
    IGT_OP_MENU_QUANTITY,

    // OW-specific.
    IGT_OP_OW_FACE_DIRECTION,
    IGT_OP_OW_WALK_SOUTH,
    IGT_OP_OW_WALK_NORTH,
    IGT_OP_OW_WALK_WEST,
    IGT_OP_OW_WALK_EAST,
    IGT_OP_OW_INTERACT_BEGIN,
    IGT_OP_OW_INTERACT_END,
    IGT_OP_OW_START_MENU_BEGIN,
    IGT_OP_OW_START_MENU_END,
    IGT_OP_OW_BATTLE_BEGIN,
    IGT_OP_OW_BATTLE_END,

    // OW-/battle-specific.
    IGT_OP_DEBUG_MENU_BEGIN,
    IGT_OP_DEBUG_MENU_END,
};

enum InGameTestCommandArgumentType
{
    ARG_END,
    ARG_8,
    ARG_16,
    ARG_32,
};

void InGameTest_PushCommand(u32 sourceLine, enum InGameTestOpcode opcode, ...);

#define ON_MAP(map, x, y) SetContinueGameWarp(MAP_GROUP(map), MAP_NUM(map), -1, (x), (y))

/* TODO:
 * - RUN(...).
 * - NAME("string") (equivalent to a billion 'SELECT's).
 * - SKIP_TEXT.
 * - CURSOR (SELECT without the A press)?
 * - SELECTABLE (SELECT that only waits for the option to be available,
 *   useful as a way to wait for a UI to have loaded).
 * - SAVE_AND_RELOAD. */

#define DELAY(frames) InGameTest_PushCommand(__LINE__, IGT_OP_DELAY, ARG_16, frames, ARG_END)
#define PRESS_KEYS(keys) InGameTest_PushCommand(__LINE__, IGT_OP_PRESS_KEYS, ARG_16, keys, ARG_END)
#define HOLD_KEYS(keys, frames) InGameTest_PushCommand(__LINE__, IGT_OP_HOLD_KEYS, ARG_16, keys, ARG_8, frames, ARG_END)
#define WAIT_FADE_IN InGameTest_PushCommand(__LINE__, IGT_OP_WAIT_FADE_IN, ARG_END)

#define SELECT(selector) InGameTest_PushCommand(__LINE__, IGT_OP_MENU_SELECT, ARG_32, MAYBE_COMPOUND_STRING(selector), ARG_END)
#define PAGE(selector) InGameTest_PushCommand(__LINE__, IGT_OP_MENU_PAGE, ARG_32, MAYBE_COMPOUND_STRING(selector), ARG_END)
#define QUANTITY(n) InGameTest_PushCommand(__LINE__, IGT_OP_MENU_QUANTITY, ARG_16, n, ARG_END)

#define FACE(...) RECURSIVELY(R_FOR_EACH(_FACE, __VA_ARGS__))
#define _FACE(direction) CAT(FACE_, direction);
#define FACE_DOWN InGameTest_PushCommand(__LINE__, IGT_OP_OW_FACE_DIRECTION, ARG_8, DIR_SOUTH, ARG_END)
#define FACE_UP InGameTest_PushCommand(__LINE__, IGT_OP_OW_FACE_DIRECTION, ARG_8, DIR_NORTH, ARG_END)
#define FACE_LEFT InGameTest_PushCommand(__LINE__, IGT_OP_OW_FACE_DIRECTION, ARG_8, DIR_WEST, ARG_END)
#define FACE_RIGHT InGameTest_PushCommand(__LINE__, IGT_OP_OW_FACE_DIRECTION, ARG_8, DIR_EAST, ARG_END)

#define WALK(...) RECURSIVELY(R_FOR_EACH(_WALK, __VA_ARGS__))
#define _WALK(direction) CAT(WALK_, direction);
#define WALK_DOWN InGameTest_PushCommand(__LINE__, IGT_OP_OW_WALK_SOUTH, ARG_END)
#define WALK_UP InGameTest_PushCommand(__LINE__, IGT_OP_OW_WALK_NORTH, ARG_END)
#define WALK_LEFT InGameTest_PushCommand(__LINE__, IGT_OP_OW_WALK_WEST, ARG_END)
#define WALK_RIGHT InGameTest_PushCommand(__LINE__, IGT_OP_OW_WALK_EAST, ARG_END)

#define INTERACT \
    for (bool32 _once = TRUE; \
         _once && (InGameTest_PushCommand(__LINE__, IGT_OP_OW_INTERACT_BEGIN, ARG_END), TRUE); \
         InGameTest_PushCommand(__LINE__, IGT_OP_OW_INTERACT_END, ARG_END), _once = FALSE)

#define START_MENU \
    for (bool32 _once = TRUE; \
         _once && (InGameTest_PushCommand(__LINE__, IGT_OP_OW_START_MENU_BEGIN, ARG_END), TRUE); \
         InGameTest_PushCommand(__LINE__, IGT_OP_OW_START_MENU_END, ARG_END), _once = FALSE)

#define DEBUG_MENU \
    for (bool32 _once = TRUE; \
         _once && (InGameTest_PushCommand(__LINE__, IGT_OP_DEBUG_MENU_BEGIN, ARG_END), TRUE); \
         InGameTest_PushCommand(__LINE__, IGT_OP_DEBUG_MENU_END, ARG_END), _once = FALSE)

#define BATTLE \
    for (bool32 _once = TRUE; \
         _once && (InGameTest_PushCommand(__LINE__, IGT_OP_OW_BATTLE_BEGIN, ARG_END), TRUE); \
         InGameTest_PushCommand(__LINE__, IGT_OP_OW_BATTLE_END, ARG_END), _once = FALSE)

#endif
