#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(MoveHasAdditionalEffect(MOVE_SAND_ATTACK, STAT_CHANGE_EFFECT_MINUS));
    ASSUME(MoveHasAdditionalEffect(MOVE_SANDSTORM, MOVE_EFFECT_SANDSTORM));
    ASSUME(GetMoveAccuracy(MOVE_DRAGON_RUSH) == 75);
}

SINGLE_BATTLE_TEST("Accuracy Stacking: Bright Powder, Sand Veil, Hustle, -1 accuracy, Dragon Rush (Bright Powder pop-up)")
{
    PASSES_RANDOMLY(1, 10, RNG_MISS_CAUSE); // 10:20:20:25:25
    GIVEN {
        PLAYER(SPECIES_SANDSHREW) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SAND_VEIL); }
        OPPONENT(SPECIES_FLAPPLE) { Ability(ABILITY_HUSTLE); }
    } WHEN {
        TURN { MOVE(player, MOVE_SAND_ATTACK); MOVE(opponent, MOVE_SANDSTORM); }
        TURN { MOVE(opponent, MOVE_DRAGON_RUSH, hit: FALSE); }
    } SCENE {
        ITEM_POPUP(player, ITEM_BRIGHT_POWDER);
        NONE_OF { HP_BAR(player); }
    }
}

SINGLE_BATTLE_TEST("Accuracy Stacking: Bright Powder, Sand Veil, Hustle, -1 accuracy, Dragon Rush (Sand Veil pop-up)")
{
    PASSES_RANDOMLY(1, 5, RNG_MISS_CAUSE); // 10:20:20:25:25
    GIVEN {
        PLAYER(SPECIES_SANDSHREW) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SAND_VEIL); }
        OPPONENT(SPECIES_FLAPPLE) { Ability(ABILITY_HUSTLE); }
    } WHEN {        TURN { MOVE(player, MOVE_SAND_ATTACK); MOVE(opponent, MOVE_SANDSTORM); }

        TURN { MOVE(opponent, MOVE_DRAGON_RUSH, hit: FALSE); }
    } SCENE {
        ABILITY_POPUP(player, ABILITY_SAND_VEIL);
        NONE_OF { HP_BAR(player); }
    }
}

SINGLE_BATTLE_TEST("Accuracy Stacking: Bright Powder, Sand Veil, Hustle, -1 accuracy, Dragon Rush (Hustle pop-up)")
{
    PASSES_RANDOMLY(1, 5, RNG_MISS_CAUSE); // 10:20:20:25:25
    GIVEN {
        PLAYER(SPECIES_SANDSHREW) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SAND_VEIL); }
        OPPONENT(SPECIES_FLAPPLE) { Ability(ABILITY_HUSTLE); }
    } WHEN {
        TURN { MOVE(player, MOVE_SAND_ATTACK); MOVE(opponent, MOVE_SANDSTORM); }
        TURN { MOVE(opponent, MOVE_DRAGON_RUSH, hit: FALSE); }
    } SCENE {
        ABILITY_POPUP(opponent, ABILITY_HUSTLE);
        NONE_OF { HP_BAR(player); }
    }
}

SINGLE_BATTLE_TEST("Accuracy Stacking: Bright Powder, Sand Veil, Hustle, -1 accuracy, Dragon Rush (no pop-up)")
{
    PASSES_RANDOMLY(1, 2, RNG_MISS_CAUSE); // 10:20:20:25:25
    GIVEN {
        PLAYER(SPECIES_SANDSHREW) { Item(ITEM_BRIGHT_POWDER); Ability(ABILITY_SAND_VEIL); }
        OPPONENT(SPECIES_FLAPPLE) { Ability(ABILITY_HUSTLE); }
    } WHEN {
        TURN { MOVE(player, MOVE_SAND_ATTACK); MOVE(opponent, MOVE_SANDSTORM); }
        TURN { MOVE(opponent, MOVE_DRAGON_RUSH, hit: FALSE); }
    } SCENE {
        NONE_OF {
            ITEM_POPUP(player, ITEM_BRIGHT_POWDER);
            ABILITY_POPUP(player, ABILITY_SAND_VEIL);
            ABILITY_POPUP(opponent, ABILITY_HUSTLE);
            HP_BAR(player);
        }
    }
}
