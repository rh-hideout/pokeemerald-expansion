#include "global.h"
#include "data.h"
#include "event_data.h"
#include "script.h"
#include "constants/battle.h"

static u16 DifficultyVarFromEnum(enum DifficultyLevel difficulty)
{
    switch (difficulty)
    {
    case DIFFICULTY_EASY:
        return 2;
    case DIFFICULTY_NORMAL:
        return 0;
    case DIFFICULTY_HARD:
        return 1;
    default:
        return 0;
    }
}

static enum DifficultyLevel DifficultyEnumFromVar(u16 var)
{
    switch (var)
    {
    case 0:
        return DIFFICULTY_NORMAL;
    case 1:
        return DIFFICULTY_HARD;
    case 2:
        return DIFFICULTY_EASY;
    default:
        return DIFFICULTY_NORMAL;
    }
}

enum DifficultyLevel GetCurrentDifficultyLevel(void)
{
    if (!B_VAR_DIFFICULTY)
        return DIFFICULTY_NORMAL;

    return DifficultyEnumFromVar(VarGet(B_VAR_DIFFICULTY));
}

void SetCurrentDifficultyLevel(enum DifficultyLevel desiredDifficulty)
{
    if (!B_VAR_DIFFICULTY)
        return;

    if (desiredDifficulty > DIFFICULTY_MAX)
        desiredDifficulty = DIFFICULTY_MAX;

    VarSet(B_VAR_DIFFICULTY, DifficultyVarFromEnum(desiredDifficulty));
}

s32 GetDifficultyBadgeLevelModifier(void)
{
    enum DifficultyLevel difficulty = GetCurrentDifficultyLevel();
    u32 badgeCount = 0;
    s32 i;

    if (difficulty == DIFFICULTY_NORMAL)
        return 0;

    for (i = FLAG_BADGE01_GET; i < FLAG_BADGE01_GET + NUM_BADGES; ++i)
    {
        if (FlagGet(i))
            ++badgeCount;
    }

    if (badgeCount < 2)
        return (difficulty == DIFFICULTY_EASY) ? -1 : 1;
    if (badgeCount < 4)
        return (difficulty == DIFFICULTY_EASY) ? -2 : 2;
    if (badgeCount < 6)
        return (difficulty == DIFFICULTY_EASY) ? -3 : 3;
    if (badgeCount < NUM_BADGES)
        return (difficulty == DIFFICULTY_EASY) ? -4 : 4;
    return (difficulty == DIFFICULTY_EASY) ? -5 : 5;
}

u32 GetDifficultyAdjustedMoney(u32 money)
{
    switch (GetCurrentDifficultyLevel())
    {
    case DIFFICULTY_EASY:
        return money * 2;
    case DIFFICULTY_HARD:
        return money / 2;
    case DIFFICULTY_NORMAL:
    default:
        return money;
    }
}

enum DifficultyLevel GetBattlePartnerDifficultyLevel(u16 partnerId)
{
    enum DifficultyLevel difficulty = GetCurrentDifficultyLevel();

    if (partnerId > TRAINER_PARTNER(PARTNER_NONE))
        partnerId -= TRAINER_PARTNER(PARTNER_NONE);

    if (difficulty == DIFFICULTY_NORMAL)
        return DIFFICULTY_NORMAL;

    if (gBattlePartners[difficulty][partnerId].party == NULL)
        return DIFFICULTY_NORMAL;

    return difficulty;
}

enum DifficultyLevel GetTrainerDifficultyLevel(u16 trainerId)
{
    enum DifficultyLevel difficulty = GetCurrentDifficultyLevel();

    if (difficulty == DIFFICULTY_NORMAL)
        return DIFFICULTY_NORMAL;

    if (gTrainers[difficulty][trainerId].party == NULL)
        return DIFFICULTY_NORMAL;

    return difficulty;
}

void Script_IncreaseDifficulty(void)
{
    enum DifficultyLevel currentDifficulty;

    if (!B_VAR_DIFFICULTY)
        return;

    currentDifficulty = GetCurrentDifficultyLevel();

    if (currentDifficulty >= DIFFICULTY_MAX)
        return;

    Script_RequestEffects(SCREFF_V1);
    Script_RequestWriteVar(B_VAR_DIFFICULTY);

    SetCurrentDifficultyLevel(++currentDifficulty);
}

void Script_DecreaseDifficulty(void)
{
    enum DifficultyLevel currentDifficulty;

    if (!B_VAR_DIFFICULTY)
        return;

    currentDifficulty = GetCurrentDifficultyLevel();

    if (currentDifficulty <= DIFFICULTY_MIN)
        return;

    Script_RequestEffects(SCREFF_V1);
    Script_RequestWriteVar(B_VAR_DIFFICULTY);

    SetCurrentDifficultyLevel(--currentDifficulty);
}

void Script_GetDifficulty(void)
{
    Script_RequestEffects(SCREFF_V1);
    gSpecialVar_Result = GetCurrentDifficultyLevel();
}

void Script_SetDifficulty(struct ScriptContext *ctx)
{
    enum DifficultyLevel desiredDifficulty = ScriptReadByte(ctx);

    Script_RequestEffects(SCREFF_V1);
    Script_RequestWriteVar(B_VAR_DIFFICULTY);

    SetCurrentDifficultyLevel(desiredDifficulty);
}
