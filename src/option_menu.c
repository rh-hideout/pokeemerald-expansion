#include "global.h"
#include "option_menu.h"
#include "bg.h"
#include "difficulty.h"
#include "gpu_regs.h"
#include "international_string_util.h"
#include "main.h"
#include "menu.h"
#include "palette.h"
#include "scanline_effect.h"
#include "sprite.h"
#include "strings.h"
#include "task.h"
#include "text.h"
#include "text_window.h"
#include "window.h"
#include "gba/m4a_internal.h"
#include "constants/rgb.h"

#define tMenuSelection data[0]
#define tTextSpeed data[1]
#define tBattleSceneOff data[2]
#define tAutoRun data[13]
#define tDoubleWild data[3]
#define tDynamicWild data[4]
#define tDynamicTrainer data[10]
#define tBattleStyle data[5]
#define tSound data[6]
#define tButtonMode data[7]
#define tWindowFrameType data[8]
#define tDifficulty data[11]
#define tScrollOffset data[9]
#define tExpShare data[12]
#define tFollower data[14]
#define tTypeEffectiveness data[15]

#define OPTION_VISIBLE_COUNT 7

enum
{
    MENUITEM_TEXTSPEED,
    MENUITEM_BATTLESCENE,
    MENUITEM_AUTORUN,
    MENUITEM_FOLLOWER,
    MENUITEM_EXPSHARE,
    MENUITEM_DOUBLEWILD,
    MENUITEM_SHINYODDS,
    MENUITEM_DYNAMICLEVEL,
    MENUITEM_DYNAMICTRAINER,
    MENUITEM_BATTLESTYLE,
    MENUITEM_TYPEEFFECTIVENESS,
    MENUITEM_SOUND,
    MENUITEM_BUTTONMODE,
    MENUITEM_FRAMETYPE,
    MENUITEM_DIFFICULTY,
    MENUITEM_CANCEL,
    MENUITEM_COUNT,
};

enum
{
    WIN_HEADER,
    WIN_OPTIONS
};

#define YPOS_TEXTSPEED    (MENUITEM_TEXTSPEED * 16)
#define YPOS_BATTLESCENE  (MENUITEM_BATTLESCENE * 16)
#define YPOS_EXPSHARE     (MENUITEM_EXPSHARE * 16)
#define YPOS_DOUBLEWILD   (MENUITEM_DOUBLEWILD * 16)
#define YPOS_DYNAMICLEVEL (MENUITEM_DYNAMICLEVEL * 16)
#define YPOS_DYNAMICTRAINER (MENUITEM_DYNAMICTRAINER * 16)
#define YPOS_BATTLESTYLE  (MENUITEM_BATTLESTYLE * 16)
#define YPOS_SOUND        (MENUITEM_SOUND * 16)
#define YPOS_BUTTONMODE   (MENUITEM_BUTTONMODE * 16)
#define YPOS_FRAMETYPE    (MENUITEM_FRAMETYPE * 16)
#define YPOS_DIFFICULTY   (MENUITEM_DIFFICULTY * 16)

static void Task_OptionMenuFadeIn(u8 taskId);
static void Task_OptionMenuProcessInput(u8 taskId);
static void Task_OptionMenuSave(u8 taskId);
static void Task_OptionMenuFadeOut(u8 taskId);
static void HighlightOptionMenuItem(u8 selection, u8 scrollOffset);
static u8 TextSpeed_ProcessInput(u8 selection);
static void TextSpeed_DrawChoices(u8 selection, u8 relIndex);
static u8 BattleScene_ProcessInput(u8 selection);
static void BattleScene_DrawChoices(u8 selection, u8 relIndex);
static u8 AutoRun_ProcessInput(u8 selection);
static void AutoRun_DrawChoices(u8 selection, u8 relIndex);
static u8 Follower_ProcessInput(u8 selection);
static void Follower_DrawChoices(u8 selection, u8 relIndex);
static u8 ExpShare_ProcessInput(u8 selection);
static void ExpShare_DrawChoices(u8 selection, u8 relIndex);
static u8 DoubleWild_ProcessInput(u8 selection);
static void DoubleWild_DrawChoices(u8 selection, u8 relIndex);
static u8 ShinyOdds_ProcessInput(u8 selection);
static void ShinyOdds_DrawChoices(u8 selection, u8 relIndex);
static u8 DynamicWild_ProcessInput(u8 selection);
static void DynamicWild_DrawChoices(u8 selection, u8 relIndex);
static u8 DynamicTrainer_ProcessInput(u8 selection);
static void DynamicTrainer_DrawChoices(u8 selection, u8 relIndex);
static u8 BattleStyle_ProcessInput(u8 selection);
static void BattleStyle_DrawChoices(u8 selection, u8 relIndex);
static u8 TypeEffectiveness_ProcessInput(u8 selection);
static void TypeEffectiveness_DrawChoices(u8 selection, u8 relIndex);
static u8 Sound_ProcessInput(u8 selection);
static void Sound_DrawChoices(u8 selection, u8 relIndex);
static u8 FrameType_ProcessInput(u8 selection);
static void FrameType_DrawChoices(u8 selection, u8 relIndex);
static u8 ButtonMode_ProcessInput(u8 selection);
static void ButtonMode_DrawChoices(u8 selection, u8 relIndex);
static u8 Difficulty_ProcessInput(u8 selection);
static void Difficulty_DrawChoices(u8 selection, u8 relIndex);
static enum DifficultyLevel DifficultyMenuValueToLevel(u8 selection);
static u8 DifficultyMenuValueFromLevel(enum DifficultyLevel difficulty);
static void DrawHeaderText(void);
static void DrawOptionMenuTexts(u8 taskId);
static void DrawBgWindowFrames(void);

EWRAM_DATA static bool8 sArrowPressed = FALSE;
EWRAM_DATA static u8 sWildShinyOddsSelection;

