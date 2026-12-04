// Plastic Ox end-game credits. Replaces the Emerald staff roll in
// data/credits.h (kept for reference, no longer included by credits.c).
//
// Scene changes happen every PAGE_COUNT / 9 pages (see CheckChangeScene), so
// keep PAGE_COUNT at 18 or more.

enum
{
    PAGE_TITLE,
    PAGE_DEVELOPMENT,
    PAGE_LOVE_LETTER,
    PAGE_DEDICATION,
    PAGE_THANKS_PLAYTESTING,
    PAGE_THANKS_METAMON,
    PAGE_THANKS_TEAMS,
    PAGE_ENGINE,
    PAGE_DECOMPILATION,
    PAGE_JOHTO_MAPS,
    PAGE_ORIGINAL_GAMES,
    PAGE_DIRECTOR,
    PAGE_ART_DIRECTOR,
    PAGE_WORLD_DIRECTOR,
    PAGE_MUSIC_COMPOSITION,
    PAGE_EXECUTIVE_DIRECTOR,
    PAGE_POKEMON_BY,
    PAGE_THANK_YOU,
    PAGE_COUNT
};

#define ENTRIES_PER_PAGE 5

// Frames a page stays fully faded in. Emerald used 115 for one- and two-name
// pages; these pages carry sentences, so they hold longer.
#define CREDITS_PAGE_HOLD 200

static const u8 sCreditsText_EmptyString[] = _("");
static const struct CreditsEntry sCreditsEntry_EmptyString = {0, FALSE, sCreditsText_EmptyString};

