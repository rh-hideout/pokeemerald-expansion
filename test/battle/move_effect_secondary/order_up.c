#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(MoveHasAdditionalEffectSelf(MOVE_ORDER_UP, MOVE_EFFECT_ORDER_UP));
}

DOUBLE_BATTLE_TEST("Order Up increases a stat based on Tatsugiri's form")
{
    enum Species species = SPECIES_NONE;
    PARAMETRIZE { species = SPECIES_TATSUGIRI_CURLY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_DROOPY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_STRETCHY; }

    GIVEN {
        PLAYER(species) { Ability(ABILITY_COMMANDER); }
        PLAYER(SPECIES_DONDOZO);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_VOLBEAT) { Ability(ABILITY_PRANKSTER); }
    } WHEN {
        TURN { MOVE(opponentRight, MOVE_HAZE); MOVE(playerRight, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_COMMANDER);
        MESSAGE("Tatsugiri was swallowed by Dondozo and became Dondozo's commander!");
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerRight);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_HAZE, opponentRight); // Remove previous stat boosts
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
    } THEN {
        switch (species)
        {
        case SPECIES_TATSUGIRI_CURLY:
            EXPECT_EQ(playerRight->statStages[STAT_ATK], DEFAULT_STAT_STAGE + 1);
            break;
        case SPECIES_TATSUGIRI_DROOPY:
            EXPECT_EQ(playerRight->statStages[STAT_DEF], DEFAULT_STAT_STAGE + 1);
            break;
        case SPECIES_TATSUGIRI_STRETCHY:
            EXPECT_EQ(playerRight->statStages[STAT_SPEED], DEFAULT_STAT_STAGE + 1);
            break;
        default:
            break;
        }
    }
}

DOUBLE_BATTLE_TEST("Order Up increases a stat based on Tatsugiri's form even if Tatsugiri fainted inside Dondozo (Gen9)")
{
    enum Species species = SPECIES_NONE;
    PARAMETRIZE { species = SPECIES_TATSUGIRI_CURLY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_DROOPY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_STRETCHY; }

    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_9);
        PLAYER(species) { HP(1); Status1(STATUS1_POISON); Ability(ABILITY_COMMANDER); }
        PLAYER(SPECIES_DONDOZO);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_VOLBEAT) { Ability(ABILITY_PRANKSTER); }
    } WHEN {
        TURN {}
        TURN { MOVE(opponentRight, MOVE_HAZE); MOVE(playerRight, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_COMMANDER);
        MESSAGE("Tatsugiri was swallowed by Dondozo and became Dondozo's commander!");
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerRight);
        MESSAGE("Tatsugiri was hurt by its poisoning!");
        MESSAGE("Tatsugiri fainted!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_HAZE, opponentRight); // Remove previous stat boosts
        ANIMATION(ANIM_TYPE_MOVE, MOVE_ORDER_UP, playerRight);
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerRight);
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
    } THEN {
        switch (species)
        {
        case SPECIES_TATSUGIRI_CURLY:
            EXPECT_EQ(playerRight->statStages[STAT_ATK], DEFAULT_STAT_STAGE + 1);
            break;
        case SPECIES_TATSUGIRI_DROOPY:
            EXPECT_EQ(playerRight->statStages[STAT_DEF], DEFAULT_STAT_STAGE + 1);
            break;
        case SPECIES_TATSUGIRI_STRETCHY:
            EXPECT_EQ(playerRight->statStages[STAT_SPEED], DEFAULT_STAT_STAGE + 1);
            break;
        default:
            break;
        }
    }
}

