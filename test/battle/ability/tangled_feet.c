#include "global.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("Tangled Feet increases evasion while confused")
{
    PASSES_RANDOMLY(1, 2, RNG_ACCURACY);
    GIVEN {
        ASSUME(GetMoveAccuracy(MOVE_POUND) == 100);
        PLAYER(SPECIES_PIDGEOT) { Item(ITEM_BERSERK_GENE); Ability(ABILITY_TANGLED_FEET); }
        OPPONENT(SPECIES_WOBBUFFET) {};
    } WHEN {
        TURN { MOVE(opponent, MOVE_POUND); }
    } SCENE {
        ABILITY_POPUP(player, ABILITY_TANGLED_FEET);
        NONE_OF { HP_BAR(player); }
    }
}