static const u8 sCreditsText_00[] = _("POKéMON PLASTIC OX");
static const struct CreditsEntry sCreditsEntry_00 = {0, TRUE, sCreditsText_00};
static const u8 sCreditsText_01[] = _("Credits");
static const struct CreditsEntry sCreditsEntry_01 = {0, FALSE, sCreditsText_01};
static const u8 sCreditsText_02[] = _("Development");
static const struct CreditsEntry sCreditsEntry_02 = {0, TRUE, sCreditsText_02};
static const u8 sCreditsText_03[] = _("Costa");
static const struct CreditsEntry sCreditsEntry_03 = {0, FALSE, sCreditsText_03};
static const u8 sCreditsText_04[] = _("This game is a love letter");
static const struct CreditsEntry sCreditsEntry_04 = {0, FALSE, sCreditsText_04};
static const u8 sCreditsText_05[] = _("to my childhood.");
static const struct CreditsEntry sCreditsEntry_05 = {0, FALSE, sCreditsText_05};
static const u8 sCreditsText_06[] = _("Dedicated to my brother");
static const struct CreditsEntry sCreditsEntry_06 = {0, TRUE, sCreditsText_06};
static const u8 sCreditsText_07[] = _("JD Costa");
static const struct CreditsEntry sCreditsEntry_07 = {0, FALSE, sCreditsText_07};
static const u8 sCreditsText_08[] = _("Special Thanks");
static const struct CreditsEntry sCreditsEntry_08 = {0, TRUE, sCreditsText_08};
static const u8 sCreditsText_09[] = _("for playtesting");
static const struct CreditsEntry sCreditsEntry_09 = {0, FALSE, sCreditsText_09};
static const u8 sCreditsText_10[] = _("Jake Grigsby");
static const struct CreditsEntry sCreditsEntry_10 = {0, FALSE, sCreditsText_10};
static const u8 sCreditsText_11[] = _("for the Metamon project,");
static const struct CreditsEntry sCreditsEntry_11 = {0, FALSE, sCreditsText_11};
static const u8 sCreditsText_12[] = _("the original base");
static const struct CreditsEntry sCreditsEntry_12 = {0, FALSE, sCreditsText_12};
static const u8 sCreditsText_13[] = _("for the improved AI");
static const struct CreditsEntry sCreditsEntry_13 = {0, FALSE, sCreditsText_13};
static const u8 sCreditsText_14[] = _("Joaf");
static const struct CreditsEntry sCreditsEntry_14 = {0, FALSE, sCreditsText_14};
static const u8 sCreditsText_15[] = _("for providing teams");
static const struct CreditsEntry sCreditsEntry_15 = {0, FALSE, sCreditsText_15};
static const u8 sCreditsText_16[] = _("for model training");
static const struct CreditsEntry sCreditsEntry_16 = {0, FALSE, sCreditsText_16};
static const u8 sCreditsText_17[] = _("Game Engine");
static const struct CreditsEntry sCreditsEntry_17 = {0, TRUE, sCreditsText_17};
static const u8 sCreditsText_18[] = _("pokeemerald-expansion");
static const struct CreditsEntry sCreditsEntry_18 = {0, FALSE, sCreditsText_18};
static const u8 sCreditsText_19[] = _("RHH (Rom Hacking Hideout)");
static const struct CreditsEntry sCreditsEntry_19 = {0, FALSE, sCreditsText_19};
static const u8 sCreditsText_20[] = _("and all of its contributors");
static const struct CreditsEntry sCreditsEntry_20 = {0, FALSE, sCreditsText_20};
static const u8 sCreditsText_21[] = _("Decompilation");
static const struct CreditsEntry sCreditsEntry_21 = {0, TRUE, sCreditsText_21};
static const u8 sCreditsText_22[] = _("pret");
static const struct CreditsEntry sCreditsEntry_22 = {0, FALSE, sCreditsText_22};
static const u8 sCreditsText_23[] = _("pokeemerald");
static const struct CreditsEntry sCreditsEntry_23 = {0, FALSE, sCreditsText_23};
static const u8 sCreditsText_24[] = _("pokefirered");
static const struct CreditsEntry sCreditsEntry_24 = {0, FALSE, sCreditsText_24};
static const u8 sCreditsText_25[] = _("Johto Maps");
static const struct CreditsEntry sCreditsEntry_25 = {0, TRUE, sCreditsText_25};
static const u8 sCreditsText_26[] = _("Heart & Soul");
static const struct CreditsEntry sCreditsEntry_26 = {0, FALSE, sCreditsText_26};
static const u8 sCreditsText_27[] = _("Based on the Original Games");
static const struct CreditsEntry sCreditsEntry_27 = {0, TRUE, sCreditsText_27};
static const u8 sCreditsText_28[] = _("POKéMON Emerald");
static const struct CreditsEntry sCreditsEntry_28 = {0, FALSE, sCreditsText_28};
static const u8 sCreditsText_29[] = _("POKéMON FireRed & LeafGreen");
static const struct CreditsEntry sCreditsEntry_29 = {0, FALSE, sCreditsText_29};
static const u8 sCreditsText_30[] = _("POKéMON HeartGold & SoulSilver");
static const struct CreditsEntry sCreditsEntry_30 = {0, FALSE, sCreditsText_30};
static const u8 sCreditsText_31[] = _("Director");
static const struct CreditsEntry sCreditsEntry_31 = {0, TRUE, sCreditsText_31};
static const u8 sCreditsText_32[] = _("Shigeki Morimoto");
static const struct CreditsEntry sCreditsEntry_32 = {0, FALSE, sCreditsText_32};
static const u8 sCreditsText_33[] = _("Art Director");
static const struct CreditsEntry sCreditsEntry_33 = {0, TRUE, sCreditsText_33};
static const u8 sCreditsText_34[] = _("Ken Sugimori");
static const struct CreditsEntry sCreditsEntry_34 = {0, FALSE, sCreditsText_34};
static const u8 sCreditsText_35[] = _("World Director");
static const struct CreditsEntry sCreditsEntry_35 = {0, TRUE, sCreditsText_35};
static const u8 sCreditsText_36[] = _("Junichi Masuda");
static const struct CreditsEntry sCreditsEntry_36 = {0, FALSE, sCreditsText_36};
static const u8 sCreditsText_37[] = _("Music Composition");
static const struct CreditsEntry sCreditsEntry_37 = {0, TRUE, sCreditsText_37};
static const u8 sCreditsText_38[] = _("Go Ichinose");
static const struct CreditsEntry sCreditsEntry_38 = {0, FALSE, sCreditsText_38};
static const u8 sCreditsText_39[] = _("Morikazu Aoki");
static const struct CreditsEntry sCreditsEntry_39 = {0, FALSE, sCreditsText_39};
static const u8 sCreditsText_40[] = _("Hitomi Sato");
static const struct CreditsEntry sCreditsEntry_40 = {0, FALSE, sCreditsText_40};
static const u8 sCreditsText_41[] = _("Executive Director");
static const struct CreditsEntry sCreditsEntry_41 = {0, TRUE, sCreditsText_41};
static const u8 sCreditsText_42[] = _("Satoshi Tajiri");
static const struct CreditsEntry sCreditsEntry_42 = {0, FALSE, sCreditsText_42};
static const u8 sCreditsText_43[] = _("POKéMON");
static const struct CreditsEntry sCreditsEntry_43 = {0, TRUE, sCreditsText_43};
static const u8 sCreditsText_44[] = _("GAME FREAK inc.");
static const struct CreditsEntry sCreditsEntry_44 = {0, FALSE, sCreditsText_44};
static const u8 sCreditsText_45[] = _("Nintendo");
static const struct CreditsEntry sCreditsEntry_45 = {0, FALSE, sCreditsText_45};
static const u8 sCreditsText_46[] = _("Creatures Inc.");
static const struct CreditsEntry sCreditsEntry_46 = {0, FALSE, sCreditsText_46};
static const u8 sCreditsText_47[] = _("Thank you for playing!");
static const struct CreditsEntry sCreditsEntry_47 = {0, FALSE, sCreditsText_47};