DOUBLE_BATTLE_TEST("Order Up does not increase a stat if Tatsugiri fainted inside Dondozo (Champions)")
{
    enum Species species = SPECIES_NONE;
    PARAMETRIZE { species = SPECIES_TATSUGIRI_CURLY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_DROOPY; }
    PARAMETRIZE { species = SPECIES_TATSUGIRI_STRETCHY; }

    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_CHAMPIONS);
        PLAYER(species) { HP(1); Status1(STATUS1_POISON); Ability(ABILITY_COMMANDER); }
        PLAYER(SPECIES_DONDOZO);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_VOLBEAT) { Ability(ABILITY_PRANKSTER); }
    } WHEN {
        TURN {}
        TURN { MOVE(opponentRight, MOVE_HAZE); MOVE(playerRight, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_COMMANDER);
        MESSAGE("Tatsugiri was swallowed by Dondozo and became Dondozo's commander!");
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerRight);
        MESSAGE("Tatsugiri was hurt by its poisoning!");
        MESSAGE("Tatsugiri fainted!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_HAZE, opponentRight);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_ORDER_UP, playerRight);
        NOT ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerRight);
    } THEN {
        switch (species)
        {
        case SPECIES_TATSUGIRI_CURLY:
            EXPECT_EQ(playerRight->statStages[STAT_ATK], DEFAULT_STAT_STAGE);
            break;
        case SPECIES_TATSUGIRI_DROOPY:
            EXPECT_EQ(playerRight->statStages[STAT_DEF], DEFAULT_STAT_STAGE);
            break;
        case SPECIES_TATSUGIRI_STRETCHY:
            EXPECT_EQ(playerRight->statStages[STAT_SPEED], DEFAULT_STAT_STAGE);
            break;
        default:
            break;
        }
    }
}

DOUBLE_BATTLE_TEST("Order Up does not boosts any stats if Dondozo is not affected by Commander")
{
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET);
        PLAYER(SPECIES_DONDOZO);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(playerRight, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        NOT ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerRight);
   }
}

DOUBLE_BATTLE_TEST("Order Up provides the boost even with Sheer Force (Gen9)")
{
    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_9);
        ASSUME(GetMoveEffect(MOVE_ENTRAINMENT) == EFFECT_ENTRAINMENT);
        PLAYER(SPECIES_DONDOZO) { Speed(10); }
        PLAYER(SPECIES_TATSUGIRI_CURLY) { Speed(9); }
        OPPONENT(SPECIES_WOBBUFFET) { Speed(8); }
        OPPONENT(SPECIES_TAUROS) { Speed(21); Ability(ABILITY_SHEER_FORCE); }
    } WHEN {
        TURN { MOVE(opponentRight, MOVE_ENTRAINMENT, target: playerLeft); MOVE(playerLeft, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        MESSAGE("The opposing Tauros used Entrainment!");
        MESSAGE("Dondozo acquired Sheer Force!");
        MESSAGE("Dondozo used Order Up!");
        ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerLeft);
    }
}

DOUBLE_BATTLE_TEST("Order Up does not provide the boost with Sheer Force (Champions)")
{
    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_CHAMPIONS);
        ASSUME(GetMoveEffect(MOVE_ENTRAINMENT) == EFFECT_ENTRAINMENT);
        PLAYER(SPECIES_DONDOZO) { Speed(10); }
        PLAYER(SPECIES_TATSUGIRI_CURLY) { Speed(9); }
        OPPONENT(SPECIES_WOBBUFFET) { Speed(8); }
        OPPONENT(SPECIES_TAUROS) { Speed(21); Ability(ABILITY_SHEER_FORCE); }
    } WHEN {
        TURN { MOVE(opponentRight, MOVE_ENTRAINMENT, target: playerLeft); MOVE(playerLeft, MOVE_ORDER_UP, target: opponentLeft); }
    } SCENE {
        MESSAGE("The opposing Tauros used Entrainment!");
        MESSAGE("Dondozo acquired Sheer Force!");
        MESSAGE("Dondozo used Order Up!");
        NOT ANIMATION(ANIM_TYPE_GENERAL, B_ANIM_STATS_CHANGE, playerLeft);
    }
}