static const u8 gText_Option[]             = _("OPTION");
static const u8 gText_TextSpeedSlow[]      = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}SLOW");
static const u8 gText_TextSpeedMid[]       = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}MID");
static const u8 gText_TextSpeedFast[]      = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}FAST");
static const u8 gText_BattleSceneOn[]      = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}ON");
static const u8 gText_BattleSceneOff[]     = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}OFF");
static const u8 gText_AutoRunOn[]          = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}ON");
static const u8 gText_AutoRunOff[]         = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}OFF");
static const u8 gText_ExpShareGen6[]       = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}GEN 6");
static const u8 gText_ExpShareGen3[]       = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}GEN 3");
static const u8 gText_WildDoublesOn[]      = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}ON");
static const u8 gText_WildDoublesOff[]     = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}OFF");
static const u8 gText_ShinyOddsDefault[]   = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}DEFAULT");
static const u8 gText_ShinyOdds1000[]      = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}1/1000");
static const u8 gText_ShinyOdds100[]       = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}1/100");
static const u8 gText_ShinyOdds4[]         = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}1/4");
static const u8 gText_DynamicWildOn[]      = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}ON");
static const u8 gText_DynamicWildOff[]     = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}OFF");
static const u8 gText_DynamicTrainerOn[]   = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}ON");
static const u8 gText_DynamicTrainerOff[]  = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}OFF");
static const u8 gText_BattleStyleShift[]   = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}SHIFT");
static const u8 gText_BattleStyleSet[]     = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}SET");
static const u8 gText_TypeEffectivenessOn[]  = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}ON");
static const u8 gText_TypeEffectivenessOff[] = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}OFF");
static const u8 gText_SoundMono[]          = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}MONO");
static const u8 gText_SoundStereo[]        = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}STEREO");
static const u8 gText_FrameType[]          = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}TYPE");
static const u8 gText_FrameTypeNumber[]    = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}");
static const u8 gText_ButtonTypeNormal[]   = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}NORMAL");
static const u8 gText_ButtonTypeLR[]       = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}LR");
static const u8 gText_ButtonTypeLEqualsA[] = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}L=A");
static const u8 gText_DifficultyNormal[]   = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}NORMAL");
static const u8 gText_DifficultyHard[]     = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}HARD");
static const u8 gText_DifficultyEasy[]     = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}EASY");

static const u16 sOptionMenuText_Pal[] = INCBIN_U16("graphics/interface/option_menu_text.gbapal");
// note: this is only used in the Japanese release
static const u8 sEqualSignGfx[] = INCBIN_U8("graphics/interface/option_menu_equals_sign.4bpp");

static const u8 *const sOptionMenuItemsNames[MENUITEM_COUNT] =
{
    [MENUITEM_TEXTSPEED]   = COMPOUND_STRING("TEXT SPEED"),
    [MENUITEM_BATTLESCENE] = COMPOUND_STRING("BATTLE SCENE"),
    [MENUITEM_AUTORUN]     = COMPOUND_STRING("AUTO RUN"),
    [MENUITEM_FOLLOWER]    = COMPOUND_STRING("FOLLOWER"),
    [MENUITEM_EXPSHARE]    = COMPOUND_STRING("EXP. SHARE"),
    [MENUITEM_DOUBLEWILD]  = COMPOUND_STRING("WILD DOUBLES"),
    [MENUITEM_SHINYODDS]   = COMPOUND_STRING("SHINY ODDS"),
    [MENUITEM_DYNAMICLEVEL]= COMPOUND_STRING("DYNAMIC WILD LEVELS"),
    [MENUITEM_DYNAMICTRAINER]= COMPOUND_STRING("DYNAMIC TRAINER LEVELS"),
    [MENUITEM_BATTLESTYLE] = COMPOUND_STRING("BATTLE STYLE"),
    [MENUITEM_TYPEEFFECTIVENESS] = COMPOUND_STRING("TYPE EFFECT"),
    [MENUITEM_SOUND]       = COMPOUND_STRING("SOUND"),
    [MENUITEM_BUTTONMODE]  = COMPOUND_STRING("BUTTON MODE"),
    [MENUITEM_FRAMETYPE]   = COMPOUND_STRING("FRAME"),
    [MENUITEM_DIFFICULTY]  = COMPOUND_STRING("DIFFICULTY"),
    [MENUITEM_CANCEL]      = COMPOUND_STRING("CANCEL"),
};

static const struct WindowTemplate sOptionMenuWinTemplates[] =
{
    [WIN_HEADER] = {
        .bg = 1,
        .tilemapLeft = 2,
        .tilemapTop = 1,
        .width = 26,
        .height = 2,
        .paletteNum = 1,
        .baseBlock = 2
    },
    [WIN_OPTIONS] = {
        .bg = 0,
        .tilemapLeft = 2,
        .tilemapTop = 5,
        .width = 26,
        .height = 14,
        .paletteNum = 1,
        .baseBlock = 0x36
    },
    DUMMY_WIN_TEMPLATE
};

static const struct BgTemplate sOptionMenuBgTemplates[] =
{
    {
        .bg = 1,
        .charBaseIndex = 1,
        .mapBaseIndex = 30,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 0,
        .baseTile = 0
    },
    {
        .bg = 0,
        .charBaseIndex = 1,
        .mapBaseIndex = 31,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 1,
        .baseTile = 0
    }
};

static const u16 sOptionMenuBg_Pal[] = {RGB(17, 18, 31)};

static void MainCB2(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}

