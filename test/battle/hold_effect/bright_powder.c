#include "global.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("Bright Powder increases evasion")
{
    PASSES_RANDOMLY(1, 10, RNG_ACCURACY);
    GIVEN {
        ASSUME(GetMoveAccuracy(MOVE_POUND) == 100);
        PLAYER(SPECIES_WOBBUFFET) { Item(ITEM_BRIGHT_POWDER); }
        OPPONENT(SPECIES_WOBBUFFET) {};
    } WHEN {
        TURN { MOVE(opponent, MOVE_POUND); }
    } SCENE {
        ITEM_POPUP(player, ITEM_BRIGHT_POWDER);
        NONE_OF { HP_BAR(player); }
    }
}
