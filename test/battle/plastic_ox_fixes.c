#include "global.h"
#include "event_data.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("Plastic Ox: Sand Stream sandstorm outlasts the Rain Dance it replaced (Gen3 ability weather)")
{
    GIVEN {
        WITH_CONFIG(B_ABILITY_WEATHER, GEN_3);
        PLAYER(SPECIES_WOBBUFFET);
        PLAYER(SPECIES_TYRANITAR) { Ability(ABILITY_SAND_STREAM); }
        OPPONENT(SPECIES_WOBBUFFET);
    } WHEN {
        TURN { MOVE(player, MOVE_RAIN_DANCE); }
        TURN { SWITCH(player, 1); }
        TURN {}
        TURN {}
        TURN {}
        TURN {}
        TURN {}
    } SCENE {
        ABILITY_POPUP(player, ABILITY_SAND_STREAM);
        NOT MESSAGE("The sandstorm subsided.");
    } THEN {
        EXPECT(gBattleWeather & B_WEATHER_SANDSTORM);
    }
}

WILD_BATTLE_TEST("Plastic Ox: no experience while the League challenge is live")
{
    bool32 league;
    PARAMETRIZE { league = FALSE; }
    PARAMETRIZE { league = TRUE; }
    GIVEN {
        if (league)
            FlagSet(FLAG_POX_LEAGUE_CHALLENGE);
        else
            FlagClear(FLAG_POX_LEAGUE_CHALLENGE);
        PLAYER(SPECIES_WOBBUFFET) { Level(10); } // under the badge-0 level cap (13)
        OPPONENT(SPECIES_CATERPIE) { Level(5); HP(1); }
    } WHEN {
        TURN { MOVE(player, MOVE_SCRATCH); }
    } SCENE {
        MESSAGE("The wild Caterpie fainted!");
    } THEN {
        EXPECT_EQ(FlagGet(FLAG_POX_LEAGUE_CHALLENGE) != 0, league);
        u32 exp = GetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_EXP);
        u32 base = gExperienceTables[gSpeciesInfo[SPECIES_WOBBUFFET].growthRate][10];
        FlagClear(FLAG_POX_LEAGUE_CHALLENGE);
        if (league)
            EXPECT_EQ(exp, base);
        else
            EXPECT_GT(exp, base);
    }
}
