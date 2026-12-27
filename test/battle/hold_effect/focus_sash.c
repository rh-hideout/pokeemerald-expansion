#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(GetItemHoldEffect(ITEM_FOCUS_SASH) == HOLD_EFFECT_FOCUS_SASH);
}

SINGLE_BATTLE_TEST("Focus Sash protects Shedinja once and is consumed even at 1 HP")
{
    u32 hits;

    PARAMETRIZE { hits = 1; }
    PARAMETRIZE { hits = 2; }

    GIVEN {
        ASSUME(GetMoveType(MOVE_EMBER) == TYPE_FIRE);
        PLAYER(SPECIES_SHEDINJA) { Ability(ABILITY_WONDER_GUARD); Item(ITEM_FOCUS_SASH); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_EMBER, secondaryEffect: FALSE); }
        if (hits == 2)
            TURN { MOVE(opponent, MOVE_EMBER, secondaryEffect: FALSE); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, opponent);
        if (hits == 2) {
            ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, opponent);
            HP_BAR(player);
        }
    } THEN {
        EXPECT_EQ(player->hp, hits == 1 ? 1 : 0);
        EXPECT_EQ(player->item, ITEM_NONE);
    }
}

SINGLE_BATTLE_TEST("Focus Sash does not protect Shedinja from sandstorm damage")
{
    GIVEN {
        ASSUME(GetMoveEffect(MOVE_SANDSTORM) == EFFECT_WEATHER);
        ASSUME(GetMoveWeatherType(MOVE_SANDSTORM) == BATTLE_WEATHER_SANDSTORM);
        PLAYER(SPECIES_SHEDINJA) { Ability(ABILITY_WONDER_GUARD); Item(ITEM_FOCUS_SASH); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_SANDSTORM); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SANDSTORM, opponent);
        HP_BAR(player);
    } THEN {
        EXPECT_EQ(player->hp, 0);
        EXPECT_EQ(player->item, ITEM_FOCUS_SASH);
    }
}

TO_DO_BATTLE_TEST("TODO: Write Focus Sash (Hold Effect) test titles")