static void VBlankCB(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

void CB2_InitOptionMenu(void)
{
    switch (gMain.state)
    {
    default:
    case 0:
        SetVBlankCallback(NULL);
        gMain.state++;
        break;
    case 1:
        DmaClearLarge16(3, (void *)(VRAM), VRAM_SIZE, 0x1000);
        DmaClear32(3, OAM, OAM_SIZE);
        DmaClear16(3, PLTT, PLTT_SIZE);
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        ResetBgsAndClearDma3BusyFlags(0);
        InitBgsFromTemplates(0, sOptionMenuBgTemplates, ARRAY_COUNT(sOptionMenuBgTemplates));
        ChangeBgX(0, 0, BG_COORD_SET);
        ChangeBgY(0, 0, BG_COORD_SET);
        ChangeBgX(1, 0, BG_COORD_SET);
        ChangeBgY(1, 0, BG_COORD_SET);
        ChangeBgX(2, 0, BG_COORD_SET);
        ChangeBgY(2, 0, BG_COORD_SET);
        ChangeBgX(3, 0, BG_COORD_SET);
        ChangeBgY(3, 0, BG_COORD_SET);
        InitWindows(sOptionMenuWinTemplates);
        DeactivateAllTextPrinters();
        SetGpuReg(REG_OFFSET_WIN0H, 0);
        SetGpuReg(REG_OFFSET_WIN0V, 0);
        SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG0);
        SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG0 | WINOUT_WIN01_BG1 | WINOUT_WIN01_CLR);
        SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_BG0 | BLDCNT_EFFECT_DARKEN);
        SetGpuReg(REG_OFFSET_BLDALPHA, 0);
        SetGpuReg(REG_OFFSET_BLDY, 4);
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_WIN0_ON | DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);
        ShowBg(0);
        ShowBg(1);
        gMain.state++;
        break;
    case 2:
        ResetPaletteFade();
        ScanlineEffect_Stop();
        ResetTasks();
        ResetSpriteData();
        gMain.state++;
        break;
    case 3:
        LoadBgTiles(1, GetWindowFrameTilesPal(gSaveBlock2Ptr->optionsWindowFrameType)->tiles, 0x120, 0x1A2);
        gMain.state++;
        break;
    case 4:
        LoadPalette(sOptionMenuBg_Pal, BG_PLTT_ID(0), sizeof(sOptionMenuBg_Pal));
        LoadPalette(GetWindowFrameTilesPal(gSaveBlock2Ptr->optionsWindowFrameType)->pal, BG_PLTT_ID(7), PLTT_SIZE_4BPP);
        gMain.state++;
        break;
    case 5:
        LoadPalette(sOptionMenuText_Pal, BG_PLTT_ID(1), sizeof(sOptionMenuText_Pal));
        gMain.state++;
        break;
    case 6:
        PutWindowTilemap(WIN_HEADER);
        DrawHeaderText();
        gMain.state++;
        break;
    case 7:
        gMain.state++;
        break;
    case 8:
        PutWindowTilemap(WIN_OPTIONS);
        gMain.state++;
    case 9:
        DrawBgWindowFrames();
        gMain.state++;
        break;
    case 10:
    {
        u8 taskId = CreateTask(Task_OptionMenuFadeIn, 0);

        gTasks[taskId].tMenuSelection = 0;
        gTasks[taskId].tTextSpeed = gSaveBlock2Ptr->optionsTextSpeed;
        gTasks[taskId].tBattleSceneOff = gSaveBlock2Ptr->optionsBattleSceneOff;
        gTasks[taskId].tAutoRun = gSaveBlock2Ptr->optionsAutoRun ? 0 : 1;
        gTasks[taskId].tFollower = gSaveBlock2Ptr->optionsFollowerPokemon ? 0 : 1;
        gTasks[taskId].tExpShare = gSaveBlock2Ptr->optionsExpShare ? 0 : 1;
        gTasks[taskId].tDoubleWild = gSaveBlock2Ptr->optionsForceDoubleWildBattles ? 0 : 1;
        sWildShinyOddsSelection = gSaveBlock2Ptr->optionsWildShinyOdds;
        if (sWildShinyOddsSelection > SHINY_ODDS_OPTION_1_IN_4)
            sWildShinyOddsSelection = SHINY_ODDS_OPTION_DEFAULT;
        gTasks[taskId].tDynamicWild = gSaveBlock2Ptr->optionsDynamicWildLevels ? 0 : 1;
        gTasks[taskId].tDynamicTrainer = gSaveBlock2Ptr->optionsDynamicTrainerLevels ? 0 : 1;
        gTasks[taskId].tBattleStyle = gSaveBlock2Ptr->optionsBattleStyle;
        gTasks[taskId].tTypeEffectiveness = gSaveBlock2Ptr->optionsHideEffectiveness ? 1 : 0;
        gTasks[taskId].tSound = gSaveBlock2Ptr->optionsSound;
        gTasks[taskId].tButtonMode = gSaveBlock2Ptr->optionsButtonMode;
        gTasks[taskId].tWindowFrameType = gSaveBlock2Ptr->optionsWindowFrameType;
        gTasks[taskId].tDifficulty = DifficultyMenuValueFromLevel(GetCurrentDifficultyLevel());
        gTasks[taskId].tScrollOffset = 0;

        DrawOptionMenuTexts(taskId);
        HighlightOptionMenuItem(gTasks[taskId].tMenuSelection, gTasks[taskId].tScrollOffset);

        CopyWindowToVram(WIN_OPTIONS, COPYWIN_FULL);
        gMain.state++;
        break;
    }
    case 11:
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetVBlankCallback(VBlankCB);
        SetMainCallback2(MainCB2);
        return;
    }
}

static void Task_OptionMenuFadeIn(u8 taskId)
{
    if (!gPaletteFade.active)
        gTasks[taskId].func = Task_OptionMenuProcessInput;
}

