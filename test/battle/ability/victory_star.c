#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(GetMoveAccuracy(MOVE_CRUSH_CLAW) == 95);
}

SINGLE_BATTLE_TEST("Victory Star raises the accuracy of the user")
{
    PASSES_RANDOMLY(100, 100, RNG_ACCURACY);
    GIVEN {
        PLAYER(SPECIES_VICTINI) { Ability(ABILITY_VICTORY_STAR); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(player, MOVE_CRUSH_CLAW); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_CRUSH_CLAW, player);
        HP_BAR(opponent);
    }
}

DOUBLE_BATTLE_TEST("Victory Star raises the accuracy of an ally")
{
    PASSES_RANDOMLY(100, 100, RNG_ACCURACY);
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET);
        PLAYER(SPECIES_VICTINI) { Ability(ABILITY_VICTORY_STAR); }
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(playerLeft, MOVE_CRUSH_CLAW, target: opponentLeft); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_CRUSH_CLAW, playerLeft);
        HP_BAR(opponentLeft);
    }
}

DOUBLE_BATTLE_TEST("Victory Star is not Mold Breaker ignored by ally")
{
    PASSES_RANDOMLY(100, 100, RNG_ACCURACY);
    GIVEN {
        PLAYER(SPECIES_PINSIR) { Ability(ABILITY_MOLD_BREAKER); }
        PLAYER(SPECIES_VICTINI) { Ability(ABILITY_VICTORY_STAR); }
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(playerLeft, MOVE_CRUSH_CLAW, target: opponentLeft); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_CRUSH_CLAW, playerLeft);
        HP_BAR(opponentLeft);
    }
}
