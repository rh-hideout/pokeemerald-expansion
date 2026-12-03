#include "global.h"
#include "test/battle.h"

static bool32 IsSpeciesMonotypeOf(enum Species species, enum Type type)
{
    return GetSpeciesType(species, 0) == type && GetSpeciesType(species, 1) == type;
}

static u16 GetInverseEffectivenessSound(enum Move move, u32 species)
{
    switch (gTypeEffectivenessTable[GetMoveType(move)][GetSpeciesType(species, 0)])
    {
    case UQ_4_12(2.0):
        return SE_NOT_EFFECTIVE;
    case UQ_4_12(0.0):
    case UQ_4_12(0.5):
        return SE_SUPER_EFFECTIVE;
    case UQ_4_12(1.0):
    default:
        return SE_EFFECTIVE;
    }
}

ASSUMPTIONS
{
    // Pokemon Types
    ASSUME(IsSpeciesMonotypeOf(SPECIES_EEVEE,    TYPE_NORMAL));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_MACHAMP,  TYPE_FIGHTING));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_TORNADUS, TYPE_FLYING));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_ARBOK,    TYPE_POISON));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_DUGTRIO,  TYPE_GROUND));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_SUDOWOODO,TYPE_ROCK));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_PINSIR,   TYPE_BUG));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_DUSKULL,  TYPE_GHOST));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_REGISTEEL,TYPE_STEEL));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_FLAREON,  TYPE_FIRE));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_VAPOREON, TYPE_WATER));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_LEAFEON,  TYPE_GRASS));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_JOLTEON,  TYPE_ELECTRIC));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_ESPEON,   TYPE_PSYCHIC));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_GLACEON,  TYPE_ICE));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_DRUDDIGON,TYPE_DRAGON));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_UMBREON,  TYPE_DARK));
    ASSUME(IsSpeciesMonotypeOf(SPECIES_SYLVEON,  TYPE_FAIRY));

    // Move types
    ASSUME(GetMoveType(MOVE_TACKLE)        == TYPE_NORMAL);
    ASSUME(GetMoveType(MOVE_KARATE_CHOP)   == TYPE_FIGHTING);
    ASSUME(GetMoveType(MOVE_GUST)          == TYPE_FLYING);
    ASSUME(GetMoveType(MOVE_POISON_STING)  == TYPE_POISON);
    ASSUME(GetMoveType(MOVE_MUD_SLAP)      == TYPE_GROUND);
    ASSUME(GetMoveType(MOVE_ROCK_THROW)    == TYPE_ROCK);
    ASSUME(GetMoveType(MOVE_BUG_BITE)      == TYPE_BUG);
    ASSUME(GetMoveType(MOVE_SHADOW_BALL)   == TYPE_GHOST);
    ASSUME(GetMoveType(MOVE_METAL_CLAW)    == TYPE_STEEL);
    ASSUME(GetMoveType(MOVE_EMBER)         == TYPE_FIRE);
    ASSUME(GetMoveType(MOVE_WATER_GUN)     == TYPE_WATER);
    ASSUME(GetMoveType(MOVE_VINE_WHIP)     == TYPE_GRASS);
    ASSUME(GetMoveType(MOVE_THUNDER_SHOCK) == TYPE_ELECTRIC);
    ASSUME(GetMoveType(MOVE_CONFUSION)     == TYPE_PSYCHIC);
    ASSUME(GetMoveType(MOVE_ICE_BEAM)      == TYPE_ICE);
    ASSUME(GetMoveType(MOVE_DRAGON_BREATH) == TYPE_DRAGON);
    ASSUME(GetMoveType(MOVE_BITE)          == TYPE_DARK);
    ASSUME(GetMoveType(MOVE_FAIRY_WIND)    == TYPE_FAIRY);

    // Move power
    ASSUME(GetMovePower(MOVE_TACKLE)        > 0);
    ASSUME(GetMovePower(MOVE_KARATE_CHOP)   > 0);
    ASSUME(GetMovePower(MOVE_GUST)          > 0);
    ASSUME(GetMovePower(MOVE_POISON_STING)  > 0);
    ASSUME(GetMovePower(MOVE_MUD_SLAP)      > 0);
    ASSUME(GetMovePower(MOVE_ROCK_THROW)    > 0);
    ASSUME(GetMovePower(MOVE_BUG_BITE)      > 0);
    ASSUME(GetMovePower(MOVE_SHADOW_BALL)   > 0);
    ASSUME(GetMovePower(MOVE_METAL_CLAW)    > 0);
    ASSUME(GetMovePower(MOVE_EMBER)         > 0);
    ASSUME(GetMovePower(MOVE_WATER_GUN)     > 0);
    ASSUME(GetMovePower(MOVE_VINE_WHIP)     > 0);
    ASSUME(GetMovePower(MOVE_THUNDER_SHOCK) > 0);
    ASSUME(GetMovePower(MOVE_CONFUSION)     > 0);
    ASSUME(GetMovePower(MOVE_ICE_BEAM)      > 0);
    ASSUME(GetMovePower(MOVE_DRAGON_BREATH) > 0);
    ASSUME(GetMovePower(MOVE_BITE)          > 0);
    ASSUME(GetMovePower(MOVE_FAIRY_WIND)    > 0);
}