static void Task_OptionMenuProcessInput(u8 taskId)
{
    if (JOY_NEW(A_BUTTON))
    {
        if (gTasks[taskId].tMenuSelection == MENUITEM_CANCEL)
            gTasks[taskId].func = Task_OptionMenuSave;
    }
    else if (JOY_NEW(B_BUTTON))
    {
        gTasks[taskId].func = Task_OptionMenuSave;
    }
    else if (JOY_NEW(DPAD_UP))
    {
        u8 prevScroll = gTasks[taskId].tScrollOffset;

        if (gTasks[taskId].tMenuSelection > 0)
            gTasks[taskId].tMenuSelection--;
        else
            gTasks[taskId].tMenuSelection = MENUITEM_CANCEL;

        if (gTasks[taskId].tMenuSelection < gTasks[taskId].tScrollOffset)
            gTasks[taskId].tScrollOffset = gTasks[taskId].tMenuSelection;
        else if (gTasks[taskId].tMenuSelection >= gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
            gTasks[taskId].tScrollOffset = gTasks[taskId].tMenuSelection - OPTION_VISIBLE_COUNT + 1;

        if (gTasks[taskId].tScrollOffset != prevScroll)
            DrawOptionMenuTexts(taskId);

        HighlightOptionMenuItem(gTasks[taskId].tMenuSelection, gTasks[taskId].tScrollOffset);
    }
    else if (JOY_NEW(DPAD_DOWN))
    {
        u8 prevScroll = gTasks[taskId].tScrollOffset;

        if (gTasks[taskId].tMenuSelection < MENUITEM_CANCEL)
            gTasks[taskId].tMenuSelection++;
        else
            gTasks[taskId].tMenuSelection = 0;

        if (gTasks[taskId].tMenuSelection < gTasks[taskId].tScrollOffset)
            gTasks[taskId].tScrollOffset = gTasks[taskId].tMenuSelection;
        else if (gTasks[taskId].tMenuSelection >= gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
            gTasks[taskId].tScrollOffset = gTasks[taskId].tMenuSelection - OPTION_VISIBLE_COUNT + 1;

        if (gTasks[taskId].tScrollOffset != prevScroll)
            DrawOptionMenuTexts(taskId);

        HighlightOptionMenuItem(gTasks[taskId].tMenuSelection, gTasks[taskId].tScrollOffset);
    }
    else
    {
        u8 previousOption;
        u8 menuIndex = gTasks[taskId].tMenuSelection;
        u8 relIndex;

        switch (menuIndex)
        {
        case MENUITEM_TEXTSPEED:
            previousOption = gTasks[taskId].tTextSpeed;
            gTasks[taskId].tTextSpeed = TextSpeed_ProcessInput(gTasks[taskId].tTextSpeed);

            if (previousOption != gTasks[taskId].tTextSpeed)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    TextSpeed_DrawChoices(gTasks[taskId].tTextSpeed, relIndex);
                }
            }
            break;
        case MENUITEM_BATTLESCENE:
            previousOption = gTasks[taskId].tBattleSceneOff;
            gTasks[taskId].tBattleSceneOff = BattleScene_ProcessInput(gTasks[taskId].tBattleSceneOff);

            if (previousOption != gTasks[taskId].tBattleSceneOff)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    BattleScene_DrawChoices(gTasks[taskId].tBattleSceneOff, relIndex);
                }
            }
            break;
        case MENUITEM_AUTORUN:
            previousOption = gTasks[taskId].tAutoRun;
            gTasks[taskId].tAutoRun = AutoRun_ProcessInput(gTasks[taskId].tAutoRun);

            if (previousOption != gTasks[taskId].tAutoRun)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    AutoRun_DrawChoices(gTasks[taskId].tAutoRun, relIndex);
                }
            }
            break;
        case MENUITEM_FOLLOWER:
            previousOption = gTasks[taskId].tFollower;
            gTasks[taskId].tFollower = Follower_ProcessInput(gTasks[taskId].tFollower);

            if (previousOption != gTasks[taskId].tFollower)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    Follower_DrawChoices(gTasks[taskId].tFollower, relIndex);
                }
            }
            break;
        case MENUITEM_EXPSHARE:
            previousOption = gTasks[taskId].tExpShare;
            gTasks[taskId].tExpShare = ExpShare_ProcessInput(gTasks[taskId].tExpShare);

            if (previousOption != gTasks[taskId].tExpShare)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    ExpShare_DrawChoices(gTasks[taskId].tExpShare, relIndex);
                }
            }
            break;
        case MENUITEM_DOUBLEWILD:
            previousOption = gTasks[taskId].tDoubleWild;
            gTasks[taskId].tDoubleWild = DoubleWild_ProcessInput(gTasks[taskId].tDoubleWild);

            if (previousOption != gTasks[taskId].tDoubleWild)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    DoubleWild_DrawChoices(gTasks[taskId].tDoubleWild, relIndex);
                }
            }
            break;
        case MENUITEM_SHINYODDS:
            previousOption = sWildShinyOddsSelection;
            sWildShinyOddsSelection = ShinyOdds_ProcessInput(sWildShinyOddsSelection);

            if (previousOption != sWildShinyOddsSelection)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    ShinyOdds_DrawChoices(sWildShinyOddsSelection, relIndex);
                }
            }
            break;
        case MENUITEM_DYNAMICLEVEL:
            previousOption = gTasks[taskId].tDynamicWild;
            gTasks[taskId].tDynamicWild = DynamicWild_ProcessInput(gTasks[taskId].tDynamicWild);

            if (previousOption != gTasks[taskId].tDynamicWild)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    DynamicWild_DrawChoices(gTasks[taskId].tDynamicWild, relIndex);
                }
            }
            break;
        case MENUITEM_DYNAMICTRAINER:
            previousOption = gTasks[taskId].tDynamicTrainer;
            gTasks[taskId].tDynamicTrainer = DynamicTrainer_ProcessInput(gTasks[taskId].tDynamicTrainer);

            if (previousOption != gTasks[taskId].tDynamicTrainer)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    DynamicTrainer_DrawChoices(gTasks[taskId].tDynamicTrainer, relIndex);
                }
            }
            break;
        case MENUITEM_BATTLESTYLE:
            previousOption = gTasks[taskId].tBattleStyle;
            gTasks[taskId].tBattleStyle = BattleStyle_ProcessInput(gTasks[taskId].tBattleStyle);

            if (previousOption != gTasks[taskId].tBattleStyle)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    BattleStyle_DrawChoices(gTasks[taskId].tBattleStyle, relIndex);
                }
            }
            break;
        case MENUITEM_TYPEEFFECTIVENESS:
            previousOption = gTasks[taskId].tTypeEffectiveness;
            gTasks[taskId].tTypeEffectiveness = TypeEffectiveness_ProcessInput(gTasks[taskId].tTypeEffectiveness);

            if (previousOption != gTasks[taskId].tTypeEffectiveness)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    TypeEffectiveness_DrawChoices(gTasks[taskId].tTypeEffectiveness, relIndex);
                }
            }
            break;
        case MENUITEM_SOUND:
            previousOption = gTasks[taskId].tSound;
            gTasks[taskId].tSound = Sound_ProcessInput(gTasks[taskId].tSound);

            if (previousOption != gTasks[taskId].tSound)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    Sound_DrawChoices(gTasks[taskId].tSound, relIndex);
                }
            }
            break;
        case MENUITEM_BUTTONMODE:
            previousOption = gTasks[taskId].tButtonMode;
            gTasks[taskId].tButtonMode = ButtonMode_ProcessInput(gTasks[taskId].tButtonMode);

            if (previousOption != gTasks[taskId].tButtonMode)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    ButtonMode_DrawChoices(gTasks[taskId].tButtonMode, relIndex);
                }
            }
            break;
        case MENUITEM_FRAMETYPE:
            previousOption = gTasks[taskId].tWindowFrameType;
            gTasks[taskId].tWindowFrameType = FrameType_ProcessInput(gTasks[taskId].tWindowFrameType);

            if (previousOption != gTasks[taskId].tWindowFrameType)
            {
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    FrameType_DrawChoices(gTasks[taskId].tWindowFrameType, relIndex);
                }
            }
            break;
        case MENUITEM_DIFFICULTY:
            previousOption = gTasks[taskId].tDifficulty;
            gTasks[taskId].tDifficulty = Difficulty_ProcessInput(gTasks[taskId].tDifficulty);

            if (previousOption != gTasks[taskId].tDifficulty)
            {
                SetCurrentDifficultyLevel(DifficultyMenuValueToLevel(gTasks[taskId].tDifficulty));
                if (menuIndex >= gTasks[taskId].tScrollOffset && menuIndex < gTasks[taskId].tScrollOffset + OPTION_VISIBLE_COUNT)
                {
                    relIndex = menuIndex - gTasks[taskId].tScrollOffset;
                    Difficulty_DrawChoices(gTasks[taskId].tDifficulty, relIndex);
                }
            }
            break;
        default:
            return;
        }

        if (sArrowPressed)
        {
            sArrowPressed = FALSE;
            CopyWindowToVram(WIN_OPTIONS, COPYWIN_GFX);
        }
    }
}

