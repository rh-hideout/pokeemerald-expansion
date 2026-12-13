#include "global.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("Special Order raises Sp. Atk by one stage")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_TATSUGIRI) { Item(ITEM_TATSUGIRINITE); }
    } WHEN {
        TURN { MOVE(opponent, MOVE_CELEBRATE, gimmick: GIMMICK_MEGA); }
    } SCENE {
        ABILITY_POPUP(opponent, ABILITY_SPECIAL_ORDER);
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, opponent);
        MESSAGE("The opposing Tatsugiri's Sp. Atk rose!");
    } THEN {
        EXPECT_EQ(opponent->statStages[STAT_SPATK], DEFAULT_STAT_STAGE + 1);
    }
}

SINGLE_BATTLE_TEST("Special Order can activate when Skill Swapped to another Pokémon")
{
    GIVEN {
        ASSUME(GetMoveEffect(MOVE_SKILL_SWAP) == EFFECT_SKILL_SWAP);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_TATSUGIRI) { Item(ITEM_TATSUGIRINITE); }
    } WHEN {
        TURN {
            MOVE(opponent, MOVE_CELEBRATE, gimmick: GIMMICK_MEGA);
            MOVE(player, MOVE_SKILL_SWAP);
        }
    } SCENE {
        ABILITY_POPUP(opponent, ABILITY_SPECIAL_ORDER);
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, opponent);
        MESSAGE("The opposing Tatsugiri's Sp. Atk rose!");
        ABILITY_POPUP(player, ABILITY_SPECIAL_ORDER);
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, player);
        MESSAGE("Wobbuffet's Sp. Atk rose!");
    } THEN {
        EXPECT_EQ(player->statStages[STAT_SPATK], DEFAULT_STAT_STAGE + 1);
        EXPECT_EQ(opponent->statStages[STAT_SPATK], DEFAULT_STAT_STAGE + 1);
    }
}