SINGLE_BATTLE_TEST("Inverse battle reverses type matchups")
{
    enum Species species = SPECIES_NONE;
    enum Move move = MOVE_NONE;

    static const u16 monotypeMons[] = {
        SPECIES_EEVEE,
        SPECIES_MACHAMP,
        SPECIES_TORNADUS,
        SPECIES_ARBOK,
        SPECIES_DUGTRIO,
        SPECIES_SUDOWOODO,
        SPECIES_PINSIR,
        SPECIES_DUSKULL,
        SPECIES_REGISTEEL,
        SPECIES_FLAREON,
        SPECIES_VAPOREON,
        SPECIES_LEAFEON,
        SPECIES_JOLTEON,
        SPECIES_ESPEON,
        SPECIES_GLACEON,
        SPECIES_DRUDDIGON,
        SPECIES_UMBREON,
        SPECIES_SYLVEON,
    };

    static const u16 typeMoves[] = {
        MOVE_TACKLE,
        MOVE_KARATE_CHOP,
        MOVE_GUST,
        MOVE_POISON_STING,
        MOVE_MUD_SLAP,
        MOVE_ROCK_THROW,
        MOVE_BUG_BITE,
        MOVE_SHADOW_BALL,
        MOVE_METAL_CLAW,
        MOVE_EMBER,
        MOVE_WATER_GUN,
        MOVE_VINE_WHIP,
        MOVE_THUNDER_SHOCK,
        MOVE_CONFUSION,
        MOVE_ICE_BEAM,
        MOVE_DRAGON_BREATH,
        MOVE_BITE,
        MOVE_FAIRY_WIND,
    };

    for (u32 monIdx = 0; monIdx < ARRAY_COUNT(monotypeMons); monIdx++)
    {
        for (u32 moveIdx = 0; moveIdx < ARRAY_COUNT(typeMoves); moveIdx++)
        {
            PARAMETRIZE { species = monotypeMons[monIdx]; move = typeMoves[moveIdx]; }
        }
    }

    GIVEN {
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        ASSUME(GetMoveEffect(MOVE_WORRY_SEED) == EFFECT_OVERWRITE_ABILITY);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(species);
    }
    WHEN {
        TURN { MOVE(player, MOVE_WORRY_SEED); }
        TURN { MOVE(player, move); }
    }
    SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_WORRY_SEED, player);
        ANIMATION(ANIM_TYPE_MOVE, move, player);
        EFFECTIVENESS_SE(opponent, GetInverseEffectivenessSound(move, species));
        HP_BAR(opponent);
    } THEN {
        EXPECT_EQ(opponent->ability, ABILITY_INSOMNIA);
    }
}