static void Task_OptionMenuSave(u8 taskId)
{
    gSaveBlock2Ptr->optionsTextSpeed = gTasks[taskId].tTextSpeed;
    gSaveBlock2Ptr->optionsBattleSceneOff = gTasks[taskId].tBattleSceneOff;
    gSaveBlock2Ptr->optionsAutoRun = gTasks[taskId].tAutoRun ? FALSE : TRUE;
    gSaveBlock2Ptr->optionsFollowerPokemon = gTasks[taskId].tFollower ? FALSE : TRUE;
    gSaveBlock2Ptr->optionsExpShare = gTasks[taskId].tExpShare ? FALSE : TRUE;
    gSaveBlock2Ptr->optionsForceDoubleWildBattles = gTasks[taskId].tDoubleWild ? FALSE : TRUE;
    gSaveBlock2Ptr->optionsWildShinyOdds = sWildShinyOddsSelection;
    gSaveBlock2Ptr->optionsDynamicWildLevels = gTasks[taskId].tDynamicWild ? FALSE : TRUE;
    gSaveBlock2Ptr->optionsDynamicTrainerLevels = gTasks[taskId].tDynamicTrainer ? FALSE : TRUE;
    gSaveBlock2Ptr->optionsBattleStyle = gTasks[taskId].tBattleStyle;
    gSaveBlock2Ptr->optionsHideEffectiveness = gTasks[taskId].tTypeEffectiveness ? TRUE : FALSE;
    gSaveBlock2Ptr->optionsSound = gTasks[taskId].tSound;
    gSaveBlock2Ptr->optionsButtonMode = gTasks[taskId].tButtonMode;
    gSaveBlock2Ptr->optionsWindowFrameType = gTasks[taskId].tWindowFrameType;
    SetCurrentDifficultyLevel(DifficultyMenuValueToLevel(gTasks[taskId].tDifficulty));

    BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
    gTasks[taskId].func = Task_OptionMenuFadeOut;
}

static void Task_OptionMenuFadeOut(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        DestroyTask(taskId);
        FreeAllWindowBuffers();
        SetMainCallback2(gMain.savedCallback);
    }
}

static void HighlightOptionMenuItem(u8 index, u8 scrollOffset)
{
    u8 relIndex;

    if (index < scrollOffset)
        relIndex = 0;
    else
        relIndex = index - scrollOffset;

    SetGpuReg(REG_OFFSET_WIN0H, WIN_RANGE(16, DISPLAY_WIDTH - 16));
    SetGpuReg(REG_OFFSET_WIN0V, WIN_RANGE(relIndex * 16 + 40, relIndex * 16 + 56));
}

