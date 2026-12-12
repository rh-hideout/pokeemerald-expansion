#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(MoveHasAdditionalEffectSelf(MOVE_ORDER_UP, MOVE_EFFECT_ORDER_UP));
}

DOUBLE_BATTLE_TEST("Order Up boosts stats depending on the form of Tatsugiri swallowed by Dondozo")
{
    enum Species species;

    PARAMETRIZE { species = SPECIES_TATSUGIRI_CURLY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_DROOPY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_STRETCHY; }

    GIVEN {
        PLAYER(species) { Ability(ABILITY_COMMANDER); }
        PLAYER(SPECIES_DONDOZO) {}
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(playerRight, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_COMMANDER);
        MESSAGE("Tatsugiri was swallowed by Dondozo and became Dondozo's commander!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_ORDER_UP, playerRight);
        switch (species)
        {
            case SPECIES_TATSUGIRI_CURLY:
                MESSAGE("Dondozo's Attack rose!");
                break;
            case SPECIES_TATSUGIRI_DROOPY:
                MESSAGE("Dondozo's Defense rose!");
                break;
            case SPECIES_TATSUGIRI_STRETCHY:
                MESSAGE("Dondozo's Speed rose!");
                break;
            default:
                break;
        }
    }
}

DOUBLE_BATTLE_TEST("Order Up boosts stats if the previously Commanding Tatsugiri faints (Gen9)")
{
    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_9);
        PLAYER(SPECIES_TATSUGIRI) { Ability(ABILITY_COMMANDER); HP(1); Item(ITEM_STICKY_BARB); }
        PLAYER(SPECIES_DONDOZO) {}
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN {}
        TURN { MOVE(playerRight, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_COMMANDER);
        MESSAGE("Tatsugiri was swallowed by Dondozo and became Dondozo's commander!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_ORDER_UP, playerRight);
    } THEN {
        EXPECT_EQ(playerRight->statStages[STAT_ATK], DEFAULT_STAT_STAGE + 3);
    }
}

DOUBLE_BATTLE_TEST("Order Up does not boost stats if the previously Commanding Tatsugiri faints (Champions)")
{
    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_CHAMPIONS);
        PLAYER(SPECIES_TATSUGIRI) { Ability(ABILITY_COMMANDER); HP(1); Item(ITEM_STICKY_BARB); }
        PLAYER(SPECIES_DONDOZO) {}
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN {}
        TURN { MOVE(playerRight, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_COMMANDER);
        MESSAGE("Tatsugiri was swallowed by Dondozo and became Dondozo's commander!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_ORDER_UP, playerRight);
    } THEN {
        EXPECT_EQ(playerRight->statStages[STAT_ATK], DEFAULT_STAT_STAGE + 2);
    }
}