DOUBLE_BATTLE_TEST("Order Up is boosted by Sheer Force (Gen9)", s16 damage)
{
    enum Move move;
    enum Item item;
    enum Ability ability;
    PARAMETRIZE(move = MOVE_CELEBRATE, ability = ABILITY_STORM_DRAIN, item = ITEM_NONE);
    PARAMETRIZE(move = MOVE_ENTRAINMENT, ability = ABILITY_STORM_DRAIN, item = ITEM_NONE);
    PARAMETRIZE(move = MOVE_ENTRAINMENT, ability = ABILITY_COMMANDER, item = ITEM_NONE);
    PARAMETRIZE(move = MOVE_ENTRAINMENT, ability = ABILITY_COMMANDER, item = ITEM_STICKY_BARB);

    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_9);
        ASSUME(GetMoveEffect(MOVE_HAZE) == EFFECT_HAZE);
        ASSUME(GetMoveEffect(MOVE_ENTRAINMENT) == EFFECT_ENTRAINMENT);
        PLAYER(SPECIES_DONDOZO) { Speed(10); }
        PLAYER(SPECIES_TATSUGIRI_CURLY) { HP(1); Speed(9); Ability(ability); Item(item); }
        OPPONENT(SPECIES_TAUROS) { Speed(21); Ability(ABILITY_SHEER_FORCE); }
        OPPONENT(SPECIES_WOBBUFFET) { Speed(22); }
    } WHEN {
        TURN {
            MOVE(opponentRight, MOVE_HAZE);
            MOVE(opponentLeft, move, target: playerLeft);
        }
        TURN {
            MOVE(playerLeft, MOVE_ORDER_UP, target: opponentRight);
        }
    } SCENE {
        MESSAGE("The opposing Wobbuffet used Haze!");
        if (move == MOVE_ENTRAINMENT)
        {
            MESSAGE("The opposing Tauros used Entrainment!");
            MESSAGE("Dondozo acquired Sheer Force!");
        }
        MESSAGE("Dondozo used Order Up!");
        HP_BAR(opponentRight, captureDamage: &results[i].damage);
    } FINALLY {
        EXPECT_MUL_EQ(results[0].damage, UQ_4_12(1.3), results[1].damage);
        EXPECT_MUL_EQ(results[0].damage, UQ_4_12(1.3), results[2].damage);
        EXPECT_MUL_EQ(results[0].damage, UQ_4_12(1.3), results[3].damage);
    }
}

DOUBLE_BATTLE_TEST("Order Up is boosted by Sheer Force only if Commander is active (Champions)", s16 damage)
{
    enum Move move;
    enum Item item;
    enum Ability ability;
    PARAMETRIZE(move = MOVE_CELEBRATE, ability = ABILITY_STORM_DRAIN, item = ITEM_NONE);
    PARAMETRIZE(move = MOVE_ENTRAINMENT, ability = ABILITY_STORM_DRAIN, item = ITEM_NONE);
    PARAMETRIZE(move = MOVE_ENTRAINMENT, ability = ABILITY_COMMANDER, item = ITEM_NONE);
    PARAMETRIZE(move = MOVE_ENTRAINMENT, ability = ABILITY_COMMANDER, item = ITEM_STICKY_BARB);

    GIVEN {
        WITH_CONFIG(B_COMMANDER, GEN_CHAMPIONS);
        ASSUME(GetMoveEffect(MOVE_HAZE) == EFFECT_HAZE);
        ASSUME(GetMoveEffect(MOVE_ENTRAINMENT) == EFFECT_ENTRAINMENT);
        PLAYER(SPECIES_DONDOZO) { Speed(10); }
        PLAYER(SPECIES_TATSUGIRI_CURLY) { HP(1); Speed(9); Ability(ability); Item(item); }
        OPPONENT(SPECIES_TAUROS) { Speed(21); Ability(ABILITY_SHEER_FORCE); }
        OPPONENT(SPECIES_WOBBUFFET) { Speed(22); }
    } WHEN {
        TURN {
            MOVE(opponentRight, MOVE_HAZE);
            MOVE(opponentLeft, move, target: playerLeft);
        }
        TURN {
            MOVE(playerLeft, MOVE_ORDER_UP, target: opponentRight);
        }
    } SCENE {
        MESSAGE("The opposing Wobbuffet used Haze!");
        if (move == MOVE_ENTRAINMENT)
        {
            MESSAGE("The opposing Tauros used Entrainment!");
            MESSAGE("Dondozo acquired Sheer Force!");
        }
        MESSAGE("Dondozo used Order Up!");
        HP_BAR(opponentRight, captureDamage: &results[i].damage);
    } FINALLY {
        EXPECT_EQ(results[0].damage, results[1].damage);
        EXPECT_EQ(results[0].damage, results[3].damage);
        EXPECT_MUL_EQ(results[0].damage, UQ_4_12(1.3), results[2].damage);
    }
}
