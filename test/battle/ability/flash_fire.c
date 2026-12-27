#include "global.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("Flash Fire boosts fire type moves by 50% but no subsequent increase is applied")
{
    s16 damage[3];

    GIVEN {
        PLAYER(SPECIES_HEATRAN) { Ability(ABILITY_FLASH_FIRE); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(player, MOVE_EMBER, secondaryEffect: FALSE); MOVE(opponent, MOVE_EMBER); }
        TURN { MOVE(player, MOVE_EMBER, secondaryEffect: FALSE); MOVE(opponent, MOVE_EMBER); }
        TURN { MOVE(player, MOVE_EMBER, secondaryEffect: FALSE); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, player);
        HP_BAR(opponent, captureDamage: &damage[0]);
        ABILITY_POPUP(player, ABILITY_FLASH_FIRE);
        MESSAGE("The power of Heatran's Fire-type moves rose!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, player);
        HP_BAR(opponent, captureDamage: &damage[1]);
        ABILITY_POPUP(player, ABILITY_FLASH_FIRE);
        MESSAGE("Heatran made it ineffective!");
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, player);
        HP_BAR(opponent, captureDamage: &damage[2]);
    } THEN {
        EXPECT_MUL_EQ(damage[0], UQ_4_12(1.5), damage[1]);
        EXPECT_EQ(damage[1], damage[2]);
    }
}

DOUBLE_BATTLE_TEST("Flash Fire boost wears off upon Mega Evolution (Gen9-)")
{
    GIVEN {
        WITH_CONFIG(B_FLASH_FIRE_PERSISTS, GEN_9);
        ASSUME(GetMoveType(MOVE_EMBER) == TYPE_FIRE);
        PLAYER(SPECIES_HOUNDOOM) { Ability(ABILITY_FLASH_FIRE); Item(ITEM_HOUNDOOMINITE); }
        PLAYER(SPECIES_WYNAUT);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WYNAUT);
    } WHEN {
        TURN { MOVE(opponentLeft, MOVE_EMBER, target: playerLeft); }
        TURN { MOVE(playerLeft, MOVE_EMBER, target: opponentLeft, gimmick: GIMMICK_MEGA); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_FLASH_FIRE);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, playerLeft);
    } THEN {
        EXPECT(playerLeft->volatiles.flashFireBoosted == FALSE);
    }
}

DOUBLE_BATTLE_TEST("Flash Fire boost does not wear off upon Mega Evolution (Champions)")
{
    GIVEN {
        WITH_CONFIG(B_FLASH_FIRE_PERSISTS, GEN_CHAMPIONS);
        ASSUME(GetMoveType(MOVE_EMBER) == TYPE_FIRE);
        PLAYER(SPECIES_HOUNDOOM) { Ability(ABILITY_FLASH_FIRE); Item(ITEM_HOUNDOOMINITE); }
        PLAYER(SPECIES_WYNAUT);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WYNAUT);
    } WHEN {
        TURN { MOVE(opponentLeft, MOVE_EMBER, target: playerLeft); }
        TURN { MOVE(playerLeft, MOVE_EMBER, target: opponentLeft, gimmick: GIMMICK_MEGA); }
    } SCENE {
        ABILITY_POPUP(playerLeft, ABILITY_FLASH_FIRE);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, playerLeft);
    } THEN {
        EXPECT(playerLeft->volatiles.flashFireBoosted == TRUE);
    }
}

SINGLE_BATTLE_TEST("Flash Fire boost wears off upon losing the Flash Fire ability (Gen9-)")
{
    GIVEN {
        WITH_CONFIG(B_FLASH_FIRE_PERSISTS, GEN_9);
        ASSUME(GetMoveType(MOVE_EMBER) == TYPE_FIRE);
        ASSUME(GetMoveEffect(MOVE_SKILL_SWAP) == EFFECT_SKILL_SWAP);
        PLAYER(SPECIES_HOUNDOOM) { Ability(ABILITY_FLASH_FIRE); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(opponent, MOVE_EMBER); }
        TURN { MOVE(player, MOVE_SKILL_SWAP); }
    } SCENE {
        ABILITY_POPUP(player, ABILITY_FLASH_FIRE);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_SKILL_SWAP, player);
    } THEN {
        EXPECT(player->volatiles.flashFireBoosted == FALSE);
    }
}

SINGLE_BATTLE_TEST("Flash Fire boost does not wear off upon losing the Flash Fire ability (Champions)")
{
    enum Move move;
    s16 damage[2];
    
    PARAMETRIZE { move = MOVE_SKILL_SWAP; }
    PARAMETRIZE { move = MOVE_GASTRO_ACID; }

    GIVEN {
        WITH_CONFIG(B_FLASH_FIRE_PERSISTS, GEN_CHAMPIONS);
        ASSUME(GetMoveType(MOVE_EMBER) == TYPE_FIRE);
        ASSUME(GetMoveEffect(MOVE_SKILL_SWAP) == EFFECT_SKILL_SWAP);
        ASSUME(GetMoveEffect(MOVE_GASTRO_ACID) == EFFECT_GASTRO_ACID);
        PLAYER(SPECIES_HOUNDOOM) { Ability(ABILITY_FLASH_FIRE); }
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(player, MOVE_EMBER); MOVE(opponent, MOVE_EMBER); }
        TURN { MOVE(opponent, move); }
        TURN { SWITCH(opponent, 1); MOVE(player, MOVE_EMBER); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, player);
        HP_BAR(opponent, captureDamage: &damage[0]);
        ABILITY_POPUP(player, ABILITY_FLASH_FIRE);
        ANIMATION(ANIM_TYPE_MOVE, move, opponent);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_EMBER, player);
        HP_BAR(opponent, captureDamage: &damage[1]);
    } THEN {
        EXPECT(player->volatiles.flashFireBoosted == TRUE);
        EXPECT_MUL_EQ(damage[0], UQ_4_12(1.5), damage[1]);
    }
}