static void DrawOptionMenuChoice(const u8 *text, u8 x, u8 y, u8 style)
{
    u8 dst[16];
    u16 i;

    for (i = 0; *text != EOS && i < ARRAY_COUNT(dst) - 1; i++)
        dst[i] = *(text++);

    if (style != 0)
    {
        dst[2] = TEXT_COLOR_RED;
        dst[5] = TEXT_COLOR_LIGHT_RED;
    }

    dst[i] = EOS;
    AddTextPrinterParameterized(WIN_OPTIONS, FONT_NORMAL, dst, x, y + 1, TEXT_SKIP_DRAW, NULL);
}

static u8 TextSpeed_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_RIGHT))
    {
        if (selection <= 1)
            selection++;
        else
            selection = 0;

        sArrowPressed = TRUE;
    }
    if (JOY_NEW(DPAD_LEFT))
    {
        if (selection != 0)
            selection--;
        else
            selection = 2;

        sArrowPressed = TRUE;
    }
    return selection;
}

static void TextSpeed_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[3];
    s32 widthSlow, widthMid, widthFast, xMid;
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[2] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_TextSpeedSlow, 104, y, styles[0]);

    widthSlow = GetStringWidth(FONT_NORMAL, gText_TextSpeedSlow, 0);
    widthMid = GetStringWidth(FONT_NORMAL, gText_TextSpeedMid, 0);
    widthFast = GetStringWidth(FONT_NORMAL, gText_TextSpeedFast, 0);

    widthMid -= 94;
    xMid = (widthSlow - widthMid - widthFast) / 2 + 104;
    DrawOptionMenuChoice(gText_TextSpeedMid, xMid, y, styles[1]);

    DrawOptionMenuChoice(gText_TextSpeedFast, GetStringRightAlignXOffset(FONT_NORMAL, gText_TextSpeedFast, 198), y, styles[2]);
}

static u8 BattleScene_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void BattleScene_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_BattleSceneOn, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_BattleSceneOff, GetStringRightAlignXOffset(FONT_NORMAL, gText_BattleSceneOff, 198), y, styles[1]);
}

static u8 AutoRun_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void AutoRun_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_AutoRunOn, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_AutoRunOff, GetStringRightAlignXOffset(FONT_NORMAL, gText_AutoRunOff, 198), y, styles[1]);
}

static u8 Follower_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void Follower_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_AutoRunOn, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_AutoRunOff, GetStringRightAlignXOffset(FONT_NORMAL, gText_AutoRunOff, 198), y, styles[1]);
}

static u8 ExpShare_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void ExpShare_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_ExpShareGen6, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_ExpShareGen3, GetStringRightAlignXOffset(FONT_NORMAL, gText_ExpShareGen3, 198), y, styles[1]);
}

static u8 DoubleWild_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void DoubleWild_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_WildDoublesOn, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_WildDoublesOff, GetStringRightAlignXOffset(FONT_NORMAL, gText_WildDoublesOff, 198), y, styles[1]);
}

static u8 ShinyOdds_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_RIGHT))
    {
        if (selection < SHINY_ODDS_OPTION_1_IN_4)
            selection++;
        else
            selection = SHINY_ODDS_OPTION_DEFAULT;

        sArrowPressed = TRUE;
    }
    if (JOY_NEW(DPAD_LEFT))
    {
        if (selection != SHINY_ODDS_OPTION_DEFAULT)
            selection--;
        else
            selection = SHINY_ODDS_OPTION_1_IN_4;

        sArrowPressed = TRUE;
    }
    return selection;
}

static void ShinyOdds_DrawChoices(u8 selection, u8 relIndex)
{
    static const u8 *const sChoices[] =
    {
        gText_ShinyOddsDefault,
        gText_ShinyOdds1000,
        gText_ShinyOdds100,
        gText_ShinyOdds4,
    };
    s32 widths[ARRAY_COUNT(sChoices)];
    s32 totalWidth = 0;
    s32 gap;
    s32 x = 80;
    u8 styles[ARRAY_COUNT(sChoices)] = {0};
    u8 y = relIndex * 16;
    u8 i;

    styles[selection] = 1;
    for (i = 0; i < ARRAY_COUNT(sChoices); i++)
    {
        widths[i] = GetStringWidth(FONT_NORMAL, sChoices[i], 0);
        totalWidth += widths[i];
    }
    gap = (208 - x - totalWidth) / (ARRAY_COUNT(sChoices) - 1);

    for (i = 0; i < ARRAY_COUNT(sChoices); i++)
    {
        DrawOptionMenuChoice(sChoices[i], x, y, styles[i]);
        x += widths[i] + gap;
    }
}

static u8 DynamicWild_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void DynamicWild_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_DynamicWildOn, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_DynamicWildOff, GetStringRightAlignXOffset(FONT_NORMAL, gText_DynamicWildOff, 198), y, styles[1]);
}

static u8 DynamicTrainer_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void DynamicTrainer_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_DynamicTrainerOn, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_DynamicTrainerOff, GetStringRightAlignXOffset(FONT_NORMAL, gText_DynamicTrainerOff, 198), y, styles[1]);
}

static u8 BattleStyle_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void BattleStyle_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_BattleStyleShift, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_BattleStyleSet, GetStringRightAlignXOffset(FONT_NORMAL, gText_BattleStyleSet, 198), y, styles[1]);
}

static u8 TypeEffectiveness_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        sArrowPressed = TRUE;
    }

    return selection;
}

static void TypeEffectiveness_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_TypeEffectivenessOn, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_TypeEffectivenessOff, GetStringRightAlignXOffset(FONT_NORMAL, gText_TypeEffectivenessOff, 198), y, styles[1]);
}

static u8 Sound_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_LEFT | DPAD_RIGHT))
    {
        selection ^= 1;
        SetPokemonCryStereo(selection);
        sArrowPressed = TRUE;
    }

    return selection;
}

