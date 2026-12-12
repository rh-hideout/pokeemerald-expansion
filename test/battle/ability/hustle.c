#include "global.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("Hustle lowers the accuracy of physical moves")
{
    PASSES_RANDOMLY(1, 5, RNG_ACCURACY);
    GIVEN {
        ASSUME(GetMoveAccuracy(MOVE_POUND) == 100);
        PLAYER(SPECIES_FLAPPLE) { Ability(ABILITY_HUSTLE); }
        OPPONENT(SPECIES_WOBBUFFET) {};
    } WHEN {
        TURN { MOVE(player, MOVE_POUND); }
    } SCENE {
        ABILITY_POPUP(player, ABILITY_HUSTLE);
        NONE_OF { HP_BAR(player); }
    }
}