#define _ &sCreditsEntry_EmptyString
static const struct CreditsEntry *const sCreditsEntryPointerTable[PAGE_COUNT][ENTRIES_PER_PAGE] =
{
    [PAGE_TITLE] = {
        _,
        &sCreditsEntry_00, // POKéMON PLASTIC OX
        &sCreditsEntry_01, // Credits
        _,
        _,
    },
    [PAGE_DEVELOPMENT] = {
        _,
        &sCreditsEntry_02, // Development
        &sCreditsEntry_03, // Costa
        _,
        _,
    },
    [PAGE_LOVE_LETTER] = {
        _,
        &sCreditsEntry_04, // This game is a love letter
        &sCreditsEntry_05, // to my childhood.
        _,
        _,
    },
    [PAGE_DEDICATION] = {
        _,
        &sCreditsEntry_06, // Dedicated to my brother
        &sCreditsEntry_07, // JD Costa
        _,
        _,
    },
    [PAGE_THANKS_PLAYTESTING] = {
        _,
        &sCreditsEntry_08, // Special Thanks
        &sCreditsEntry_07, // JD Costa
        &sCreditsEntry_09, // for playtesting
        _,
    },
    [PAGE_THANKS_METAMON] = {
        &sCreditsEntry_08, // Special Thanks
        &sCreditsEntry_10, // Jake Grigsby
        &sCreditsEntry_11, // for the Metamon project,
        &sCreditsEntry_12, // the original base
        &sCreditsEntry_13, // for the improved AI
    },
    [PAGE_THANKS_TEAMS] = {
        &sCreditsEntry_08, // Special Thanks
        &sCreditsEntry_14, // Joaf
        &sCreditsEntry_15, // for providing teams
        &sCreditsEntry_16, // for model training
        _,
    },
    [PAGE_ENGINE] = {
        &sCreditsEntry_17, // Game Engine
        &sCreditsEntry_18, // pokeemerald-expansion
        &sCreditsEntry_19, // RHH (Rom Hacking Hideout)
        &sCreditsEntry_20, // and all of its contributors
        _,
    },
    [PAGE_DECOMPILATION] = {
        &sCreditsEntry_21, // Decompilation
        &sCreditsEntry_22, // pret
        &sCreditsEntry_23, // pokeemerald
        &sCreditsEntry_24, // pokefirered
        _,
    },
    [PAGE_JOHTO_MAPS] = {
        _,
        &sCreditsEntry_25, // Johto Maps
        &sCreditsEntry_26, // Heart & Soul
        _,
        _,
    },
    [PAGE_ORIGINAL_GAMES] = {
        &sCreditsEntry_27, // Based on the Original Games
        &sCreditsEntry_28, // POKéMON Emerald
        &sCreditsEntry_29, // POKéMON FireRed & LeafGreen
        &sCreditsEntry_30, // POKéMON HeartGold & SoulSilver
        _,
    },
    [PAGE_DIRECTOR] = {
        _,
        &sCreditsEntry_31, // Director
        &sCreditsEntry_32, // Shigeki Morimoto
        _,
        _,
    },
    [PAGE_ART_DIRECTOR] = {
        _,
        &sCreditsEntry_33, // Art Director
        &sCreditsEntry_34, // Ken Sugimori
        _,
        _,
    },
    [PAGE_WORLD_DIRECTOR] = {
        _,
        &sCreditsEntry_35, // World Director
        &sCreditsEntry_36, // Junichi Masuda
        _,
        _,
    },
    [PAGE_MUSIC_COMPOSITION] = {
        &sCreditsEntry_37, // Music Composition
        &sCreditsEntry_38, // Go Ichinose
        &sCreditsEntry_36, // Junichi Masuda
        &sCreditsEntry_39, // Morikazu Aoki
        &sCreditsEntry_40, // Hitomi Sato
    },
    [PAGE_EXECUTIVE_DIRECTOR] = {
        _,
        &sCreditsEntry_41, // Executive Director
        &sCreditsEntry_42, // Satoshi Tajiri
        _,
        _,
    },
    [PAGE_POKEMON_BY] = {
        &sCreditsEntry_43, // POKéMON
        &sCreditsEntry_44, // GAME FREAK inc.
        &sCreditsEntry_45, // Nintendo
        &sCreditsEntry_46, // Creatures Inc.
        _,
    },
    [PAGE_THANK_YOU] = {
        _,
        _,
        &sCreditsEntry_47, // Thank you for playing!
        _,
        _,
    },
};
#undef _
