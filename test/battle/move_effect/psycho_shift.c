#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(GetMoveEffect(MOVE_PSYCHO_SHIFT) == EFFECT_PSYCHO_SHIFT);
}

SINGLE_BATTLE_TEST("Psycho Shift burn is blocked by Substitute unless the user has Infiltrator")
{
    enum Ability ability;

    PARAMETRIZE { ability = ABILITY_CLEAR_BODY;  }
    PARAMETRIZE { ability = ABILITY_INFILTRATOR; }

    GIVEN {
        ASSUME(GetMoveEffect(MOVE_SUBSTITUTE) == EFFECT_SUBSTITUTE);
        PLAYER(SPECIES_DRAGAPULT) { Ability(ability); Status1(STATUS1_BURN); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_SUBSTITUTE); MOVE(player, MOVE_PSYCHO_SHIFT); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SUBSTITUTE, opponent);
        if (ability == ABILITY_INFILTRATOR)
        {
            ANIMATION(ANIM_TYPE_MOVE, MOVE_PSYCHO_SHIFT, player);
            STATUS_ICON(opponent, burn: TRUE);
            STATUS_ICON(player, none: TRUE);
        }
        else
        {
            NONE_OF {
                ANIMATION(ANIM_TYPE_MOVE, MOVE_PSYCHO_SHIFT, player);
                STATUS_ICON(opponent, burn: TRUE);
            }
        }
    } THEN {
        if (ability == ABILITY_INFILTRATOR)
        {
            EXPECT_EQ(player->status1, STATUS1_NONE);
            EXPECT_EQ(opponent->status1, STATUS1_BURN);
        }
        else
        {
            EXPECT_EQ(player->status1, STATUS1_BURN);
            EXPECT_EQ(opponent->status1, STATUS1_NONE);
        }
    }
}

SINGLE_BATTLE_TEST("Psycho Shift burn is blocked by Safeguard unless the user has Infiltrator")
{
    enum Ability ability;

    PARAMETRIZE { ability = ABILITY_CLEAR_BODY;  }
    PARAMETRIZE { ability = ABILITY_INFILTRATOR; }

    GIVEN {
        ASSUME(GetMoveEffect(MOVE_SAFEGUARD) == EFFECT_SAFEGUARD);
        PLAYER(SPECIES_DRAGAPULT) { Ability(ability); Status1(STATUS1_BURN); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_SAFEGUARD); MOVE(player, MOVE_PSYCHO_SHIFT); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SAFEGUARD, opponent);
        if (ability == ABILITY_INFILTRATOR)
        {
            ANIMATION(ANIM_TYPE_MOVE, MOVE_PSYCHO_SHIFT, player);
            STATUS_ICON(opponent, burn: TRUE);
            STATUS_ICON(player, none: TRUE);
        }
        else
        {
            NONE_OF {
                ANIMATION(ANIM_TYPE_MOVE, MOVE_PSYCHO_SHIFT, player);
                STATUS_ICON(opponent, burn: TRUE);
            }
        }
    } THEN {
        if (ability == ABILITY_INFILTRATOR)
        {
            EXPECT_EQ(player->status1, STATUS1_NONE);
            EXPECT_EQ(opponent->status1, STATUS1_BURN);
        }
        else
        {
            EXPECT_EQ(player->status1, STATUS1_BURN);
            EXPECT_EQ(opponent->status1, STATUS1_NONE);
        }
    }
}

SINGLE_BATTLE_TEST("Psycho Shift triggers Synchronize before curing the user (Gen5+)")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET) { Status1(STATUS1_BURN); }
        OPPONENT(SPECIES_ABRA) { Ability(ABILITY_SYNCHRONIZE); }
    } WHEN {
        TURN { MOVE(player, MOVE_PSYCHO_SHIFT); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_PSYCHO_SHIFT, player);
        STATUS_ICON(opponent, burn: TRUE);
        STATUS_ICON(player, none: TRUE);
    } THEN {
        EXPECT_EQ(player->status1, STATUS1_NONE);
        EXPECT_EQ(opponent->status1, STATUS1_BURN);
    }
}

DOUBLE_BATTLE_TEST("Psycho Shift does not Synchronize status to the previous status inflicter")
{
    GIVEN {
        ASSUME(GetMoveEffect(MOVE_WILL_O_WISP) == EFFECT_NON_VOLATILE_STATUS);
        ASSUME(GetMoveNonVolatileStatus(MOVE_WILL_O_WISP) == MOVE_EFFECT_BURN);
        PLAYER(SPECIES_WOBBUFFET);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_ABRA) { Ability(ABILITY_SYNCHRONIZE); }
    } WHEN {
        TURN { MOVE(opponentLeft, MOVE_WILL_O_WISP, target: playerLeft); }
        TURN { MOVE(playerLeft, MOVE_PSYCHO_SHIFT, target: opponentRight); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_WILL_O_WISP, opponentLeft);
        STATUS_ICON(playerLeft, burn: TRUE);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_PSYCHO_SHIFT, playerLeft);
        STATUS_ICON(opponentRight, burn: TRUE);
        NOT STATUS_ICON(opponentLeft, burn: TRUE);
        STATUS_ICON(playerLeft, none: TRUE);
    } THEN {
        EXPECT_EQ(playerLeft->status1, STATUS1_NONE);
        EXPECT_EQ(playerRight->status1, STATUS1_NONE);
        EXPECT_EQ(opponentLeft->status1, STATUS1_NONE);
        EXPECT_EQ(opponentRight->status1, STATUS1_BURN);
    }
}

TO_DO_BATTLE_TEST("TODO: Write Psycho Shift (Move Effect) test titles")