static void Sound_DrawChoices(u8 selection, u8 relIndex)
{
    u8 styles[2];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_SoundMono, 104, y, styles[0]);
    DrawOptionMenuChoice(gText_SoundStereo, GetStringRightAlignXOffset(FONT_NORMAL, gText_SoundStereo, 198), y, styles[1]);
}

static u8 FrameType_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_RIGHT))
    {
        if (selection < WINDOW_FRAMES_COUNT - 1)
            selection++;
        else
            selection = 0;

        LoadBgTiles(1, GetWindowFrameTilesPal(selection)->tiles, 0x120, 0x1A2);
        LoadPalette(GetWindowFrameTilesPal(selection)->pal, BG_PLTT_ID(7), PLTT_SIZE_4BPP);
        sArrowPressed = TRUE;
    }
    if (JOY_NEW(DPAD_LEFT))
    {
        if (selection != 0)
            selection--;
        else
            selection = WINDOW_FRAMES_COUNT - 1;

        LoadBgTiles(1, GetWindowFrameTilesPal(selection)->tiles, 0x120, 0x1A2);
        LoadPalette(GetWindowFrameTilesPal(selection)->pal, BG_PLTT_ID(7), PLTT_SIZE_4BPP);
        sArrowPressed = TRUE;
    }
    return selection;
}

static void FrameType_DrawChoices(u8 selection, u8 relIndex)
{
    u8 text[16] = {EOS};
    u8 n = selection + 1;
    u16 i;
    u8 y = relIndex * 16;

    for (i = 0; gText_FrameTypeNumber[i] != EOS && i <= 5; i++)
        text[i] = gText_FrameTypeNumber[i];

    // Convert a number to decimal string
    if (n / 10 != 0)
    {
        text[i] = n / 10 + CHAR_0;
        i++;
        text[i] = n % 10 + CHAR_0;
        i++;
    }
    else
    {
        text[i] = n % 10 + CHAR_0;
        i++;
        text[i] = CHAR_SPACER;
        i++;
    }

    text[i] = EOS;

    DrawOptionMenuChoice(gText_FrameType, 104, y, 0);
    DrawOptionMenuChoice(text, 128, y, 1);
}

static u8 ButtonMode_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_RIGHT))
    {
        if (selection <= 1)
            selection++;
        else
            selection = 0;

        sArrowPressed = TRUE;
    }
    if (JOY_NEW(DPAD_LEFT))
    {
        if (selection != 0)
            selection--;
        else
            selection = 2;

        sArrowPressed = TRUE;
    }
    return selection;
}

static void ButtonMode_DrawChoices(u8 selection, u8 relIndex)
{
    s32 widthNormal, widthLR, widthLA, xLR;
    u8 styles[3];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[2] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_ButtonTypeNormal, 104, y, styles[0]);

    widthNormal = GetStringWidth(FONT_NORMAL, gText_ButtonTypeNormal, 0);
    widthLR = GetStringWidth(FONT_NORMAL, gText_ButtonTypeLR, 0);
    widthLA = GetStringWidth(FONT_NORMAL, gText_ButtonTypeLEqualsA, 0);

    widthLR -= 94;
    xLR = (widthNormal - widthLR - widthLA) / 2 + 104;
    DrawOptionMenuChoice(gText_ButtonTypeLR, xLR, y, styles[1]);

    DrawOptionMenuChoice(gText_ButtonTypeLEqualsA, GetStringRightAlignXOffset(FONT_NORMAL, gText_ButtonTypeLEqualsA, 198), y, styles[2]);
}

static enum DifficultyLevel DifficultyMenuValueToLevel(u8 selection)
{
    switch (selection)
    {
    case 0:
        return DIFFICULTY_NORMAL;
    case 1:
        return DIFFICULTY_HARD;
    case 2:
    default:
        return DIFFICULTY_EASY;
    }
}

static u8 DifficultyMenuValueFromLevel(enum DifficultyLevel difficulty)
{
    switch (difficulty)
    {
    case DIFFICULTY_EASY:
        return 2;
    case DIFFICULTY_HARD:
        return 1;
    case DIFFICULTY_NORMAL:
    default:
        return 0;
    }
}

static u8 Difficulty_ProcessInput(u8 selection)
{
    if (JOY_NEW(DPAD_RIGHT))
    {
        if (selection < 2)
            selection++;
        else
            selection = 0;

        sArrowPressed = TRUE;
    }
    if (JOY_NEW(DPAD_LEFT))
    {
        if (selection != 0)
            selection--;
        else
            selection = 2;

        sArrowPressed = TRUE;
    }
    return selection;
}

static void Difficulty_DrawChoices(u8 selection, u8 relIndex)
{
    s32 widthNormal, widthHard, widthEasy, xHard;
    u8 styles[3];
    u8 y = relIndex * 16;

    styles[0] = 0;
    styles[1] = 0;
    styles[2] = 0;
    styles[selection] = 1;

    DrawOptionMenuChoice(gText_DifficultyNormal, 104, y, styles[0]);

    widthNormal = GetStringWidth(FONT_NORMAL, gText_DifficultyNormal, 0);
    widthHard = GetStringWidth(FONT_NORMAL, gText_DifficultyHard, 0);
    widthEasy = GetStringWidth(FONT_NORMAL, gText_DifficultyEasy, 0);

    widthHard -= 94;
    xHard = (widthNormal - widthHard - widthEasy) / 2 + 104;
    DrawOptionMenuChoice(gText_DifficultyHard, xHard, y, styles[1]);

    DrawOptionMenuChoice(gText_DifficultyEasy, GetStringRightAlignXOffset(FONT_NORMAL, gText_DifficultyEasy, 198), y, styles[2]);
}