SINGLE_BATTLE_TEST("Inverse battle reverses 4x weaknesses")
{
    GIVEN {
        ASSUME(GetSpeciesType(SPECIES_GARCHOMP, 0) == TYPE_DRAGON);
        ASSUME(GetSpeciesType(SPECIES_GARCHOMP, 1) == TYPE_GROUND);
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_GARCHOMP);
    } WHEN {
        TURN { MOVE(player, MOVE_ICE_BEAM); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_ICE_BEAM, player);
        HP_BAR(opponent);
        MESSAGE("It's mostly ineffective…");
    }
}

SINGLE_BATTLE_TEST("Inverse battle makes Ground-type moves super effective against Flying-types whose immunity is removed")
{
    enum Move setupMove;
    enum Item item;
    PARAMETRIZE { setupMove = MOVE_CELEBRATE;  item = ITEM_IRON_BALL; }
    PARAMETRIZE { setupMove = MOVE_CELEBRATE;  item = ITEM_RING_TARGET; }
    PARAMETRIZE { setupMove = MOVE_GRAVITY;    item = ITEM_NONE; }
    PARAMETRIZE { setupMove = MOVE_SMACK_DOWN; item = ITEM_NONE; }
    GIVEN {
        ASSUME(GetItemHoldEffect(ITEM_IRON_BALL) == HOLD_EFFECT_IRON_BALL);
        ASSUME(GetItemHoldEffect(ITEM_RING_TARGET) == HOLD_EFFECT_RING_TARGET);
        ASSUME(GetMoveEffect(MOVE_GRAVITY) == EFFECT_GRAVITY);
        ASSUME(GetMoveEffect(MOVE_SMACK_DOWN) == EFFECT_SMACK_DOWN);
        WITH_CONFIG(B_IRON_BALL, GEN_5);
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_TORNADUS) { Item(item); }
    } WHEN {
        TURN { MOVE(player, setupMove); }
        TURN { MOVE(player, MOVE_MUD_SLAP); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_MUD_SLAP, player);
        HP_BAR(opponent);
        MESSAGE("It's super effective!");
    }
}

SINGLE_BATTLE_TEST("Inverse battle does not remove Levitate's Ground immunity")
{
    enum Species species;
    PARAMETRIZE { species = SPECIES_LUNATONE; }
    PARAMETRIZE { species = SPECIES_TORNADUS; }
    GIVEN {
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(species) { Ability(ABILITY_LEVITATE); }
    } WHEN {
        TURN { MOVE(player, MOVE_MUD_SLAP); }
    } SCENE {
        NONE_OF {
            ANIMATION(ANIM_TYPE_MOVE, MOVE_MUD_SLAP, player);
            HP_BAR(opponent);
        }
        ABILITY_POPUP(opponent, ABILITY_LEVITATE);
        if (species == SPECIES_LUNATONE) {
            MESSAGE("It doesn't affect the opposing Lunatone…");
        } else {
            MESSAGE("It doesn't affect the opposing Tornadus…");
        }
    }
}

SINGLE_BATTLE_TEST("Inverse battle does not remove Air Balloon's Ground immunity")
{
    enum Species species;
    PARAMETRIZE { species = SPECIES_WOBBUFFET; }
    PARAMETRIZE { species = SPECIES_TORNADUS; }
    GIVEN {
        ASSUME(GetItemHoldEffect(ITEM_AIR_BALLOON) == HOLD_EFFECT_AIR_BALLOON);
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(species) { Item(ITEM_AIR_BALLOON); }
    } WHEN {
        TURN { MOVE(player, MOVE_MUD_SLAP); }
    } SCENE {
        ITEM_POPUP(opponent, ITEM_AIR_BALLOON);
        NONE_OF {
            ANIMATION(ANIM_TYPE_MOVE, MOVE_MUD_SLAP, player);
            HP_BAR(opponent);
        }
        if (species == SPECIES_WOBBUFFET) {
            MESSAGE("It doesn't affect the opposing Wobbuffet…");
        } else {
            MESSAGE("It doesn't affect the opposing Tornadus…");
        }
    }
}

