#include "global.h"
#include "test/in_game.h"

IN_GAME_TEST("Overworld warps accept movements")
{
    GIVEN {
        ON_MAP(MAP_PETALBURG_CITY_MART, 4, 7);
    } WHEN {
        WALK(DOWN);
        WAIT_FADE_IN;
    } THEN {
        EXPECT_EQ(gSaveBlock1Ptr->location.mapGroup, MAP_GROUP(MAP_PETALBURG_CITY));
        EXPECT_EQ(gSaveBlock1Ptr->location.mapNum, MAP_NUM(MAP_PETALBURG_CITY));
        EXPECT_EQ(gSaveBlock1Ptr->pos.x, 25);
        EXPECT_EQ(gSaveBlock1Ptr->pos.y, 12);
    }
}

IN_GAME_TEST("OVERWORLD 6")
{
    static const u8 sText_Wobbuffet[] = _("[Wobbuffet]");
    GIVEN {
        ON_MAP(MAP_OLDALE_TOWN, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            givemon SPECIES_WOBBUFFET, 100;
            givemon SPECIES_WOBBUFFET, 100;
            setflag FLAG_SYS_POKEMON_GET;
        );
    } WHEN {
        START_MENU {
            SELECT("[Pokémon]");

            SELECT("[Wobbuffet]");
            PRESS_KEYS(B_BUTTON);

            SELECT(0);
            PRESS_KEYS(B_BUTTON);

            SELECT(sText_Wobbuffet);
            PRESS_KEYS(B_BUTTON);

            SELECT(GetSpeciesName(SPECIES_WOBBUFFET));
            PRESS_KEYS(B_BUTTON);

            // TODO: Be able to select among duplicates. Compile-time
            // error to do 'SELECT(integer, _)'.
            //SELECT("[Wobbuffet]", 1);
            //PRESS_KEYS(B_BUTTON);
        }
    }
}

IN_GAME_TEST("OVERWORLD 5")
{
    GIVEN {
        ON_MAP(MAP_ROUTE102, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            givemon SPECIES_CHARMANDER, 10;
            additem ITEM_POKE_BALL
        );
    } WHEN {
        START_MENU {
            SELECT("[Bag]");
            PAGE("[Poké Balls]");
            SELECT("[Poké Ball]");
            SELECT("[Give]");
            SELECT("[Charmander]");
        }
    }
}

IN_GAME_TEST("OVERWORLD 4")
{
    GIVEN {
        ON_MAP(MAP_SLATEPORT_CITY_NAME_RATERS_HOUSE, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            givemon SPECIES_PIDGEY, 5;
        );
    } WHEN {
        WALK(DOWN, RIGHT);
        INTERACT {
            SELECT("[Yes]");
            SELECT("[Pidgey]");
            SELECT("[Select]");
            SELECT("[Yes]");
            SELECT("S");
            PAGE("UPPER");
            SELECT("B");
            PAGE("lower");
            SELECT("i");
            SELECT("r");
            SELECT("b");
            SELECT("OK");
        }
    } THEN {
        u8 nickname[POKEMON_NAME_LENGTH + 1];
        GetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_NICKNAME, nickname);
        EXPECT_STR_EQ("SBirb", nickname);
    }
}

IN_GAME_TEST("OVERWORLD 3")
{
    GIVEN {
        ON_MAP(MAP_ROUTE102, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            setflag FLAG_SYS_POKEMON_GET;
            setflag FLAG_VISITED_LITTLEROOT_TOWN;
            setflag FLAG_BADGE06_GET;
            givemon SPECIES_PIDGEY, 5, move1=MOVE_FLY;
        );
    } WHEN {
        START_MENU {
            SELECT("[Pokémon]");
            SELECT("[Pidgey]");
            SELECT("[Fly]");
            SELECT("[Littleroot Town]");
        }
        START_MENU {}
    }
}

IN_GAME_TEST("OVERWORLD 2")
{
    GIVEN {
        ON_MAP(MAP_ROUTE102, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            setflag FLAG_VISITED_LITTLEROOT_TOWN;
        );
    } WHEN {
        DEBUG_MENU {
            SELECT("Utilities…{RIGHT_ARROW}");
            SELECT("Fly to map…");
            SELECT("[Littleroot Town]");
        }
    }
}

IN_GAME_TEST("OVERWORLD 1")
{
    GIVEN {
        ON_MAP(MAP_ROUTE102, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            givemon SPECIES_CHARMANDER, 10;
        );
    } WHEN {
        WALK(DOWN, DOWN, DOWN);
        BATTLE {
            DEBUG_MENU {
                SELECT("Win Battle");
            }
        }
    }
}

IN_GAME_TEST("OVERWORLD 0")
{
    GIVEN {
        ON_MAP(MAP_ROUTE102, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            givemon SPECIES_CHARMANDER, 10;
            additem ITEM_PROTEIN
        );
    } WHEN {
        START_MENU {
            SELECT("[Bag]");
            SELECT("[Protein]");
            SELECT("[Use]");
            SELECT("[Charmander]");
        }
    } THEN {
        EXPECT_EQ(GetMonData(&gParties[B_TRAINER_PLAYER][0], MON_DATA_ATK_EV), 10);
    }
}

#if 0
IN_GAME_TEST("OVERWORLD")
{
    GIVEN {
        ON_MAP(MAP_PETALBURG_CITY_MART, -1, -1);
        RUN_OVERWORLD_SCRIPT(
            addmoney 3000;
            givemon SPECIES_WOBBUFFET, 100;
            setflag FLAG_SYS_POKEMON_GET;
        );
    } WHEN {
        WALK(UP, LEFT, LEFT);
        INTERACT {
            SELECT("[Buy]");
            SELECT("[Potion]");
            QUANTITY(3);
            SELECT("[Yes]");
            SELECT("[Cancel]");
            SELECT("[Quit]");
        }

        START_MENU {
            SELECT("[Bag]");
            SELECT("[Potion]");
            SELECT("[Toss]");
            QUANTITY(1);
            SELECT("[Yes]");
            PRESS_KEYS(A_BUTTON);
            SELECT("[Close Bag]");
        }

        WALK(DOWN, DOWN, DOWN, DOWN, DOWN);

        WALK(DOWN, DOWN, DOWN, DOWN, LEFT, LEFT, LEFT, LEFT, LEFT, UP);

        WALK(UP, UP, UP, UP);
        INTERACT {
            SELECT("[Yes]");
        }

        START_MENU {
            SELECT("[Pokémon]");
            SELECT("[Wobbuffet]");
            SELECT("[Summary]");
            WAIT_FADE_IN;
            PRESS_KEYS(B_BUTTON);
            SELECT("[Cancel]");
            SELECT("[Cancel]");
        }
    }
}
#endif