static void DrawHeaderText(void)
{
    FillWindowPixelBuffer(WIN_HEADER, PIXEL_FILL(1));
    AddTextPrinterParameterized(WIN_HEADER, FONT_NORMAL, gText_Option, 8, 1, TEXT_SKIP_DRAW, NULL);
    CopyWindowToVram(WIN_HEADER, COPYWIN_FULL);
}

static void DrawOptionMenuTexts(u8 taskId)
{
    u8 j;
    u8 scroll = gTasks[taskId].tScrollOffset;

    FillWindowPixelBuffer(WIN_OPTIONS, PIXEL_FILL(1));
    for (j = 0; j < OPTION_VISIBLE_COUNT; j++)
    {
        u8 real = j + scroll;
        if (real >= MENUITEM_COUNT)
            break;

        AddTextPrinterParameterized(WIN_OPTIONS, FONT_NORMAL, sOptionMenuItemsNames[real], 8, (j * 16) + 1, TEXT_SKIP_DRAW, NULL);

        switch (real)
        {
        case MENUITEM_TEXTSPEED:
            TextSpeed_DrawChoices(gTasks[taskId].tTextSpeed, j);
            break;
        case MENUITEM_BATTLESCENE:
            BattleScene_DrawChoices(gTasks[taskId].tBattleSceneOff, j);
            break;
        case MENUITEM_AUTORUN:
            AutoRun_DrawChoices(gTasks[taskId].tAutoRun, j);
            break;
        case MENUITEM_FOLLOWER:
            Follower_DrawChoices(gTasks[taskId].tFollower, j);
            break;
        case MENUITEM_EXPSHARE:
            ExpShare_DrawChoices(gTasks[taskId].tExpShare, j);
            break;
        case MENUITEM_DOUBLEWILD:
            DoubleWild_DrawChoices(gTasks[taskId].tDoubleWild, j);
            break;
        case MENUITEM_SHINYODDS:
            ShinyOdds_DrawChoices(sWildShinyOddsSelection, j);
            break;
        case MENUITEM_DYNAMICLEVEL:
            DynamicWild_DrawChoices(gTasks[taskId].tDynamicWild, j);
            break;
        case MENUITEM_DYNAMICTRAINER:
            DynamicTrainer_DrawChoices(gTasks[taskId].tDynamicTrainer, j);
            break;
        case MENUITEM_BATTLESTYLE:
            BattleStyle_DrawChoices(gTasks[taskId].tBattleStyle, j);
            break;
        case MENUITEM_TYPEEFFECTIVENESS:
            TypeEffectiveness_DrawChoices(gTasks[taskId].tTypeEffectiveness, j);
            break;
        case MENUITEM_SOUND:
            Sound_DrawChoices(gTasks[taskId].tSound, j);
            break;
        case MENUITEM_BUTTONMODE:
            ButtonMode_DrawChoices(gTasks[taskId].tButtonMode, j);
            break;
        case MENUITEM_FRAMETYPE:
            FrameType_DrawChoices(gTasks[taskId].tWindowFrameType, j);
            break;
        case MENUITEM_DIFFICULTY:
            Difficulty_DrawChoices(gTasks[taskId].tDifficulty, j);
            break;
        default:
            break;
        }
    }
    CopyWindowToVram(WIN_OPTIONS, COPYWIN_FULL);
}

#define TILE_TOP_CORNER_L 0x1A2
#define TILE_TOP_EDGE     0x1A3
#define TILE_TOP_CORNER_R 0x1A4
#define TILE_LEFT_EDGE    0x1A5
#define TILE_RIGHT_EDGE   0x1A7
#define TILE_BOT_CORNER_L 0x1A8
#define TILE_BOT_EDGE     0x1A9
#define TILE_BOT_CORNER_R 0x1AA

static void DrawBgWindowFrames(void)
{
    //                     bg, tile,              x, y, width, height, palNum
    // Draw title window frame
    FillBgTilemapBufferRect(1, TILE_TOP_CORNER_L,  1,  0,  1,  1,  7);
    FillBgTilemapBufferRect(1, TILE_TOP_EDGE,      2,  0, 27,  1,  7);
    FillBgTilemapBufferRect(1, TILE_TOP_CORNER_R, 28,  0,  1,  1,  7);
    FillBgTilemapBufferRect(1, TILE_LEFT_EDGE,     1,  1,  1,  2,  7);
    FillBgTilemapBufferRect(1, TILE_RIGHT_EDGE,   28,  1,  1,  2,  7);
    FillBgTilemapBufferRect(1, TILE_BOT_CORNER_L,  1,  3,  1,  1,  7);
    FillBgTilemapBufferRect(1, TILE_BOT_EDGE,      2,  3, 27,  1,  7);
    FillBgTilemapBufferRect(1, TILE_BOT_CORNER_R, 28,  3,  1,  1,  7);

    // Draw options list window frame
    FillBgTilemapBufferRect(1, TILE_TOP_CORNER_L,  1,  4,  1,  1,  7);
    FillBgTilemapBufferRect(1, TILE_TOP_EDGE,      2,  4, 26,  1,  7);
    FillBgTilemapBufferRect(1, TILE_TOP_CORNER_R, 28,  4,  1,  1,  7);
    FillBgTilemapBufferRect(1, TILE_LEFT_EDGE,     1,  5,  1, 18,  7);
    FillBgTilemapBufferRect(1, TILE_RIGHT_EDGE,   28,  5,  1, 18,  7);
    FillBgTilemapBufferRect(1, TILE_BOT_CORNER_L,  1, 19,  1,  1,  7);
    FillBgTilemapBufferRect(1, TILE_BOT_EDGE,      2, 19, 26,  1,  7);
    FillBgTilemapBufferRect(1, TILE_BOT_CORNER_R, 28, 19,  1,  1,  7);

    CopyBgTilemapBufferToVram(1);
}