SINGLE_BATTLE_TEST("Inverse battle does not remove Magnet Rise's Ground immunity")
{
    enum Species species;
    PARAMETRIZE { species = SPECIES_WOBBUFFET; }
    PARAMETRIZE { species = SPECIES_TORNADUS; }
    GIVEN {
        ASSUME(GetMoveEffect(MOVE_MAGNET_RISE) == EFFECT_MAGNET_RISE);
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(species);
    } WHEN {
        TURN { MOVE(opponent, MOVE_MAGNET_RISE); MOVE(player, MOVE_MUD_SLAP); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_MAGNET_RISE, opponent);
        NONE_OF {
            ANIMATION(ANIM_TYPE_MOVE, MOVE_MUD_SLAP, player);
            HP_BAR(opponent);
        }
        if (species == SPECIES_WOBBUFFET) {
            MESSAGE("It doesn't affect the opposing Wobbuffet…");
        } else {
            MESSAGE("It doesn't affect the opposing Tornadus…");
        }
    }
}

SINGLE_BATTLE_TEST("Inverse battle reverses Wonder Guard's weaknesses")
{
    enum Move move;
    bool32 hits;
    PARAMETRIZE { move = MOVE_TACKLE; hits = TRUE; }
    PARAMETRIZE { move = MOVE_EMBER;  hits = FALSE; }
    GIVEN {
        ASSUME(GetSpeciesType(SPECIES_SHEDINJA, 0) == TYPE_BUG);
        ASSUME(GetSpeciesType(SPECIES_SHEDINJA, 1) == TYPE_GHOST);
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_SHEDINJA) { Ability(ABILITY_WONDER_GUARD); }
    } WHEN {
        TURN { MOVE(player, move); }
    } SCENE {
        if (hits) {
            ANIMATION(ANIM_TYPE_MOVE, move, player);
            HP_BAR(opponent);
            MESSAGE("It's super effective!");
            MESSAGE("The opposing Shedinja fainted!");
        } else {
            NONE_OF {
                ANIMATION(ANIM_TYPE_MOVE, move, player);
                HP_BAR(opponent);
            }
            ABILITY_POPUP(opponent, ABILITY_WONDER_GUARD);
            MESSAGE("It doesn't affect the opposing Shedinja…");
        }
    }
}

SINGLE_BATTLE_TEST("Inverse battle reverses Stealth Rock damage")
{
    enum Species species;
    enum Type type1, type2;
    u32 divisor;

    PARAMETRIZE { species = SPECIES_CHARIZARD; type1 = TYPE_FIRE;   type2 = TYPE_FLYING; divisor = 32; }
    PARAMETRIZE { species = SPECIES_PIDGEOT;   type1 = TYPE_NORMAL; type2 = TYPE_FLYING; divisor = 16; }
    PARAMETRIZE { species = SPECIES_RATICATE;  type1 = TYPE_NORMAL; type2 = TYPE_NORMAL; divisor = 8; }
    PARAMETRIZE { species = SPECIES_GOLEM;     type1 = TYPE_ROCK;   type2 = TYPE_GROUND; divisor = 4; }
    PARAMETRIZE { species = SPECIES_STEELIX;   type1 = TYPE_STEEL;  type2 = TYPE_GROUND; divisor = 2; }

    GIVEN {
        ASSUME(GetMoveEffect(MOVE_STEALTH_ROCK) == EFFECT_STEALTH_ROCK);
        ASSUME(GetSpeciesType(species, 0) == type1);
        ASSUME(GetSpeciesType(species, 1) == type2);
        FLAG_SET(B_FLAG_INVERSE_BATTLE);
        PLAYER(SPECIES_WOBBUFFET);
        OPPONENT(SPECIES_WOBBUFFET);
        OPPONENT(species);
    } WHEN {
        TURN { MOVE(player, MOVE_STEALTH_ROCK); }
        TURN { SWITCH(opponent, 1); }
    } SCENE {
        s32 maxHP = GetMonData(&OPPONENT_PARTY[1], MON_DATA_MAX_HP);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_STEALTH_ROCK, player);
        HP_BAR(opponent, damage: maxHP / divisor);
    }
}
