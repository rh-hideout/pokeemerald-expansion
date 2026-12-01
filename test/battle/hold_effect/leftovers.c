#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(gItemsInfo[ITEM_LEFTOVERS].holdEffect == HOLD_EFFECT_LEFTOVERS);
}

SINGLE_BATTLE_TEST("Leftovers recovers 1/16th HP at end of turn")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET) { MaxHP(100); HP(1); Item(ITEM_LEFTOVERS); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN {}
    } SCENE {
        s32 maxHP = GetMonData(&PLAYER_PARTY[0], MON_DATA_MAX_HP);
        NOT ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_HELD_ITEM_EFFECT, player); // Plastic Ox: no held-item animation for the per-turn heal
        MESSAGE("Wobbuffet restored a little HP using its Leftovers!");
        HP_BAR(player, damage: -maxHP / 16);
    }
}

SINGLE_BATTLE_TEST("Leftovers prints its message only the first time since switching in (B_QUIET_REPEAT_RESIDUALS)")
{
    GIVEN {
        WITH_CONFIG(B_QUIET_REPEAT_RESIDUALS, TRUE);
        PLAYER(SPECIES_WOBBUFFET) { MaxHP(160); HP(1); Item(ITEM_LEFTOVERS); }
        PLAYER(SPECIES_WYNAUT);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN {}
        TURN {}
        TURN { SWITCH(player, 1); }
        TURN { SWITCH(player, 0); }
    } SCENE {
        MESSAGE("Wobbuffet restored a little HP using its Leftovers!");
        HP_BAR(player, damage: -10);
        NOT MESSAGE("Wobbuffet restored a little HP using its Leftovers!");
        HP_BAR(player, damage: -10);
        // Switching back in announces it again
        MESSAGE("Wobbuffet restored a little HP using its Leftovers!");
        HP_BAR(player, damage: -10);
    }
}

SINGLE_BATTLE_TEST("Leftovers does nothing if max HP")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET) { Item(ITEM_LEFTOVERS); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN {}
    } SCENE {
        NONE_OF {
            ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_HELD_ITEM_EFFECT, player);
            MESSAGE("Wobbuffet restored a little HP using its Leftovers!");
            HP_BAR(player);
        }
    }
}

SINGLE_BATTLE_TEST("Leftovers does nothing if Heal Block applies")
{
    GIVEN {
        ASSUME(B_HEAL_BLOCKING >= GEN_5); // Plastic Ox runs GEN_3, where Heal Block does not stop Leftovers
        PLAYER(SPECIES_WOBBUFFET) { MaxHP(100); HP(1); Item(ITEM_LEFTOVERS); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_HEAL_BLOCK); }
    } SCENE {
        NONE_OF {
            ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_HELD_ITEM_EFFECT, player);
            MESSAGE("Wobbuffet restored a little HP using its Leftovers!");
            HP_BAR(player);
        }
    }
}
