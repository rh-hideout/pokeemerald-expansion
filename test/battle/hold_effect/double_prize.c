#include "global.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("Amulet Coin doubles prize money when held by a benched party member")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET);
        PLAYER(SPECIES_WYNAUT) { Item(ITEM_AMULET_COIN); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(player, MOVE_SPLASH); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SPLASH, player);
    } THEN {
        EXPECT_EQ(gBattleStruct->moneyMultiplier, 2);
        EXPECT(gBattleStruct->moneyMultiplierItem);
    }
}
