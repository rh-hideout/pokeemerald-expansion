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

SINGLE_BATTLE_TEST("Bright Powder stacks with Sand Veil (Bright Powder popup)")
{
    PASSES_RANDOMLY(8, 100, RNG_ACCURACY);
    GIVEN {
        ASSUME(GetMoveAccuracy(MOVE_POUND) == 100);
        PLAYER(SPECIES_SANDSHREW) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SAND_VEIL); }
        OPPONENT(SPECIES_TYRANITAR) { Ability(ABILITY_SAND_STREAM); }
    } WHEN {
        TURN { MOVE(opponent, MOVE_POUND); }
    } SCENE {
        ITEM_POPUP(player, ITEM_BRIGHT_POWDER);
        NONE_OF { HP_BAR(player); }
    }
}

SINGLE_BATTLE_TEST("Bright Powder stacks with Sand Veil (Sand Veil popup)")
{
    PASSES_RANDOMLY(1, 5, RNG_ACCURACY);
    GIVEN {
        ASSUME(GetMoveAccuracy(MOVE_POUND) == 100);
        PLAYER(SPECIES_SANDSHREW) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SAND_VEIL); }
        OPPONENT(SPECIES_TYRANITAR) { Ability(ABILITY_SAND_STREAM); }
    } WHEN {
        TURN { MOVE(opponent, MOVE_POUND); }
    } SCENE {
        ABILITY_POPUP(player, ABILITY_SAND_VEIL);
        NONE_OF { HP_BAR(player); }
    }
}

SINGLE_BATTLE_TEST("Bright Powder stacks with Snow Cloak (Bright Powder popup)")
{
    PASSES_RANDOMLY(8, 100, RNG_ACCURACY);
    GIVEN {
        ASSUME(GetMoveAccuracy(MOVE_POUND) == 100);
        PLAYER(SPECIES_GLACEON) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SNOW_CLOAK); }
        OPPONENT(SPECIES_ABOMASNOW) { Ability(ABILITY_SNOW_WARNING); }
    } WHEN {
        TURN { MOVE(opponent, MOVE_POUND); }
    } SCENE {
        ITEM_POPUP(player, ITEM_BRIGHT_POWDER);
        NONE_OF { HP_BAR(player); }
    }
}

SINGLE_BATTLE_TEST("Bright Powder stacks with Snow Cloak (Snow Cloak popup)")
{
    PASSES_RANDOMLY(1, 5, RNG_ACCURACY);
    GIVEN {
        ASSUME(GetMoveAccuracy(MOVE_POUND) == 100);
        PLAYER(SPECIES_GLACEON) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SNOW_CLOAK); }
        OPPONENT(SPECIES_ABOMASNOW) { Ability(ABILITY_SNOW_WARNING); }
    } WHEN {
        TURN { MOVE(opponent, MOVE_POUND); }
    } SCENE {
        ABILITY_POPUP(player, ABILITY_SNOW_CLOAK);
        NONE_OF { HP_BAR(player); }
    }
}
