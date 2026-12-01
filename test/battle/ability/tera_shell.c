#include "global.h"
#include "test/battle.h"

ASSUMPTIONS
{
    ASSUME(GetSpeciesType(SPECIES_TERAPAGOS_TERASTAL, 0) == TYPE_NORMAL);
    ASSUME(GetSpeciesType(SPECIES_TERAPAGOS_TERASTAL, 1) == TYPE_NORMAL);
}

SINGLE_BATTLE_TEST("Tera Shell makes all moves against Terapagos not very effective when at full HP")
{
    u16 hp;

    PARAMETRIZE { hp = 100; }
    PARAMETRIZE { hp = 99; }

    GIVEN {
        PLAYER(SPECIES_TERAPAGOS_TERASTAL) { Ability(ABILITY_TERA_SHELL); HP(hp); MaxHP(100); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_SCRATCH); }
    } SCENE {
        if (hp == 100) {
            MESSAGE("The opposing Wobbuffet used Scratch!");
            ABILITY_POPUP(player, ABILITY_TERA_SHELL);
            MESSAGE("Terapagos made its shell gleam! It's distorting type matchups!");
            ANIMATION(ANIM_TYPE_MOVE, MOVE_SCRATCH, opponent);
            HP_BAR(player);
            MESSAGE("It's not very effective…");
        }
        else {
            NONE_OF {
                ABILITY_POPUP(player, ABILITY_TERA_SHELL);
                MESSAGE("Terapagos made its shell gleam! It's distorting type matchups!");
                MESSAGE("It's not very effective…");
            }
        }
    }
}

SINGLE_BATTLE_TEST("Tera Shell makes all hits of multi-hit moves against Terapagos not very effective")
{
    s16 firstHit;
    s16 secondHit;

    GIVEN {
        ASSUME(GetMoveStrikeCount(MOVE_DOUBLE_HIT) == 2);
        PLAYER(SPECIES_TERAPAGOS_TERASTAL) { Ability(ABILITY_TERA_SHELL); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_DOUBLE_HIT); }
    } SCENE {
        MESSAGE("The opposing Wobbuffet used Double Hit!");
        ABILITY_POPUP(player, ABILITY_TERA_SHELL);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_DOUBLE_HIT, opponent);
        HP_BAR(player, captureDamage: &firstHit);
        NOT ABILITY_POPUP(player, ABILITY_TERA_SHELL);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_DOUBLE_HIT, opponent);
        HP_BAR(player, captureDamage: &secondHit);
        MESSAGE("It's not very effective…");
    } THEN {
        EXPECT_EQ(firstHit, secondHit);
    }
}

DOUBLE_BATTLE_TEST("Tera Shell only makes the first hit of a double battle turn not very effective")
{
    s16 firstHit;
    s16 secondHit;

    GIVEN {
        PLAYER(SPECIES_TERAPAGOS_TERASTAL) { Ability(ABILITY_TERA_SHELL); }
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponentLeft, MOVE_SCRATCH, target: playerLeft); MOVE(opponentRight, MOVE_SCRATCH, target: playerLeft); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_TERA_SHELL);
        MESSAGE("Terapagos made its shell gleam! It's distorting type matchups!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SCRATCH, opponentLeft);
        HP_BAR(playerLeft, captureDamage: &firstHit);
        MESSAGE("It's not very effective…");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SCRATCH, opponentRight);
        HP_BAR(playerLeft, captureDamage: &secondHit);
        NOT MESSAGE("It's not very effective…");
    } THEN {
        EXPECT_MUL_EQ(firstHit, Q_4_12(2.0), secondHit);
    }
}

DOUBLE_BATTLE_TEST("Tera Shell only makes the first hit against Terapagos from a multi-target move not very effective")
{
    GIVEN {
        ASSUME(GetMoveTarget(MOVE_BLIZZARD) == TARGET_BOTH);
        PLAYER(SPECIES_TERAPAGOS_TERASTAL) { Ability(ABILITY_TERA_SHELL); }
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponentLeft, MOVE_BLIZZARD); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_TERA_SHELL);
        MESSAGE("Terapagos made its shell gleam! It's distorting type matchups!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_BLIZZARD, opponentLeft);
        HP_BAR(playerLeft);
        HP_BAR(playerRight);
        MESSAGE("It's not very effective on Terapagos.");
        NOT MESSAGE("It's not very effective on Wobbuffet.");
    }
}

SINGLE_BATTLE_TEST("Tera Shell respects immunity")
{
    GIVEN {
        ASSUME(GetMoveType(MOVE_SHADOW_BALL) == TYPE_GHOST);
        PLAYER(SPECIES_TERAPAGOS_TERASTAL) { Ability(ABILITY_TERA_SHELL); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_SHADOW_BALL); }
    } SCENE {
        NONE_OF {
            ABILITY_POPUP(player, ABILITY_TERA_SHELL);
            ANIMATION(ANIM_TYPE_MOVE, MOVE_SHADOW_BALL, opponent);
        }
    }
}

SINGLE_BATTLE_TEST("Tera Shell applies only once to Flying Press", s16 damage)
{
    u32 hp;

    PARAMETRIZE { hp = 99; }
    PARAMETRIZE { hp = 100; }

    GIVEN {
        ASSUME(GetMoveEffect(MOVE_FLYING_PRESS) == EFFECT_TWO_TYPED_MOVE);
        ASSUME(GetMoveType(MOVE_FLYING_PRESS) == TYPE_FIGHTING);
        ASSUME(GetMoveArgType(MOVE_FLYING_PRESS) == TYPE_FLYING);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_TERAPAGOS_TERASTAL) { Ability(ABILITY_TERA_SHELL); HP(hp); MaxHP(100); }
    } WHEN {
        TURN { MOVE(player, MOVE_FLYING_PRESS); }
    } SCENE {
        if (hp == 100)
            ABILITY_POPUP(opponent, ABILITY_TERA_SHELL);
        else
            NOT ABILITY_POPUP(opponent, ABILITY_TERA_SHELL);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_FLYING_PRESS, player);
        HP_BAR(opponent, captureDamage: &results[i].damage);
    } FINALLY {
        EXPECT_MUL_EQ(results[0].damage, UQ_4_12(0.25), results[1].damage);
    }
}

SINGLE_BATTLE_TEST("Tera Shell overrides Tar Shot's increased Fire-type effectiveness", s16 damage)
{
    bool32 tarShot;

    PARAMETRIZE { tarShot = FALSE; }
    PARAMETRIZE { tarShot = TRUE; }

    GIVEN {
        ASSUME(GetMoveEffect(MOVE_TAR_SHOT) == EFFECT_TAR_SHOT);
        ASSUME(GetMoveType(MOVE_EMBER) == TYPE_FIRE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_TERAPAGOS_TERASTAL) { Ability(ABILITY_TERA_SHELL); }
    } WHEN {
        TURN {
            if (tarShot)
                MOVE(player, MOVE_TAR_SHOT);
        }
        TURN { MOVE(player, MOVE_EMBER); }
    } SCENE {
        if (tarShot)
            ANIMATION(ANIM_TYPE_MOVE, MOVE_TAR_SHOT, player);
        ABILITY_POPUP(opponent, ABILITY_TERA_SHELL);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, player);
        HP_BAR(opponent, captureDamage: &results[i].damage);
    } FINALLY {
        EXPECT_EQ(results[0].damage, results[1].damage);
    }
}
