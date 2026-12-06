#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(GetMoveEffect(MOVE_PAIN_SPLIT) == EFFECT_PAIN_SPLIT);
}

SINGLE_BATTLE_TEST("Pain Split averages HP without healing Shedinja above 1 HP")
{
    u32 targetHP;

    PARAMETRIZE { targetHP = 100; }
    PARAMETRIZE { targetHP = 101; }
    PARAMETRIZE { targetHP = 1; }

    GIVEN {
        PLAYER(SPECIES_SHEDINJA) { Ability(ABILITY_WONDER_GUARD); }
        OPPONENT(SPECIES_WOBBUFFET) { HP(targetHP); MaxHP(200); }
    } WHEN {
        TURN { MOVE(player, MOVE_PAIN_SPLIT); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_PAIN_SPLIT, player);
        HP_BAR(opponent);
    } THEN {
        EXPECT_EQ(player->hp, 1);
        EXPECT_EQ(opponent->hp, (targetHP + 1) / 2);
    }
}

TO_DO_BATTLE_TEST("TODO: Write Pain Split (Move Effect) test titles")
