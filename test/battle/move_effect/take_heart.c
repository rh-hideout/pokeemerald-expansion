#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(GetMoveEffect(MOVE_TAKE_HEART) == EFFECT_TAKE_HEART);
    ASSUME_STAT_CHANGE(MOVE_TAKE_HEART, spAtk: +1, spDef: +1);
}

SINGLE_BATTLE_TEST("Take Heart increases Sp. Atk and Sp. Def by one stage")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(player, MOVE_TAKE_HEART); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_TAKE_HEART, player);
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, player);
    } THEN {
        EXPECT_EQ(player->statStages[STAT_SPATK], DEFAULT_STAT_STAGE + 1);
        EXPECT_EQ(player->statStages[STAT_SPDEF], DEFAULT_STAT_STAGE + 1);
    }
}

SINGLE_BATTLE_TEST("Take Heart does not print cure messages for a healthy user")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(player, MOVE_TAKE_HEART); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_TAKE_HEART, player);
        NOT MESSAGE("Wobbuffet was cured of paralysis!");
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, player);
    } THEN {
        EXPECT_EQ(player->status1, 0);
    }
}

SINGLE_BATTLE_TEST("Take Heart cures status conditions")
{
    u32 status1;

    PARAMETRIZE { status1 = STATUS1_POISON; }
    PARAMETRIZE { status1 = STATUS1_BURN; }
    PARAMETRIZE { status1 = STATUS1_PARALYSIS; }
    PARAMETRIZE { status1 = STATUS1_TOXIC_POISON; }
    PARAMETRIZE { status1 = STATUS1_FROSTBITE; }

    GIVEN {
        PLAYER(SPECIES_WOBBUFFET) { Status1(status1); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        switch (status1)
        {
            case STATUS1_PARALYSIS:
                TURN { MOVE(player, MOVE_TAKE_HEART, WITH_RNG(RNG_PARALYSIS, FALSE)); }
                break;
            default:
                TURN { MOVE(player, MOVE_TAKE_HEART); }
        }
    } SCENE {
        STATUS_ICON(player, none: TRUE);
        switch (status1)
        {
            case STATUS1_POISON:
                MESSAGE("Wobbuffet was cured of its poisoning!");
                break;
            case STATUS1_BURN:
                MESSAGE("Wobbuffet's burn was cured!");
                break;
            case STATUS1_PARALYSIS:
                MESSAGE("Wobbuffet was cured of paralysis!");
                break;
            case STATUS1_TOXIC_POISON:
                MESSAGE("Wobbuffet was cured of its poisoning!");
                break;
            case STATUS1_FROSTBITE:
                MESSAGE("Wobbuffet's frostbite was cured!");
                break;
        }
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, player);
    }
}

SINGLE_BATTLE_TEST("Take Heart cures status even when Sp. Atk and Sp. Def are maximized")
{
    GIVEN {
        ASSUME_STAT_CHANGE(MOVE_CALM_MIND, spAtk: +1, spDef: +1);
        PLAYER(SPECIES_WOBBUFFET) { Status1(STATUS1_PARALYSIS); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        for (u32 i = 0; i < 6; i++)
            TURN { MOVE(player, MOVE_CALM_MIND, WITH_RNG(RNG_PARALYSIS, FALSE)); }
        TURN { MOVE(player, MOVE_TAKE_HEART, WITH_RNG(RNG_PARALYSIS, FALSE)); }
    } SCENE {
        for (u32 i = 0; i < 6; i++)
        {
            ANIMATION(ANIM_TYPE_MOVE, MOVE_CALM_MIND, player);
            ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, player);
        }
        ANIMATION(ANIM_TYPE_MOVE, MOVE_TAKE_HEART, player);
        STATUS_ICON(player, none: TRUE);
        NOT ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, player);
    } THEN {
        EXPECT_EQ(player->status1, 0);
        EXPECT_EQ(player->statStages[STAT_SPATK], MAX_STAT_STAGE);
        EXPECT_EQ(player->statStages[STAT_SPDEF], MAX_STAT_STAGE);
    }
}

SINGLE_BATTLE_TEST("Take Heart cures sleep when used by Sleep Talk")
{
    GIVEN {
        ASSUME(GetMoveEffect(MOVE_SPORE) == EFFECT_NON_VOLATILE_STATUS);
        ASSUME(GetMoveNonVolatileStatus(MOVE_SPORE) == MOVE_EFFECT_SLEEP);
        ASSUME(GetMoveEffect(MOVE_SLEEP_TALK) == EFFECT_SLEEP_TALK);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET) { Moves(MOVE_SLEEP_TALK, MOVE_TAKE_HEART); }
    } WHEN {
        TURN { MOVE(player, MOVE_SPORE); MOVE(opponent, MOVE_SLEEP_TALK); }
    } SCENE {
        MESSAGE("Wobbuffet used Spore!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SPORE, player);
        ANIMATION(ANIM_TYPE_STATUS, B_ANIM_STATUS_SLP, opponent);
        MESSAGE("The opposing Wobbuffet fell asleep!");
        MESSAGE("The opposing Wobbuffet used Sleep Talk!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SLEEP_TALK, opponent);
        MESSAGE("The opposing Wobbuffet used Take Heart!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_TAKE_HEART, opponent);
        STATUS_ICON(opponent, none: TRUE);
        MESSAGE("The opposing Wobbuffet woke up!");
    }
}
