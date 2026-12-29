#include "global.h"
#include "battle_main.h"
#include "item.h"
#include "move.h"
#include "string_util.h"
#include "text.h"
#include "strings.h"
#include "union_room_chat.h"

EWRAM_DATA u8 gStringVar1[0x100] = {0};
EWRAM_DATA u8 gStringVar2[0x100] = {0};
EWRAM_DATA u8 gStringVar3[0x100] = {0};
EWRAM_DATA u8 gStringVar4[0x3E8] = {0};
EWRAM_DATA static u8 sUnknownStringVar[16] = {0};

static const u8 sDigits[] = __("0123456789ABCDEF");

static const s32 sPowersOfTen[] =
{
             1,
            10,
           100,
          1000,
         10000,
        100000,
       1000000,
      10000000,
     100000000,
    1000000000,
};

u32 CountDigitsU32(u32 value)
{
    for (u32 i = 1; i < ARRAY_COUNT(sPowersOfTen); i++)
    {
        if (value < sPowersOfTen[i])
            return i;
    }

    return ARRAY_COUNT(sPowersOfTen);
}

u32 CountDigitsS32(s32 value)
{
    return CountDigitsU32(value >= 0 ? (u32)value : -(u32)value);
}

u32 CountBinDigits(u32 value)
{
    if (value == 0)
        return 1;

    u32 digits = 0;

    while (value > 0)
    {
        value /= 2;
        digits++;
    }

    return digits;
}

u32 CountHexDigits(u32 value)
{
    if (value == 0)
        return 1;

    u32 digits = 0;

    while (value > 0)
    {
        value /= 16;
        digits++;
    }

    return digits;
}

u8 *StringCopy_Nickname(u8 *dest, const u8 *src)
{
    u8 i;
    u32 limit = POKEMON_NAME_LENGTH;

    for (i = 0; i < limit; i++)
    {
        dest[i] = src[i];

        if (dest[i] == EOS)
            return &dest[i];
    }

    dest[i] = EOS;
    return &dest[i];
}

u8 *StringGet_Nickname(u8 *str)
{
    u32 i;
    u32 limit = POKEMON_NAME_LENGTH;

    for (i = 0; i < limit; i++)
        if (str[i] == EOS)
            return &str[i];

    str[i] = EOS;
    return &str[i];
}

u8 *StringCopy_PlayerName(u8 *dest, const u8 *src)
{
    s32 i;
    s32 limit = PLAYER_NAME_LENGTH;

    for (i = 0; i < limit; i++)
    {
        dest[i] = src[i];

        if (dest[i] == EOS)
            return &dest[i];
    }

    dest[i] = EOS;
    return &dest[i];
}

u8 *StringCopy(u8 *dest, const u8 *src)
{
    while (*src != EOS)
    {
        *dest = *src;
        dest++;
        src++;
    }

    *dest = EOS;
    return dest;
}

u8 *StringAppend(u8 *dest, const u8 *src)
{
    while (*dest != EOS)
        dest++;

    return StringCopy(dest, src);
}

u8 *StringCopyN(u8 *dest, const u8 *src, u8 n)
{
    u32 i;

    for (i = 0; i < n; i++)
        dest[i] = src[i];

    return &dest[n];
}

u8 *StringAppendN(u8 *dest, const u8 *src, u8 n)
{
    while (*dest != EOS)
        dest++;

    return StringCopyN(dest, src, n);
}

u16 StringLength(const u8 *str)
{
    u16 length = 0;

    while (str[length] != EOS)
        length++;

    return length;
}

u16 StringLineLength(const u8 *str)
{
    u16 length = 0;

    while (str[length] != EOS)
    {
        switch (str[length])
        {
        case CHAR_PROMPT_SCROLL:
        case CHAR_PROMPT_CLEAR:
        case CHAR_NEWLINE:
            return length;
        default:
            length++;
            break;
        }
    }

    return length;
}

s32 StringCompare(const u8 *str1, const u8 *str2)
{
    while (*str1 == *str2)
    {
        if (*str1 == EOS)
            return 0;
        str1++;
        str2++;
    }

    return *str1 - *str2;
}

s32 StringCompareN(const u8 *str1, const u8 *str2, u32 n)
{
    while (*str1 == *str2)
    {
        if (*str1 == EOS)
            return 0;
        str1++;
        str2++;
        if (--n == 0)
            return 0;
    }

    return *str1 - *str2;
}

// 'STR_CONV_MODE_LEFT_ALIGN' sets an upper bound, but not a lower bound.
// In 'printf' parlance it's the precision, whereas for the other modes
// it's the minimum width.
u8 *ConvertIntToDecimalStringN(u8 *dest, s32 value, enum StringConvertMode mode, u8 n)
{
    struct StringBuilder sb = PointerStringBuilderUnchecked(dest);
    if (mode == STR_CONV_MODE_LEFT_ALIGN)
    {
        sb.raiseTruncationError = FALSE;
        SB_AppendDec(&sb, value, mode, min(CountDigits(value), n));
    }
    else
    {
        SB_AppendDec(&sb, value, mode, n);
    }
    return sb.eos;
}

u8 *ConvertUIntToDecimalStringN(u8 *dest, u32 value, enum StringConvertMode mode, u8 n)
{
    struct StringBuilder sb = PointerStringBuilderUnchecked(dest);
    if (mode == STR_CONV_MODE_LEFT_ALIGN)
    {
        sb.raiseTruncationError = FALSE;
        SB_AppendDec(&sb, value, mode, min(CountDigits(value), n));
    }
    else
    {
        SB_AppendDec(&sb, value, mode, n);
    }
    return sb.eos;
}

u8 *ConvertIntToHexStringN(u8 *dest, s32 value, enum StringConvertMode mode, u8 n)
{
    struct StringBuilder sb = PointerStringBuilderUnchecked(dest);
    if (mode == STR_CONV_MODE_LEFT_ALIGN)
    {
        sb.raiseTruncationError = FALSE;
        SB_AppendIntU32(&sb, (u32)value, STR_CONV_BASE_HEX, mode, min(CountHexDigits(value), n));
    }
    else
    {
        SB_AppendIntU32(&sb, (u32)value, STR_CONV_BASE_HEX, mode, n);
    }
    return sb.eos;
}

u8 *StringExpandPlaceholders_Internal(bool32 dry, u8 *dest, const u8 *src)
{
    for (;;)
    {
        u8 c = *src++;
        u8 placeholderId;
        const u8 *expandedString;

        switch (c)
        {
        case PLACEHOLDER_BEGIN:
            placeholderId = *src++;
            expandedString = GetExpandedPlaceholder(placeholderId);
            dest = StringExpandPlaceholders_Internal(dry, dest, expandedString);
            break;
        case EXT_CTRL_CODE_BEGIN:
            if (!dry) *dest = c;
            dest++;
            c = *src++;
            if (!dry) *dest = c;
            dest++;

            switch (c)
            {
            case EXT_CTRL_CODE_RESET_FONT:
            case EXT_CTRL_CODE_PAUSE_UNTIL_PRESS:
            case EXT_CTRL_CODE_FILL_WINDOW:
            case EXT_CTRL_CODE_JPN:
            case EXT_CTRL_CODE_ENG:
            case EXT_CTRL_CODE_PAUSE_MUSIC:
            case EXT_CTRL_CODE_RESUME_MUSIC:
                break;
            case EXT_CTRL_CODE_COLOR_HIGHLIGHT_SHADOW:
            case EXT_CTRL_CODE_TEXT_COLORS:
                if (!dry) *dest = *src;
                dest++;
                src++;
                [[fallthrough]];
            case EXT_CTRL_CODE_PLAY_BGM:
                if (!dry) *dest = *src;
                dest++;
                src++;
                [[fallthrough]];
            default:
                if (!dry) *dest = *src;
                dest++;
                src++;
            }
            break;
        case EOS:
            if (!dry) *dest = EOS;
            return dest;
        case CHAR_PROMPT_SCROLL:
        case CHAR_PROMPT_CLEAR:
        case CHAR_NEWLINE:
        default:
            if (!dry) *dest = c;
            dest++;
        }
    }
}

u32 StringExpandPlaceholdersLength(const u8 *src)
{
    return (u32)StringExpandPlaceholders_Internal(TRUE, 0, src);
}

u8 *StringExpandPlaceholders(u8 *dest, const u8 *src)
{
    return StringExpandPlaceholders_Internal(FALSE, dest, src);
}

u8 *StringBraille(u8 *dest, const u8 *src)
{
    const u8 setBrailleFont[] = {
        EXT_CTRL_CODE_BEGIN,
        EXT_CTRL_CODE_FONT,
        FONT_BRAILLE,
        EOS
    };
    const u8 gotoLine2[] = {
        CHAR_NEWLINE,
        EXT_CTRL_CODE_BEGIN,
        EXT_CTRL_CODE_SHIFT_DOWN,
        2,
        EOS
    };

    dest = StringCopy(dest, setBrailleFont);

    for (;;)
    {
        u8 c = *src++;

        switch (c)
        {
        case EOS:
            *dest = c;
            return dest;
        case CHAR_NEWLINE:
            dest = StringCopy(dest, gotoLine2);
            break;
        default:
            *dest++ = c;
            *dest++ = c + NUM_BRAILLE_CHARS;
            break;
        }
    }
}

static const u8 *ExpandPlaceholder_UnknownStringVar(void)
{
    return sUnknownStringVar;
}

static const u8 *ExpandPlaceholder_PlayerName(void)
{
    return gSaveBlock2Ptr->playerName;
}

static const u8 *ExpandPlaceholder_StringVar1(void)
{
    return gStringVar1;
}

static const u8 *ExpandPlaceholder_StringVar2(void)
{
    return gStringVar2;
}

static const u8 *ExpandPlaceholder_StringVar3(void)
{
    return gStringVar3;
}

static const u8 *ExpandPlaceholder_KunChan(void)
{
    if (gSaveBlock2Ptr->playerGender == TRAINER_GENDER_MALE)
        return gText_ExpandedPlaceholder_Kun;
    else
        return gText_ExpandedPlaceholder_Chan;
}

static const u8 *ExpandPlaceholder_RivalName(void)
{
#if IS_FRLG
    if (gSaveBlock1Ptr->rivalName[0] != EOS)
        return gSaveBlock1Ptr->rivalName;
#endif

    if (gSaveBlock2Ptr->playerGender == TRAINER_GENDER_MALE)
        return (IS_FRLG ? gText_ExpandedPlaceholder_Green : gText_ExpandedPlaceholder_May);
    else
        return (IS_FRLG ? gText_ExpandedPlaceholder_Red : gText_ExpandedPlaceholder_Brendan);
}

static const u8 *ExpandPlaceholder_Version(void)
{
    return gText_ExpandedPlaceholder_Emerald;
}

static const u8 *ExpandPlaceholder_Aqua(void)
{
    return gText_ExpandedPlaceholder_Aqua;
}

static const u8 *ExpandPlaceholder_Magma(void)
{
    return gText_ExpandedPlaceholder_Magma;
}

static const u8 *ExpandPlaceholder_Archie(void)
{
    return gText_ExpandedPlaceholder_Archie;
}

static const u8 *ExpandPlaceholder_Maxie(void)
{
    return gText_ExpandedPlaceholder_Maxie;
}

static const u8 *ExpandPlaceholder_Kyogre(void)
{
    return gText_ExpandedPlaceholder_Kyogre;
}

static const u8 *ExpandPlaceholder_Groudon(void)
{
    return gText_ExpandedPlaceholder_Groudon;
}

static const u8 *ExpandPlaceholder_Region(void)
{
    if (IS_FRLG)
        return gText_Kanto;
    else
        return gText_Hoenn;
}

const u8 *GetExpandedPlaceholder(u32 id)
{
    typedef const u8 *(*ExpandPlaceholderFunc)(void);

    static const ExpandPlaceholderFunc funcs[] =
    {
        [PLACEHOLDER_ID_UNKNOWN]      = ExpandPlaceholder_UnknownStringVar,
        [PLACEHOLDER_ID_PLAYER]       = ExpandPlaceholder_PlayerName,
        [PLACEHOLDER_ID_STRING_VAR_1] = ExpandPlaceholder_StringVar1,
        [PLACEHOLDER_ID_STRING_VAR_2] = ExpandPlaceholder_StringVar2,
        [PLACEHOLDER_ID_STRING_VAR_3] = ExpandPlaceholder_StringVar3,
        [PLACEHOLDER_ID_KUN]          = ExpandPlaceholder_KunChan,
        [PLACEHOLDER_ID_RIVAL]        = ExpandPlaceholder_RivalName,
        [PLACEHOLDER_ID_VERSION]      = ExpandPlaceholder_Version,
        [PLACEHOLDER_ID_AQUA]         = ExpandPlaceholder_Aqua,
        [PLACEHOLDER_ID_MAGMA]        = ExpandPlaceholder_Magma,
        [PLACEHOLDER_ID_ARCHIE]       = ExpandPlaceholder_Archie,
        [PLACEHOLDER_ID_MAXIE]        = ExpandPlaceholder_Maxie,
        [PLACEHOLDER_ID_KYOGRE]       = ExpandPlaceholder_Kyogre,
        [PLACEHOLDER_ID_GROUDON]      = ExpandPlaceholder_Groudon,
        [PLACEHOLDER_ID_REGION]       = ExpandPlaceholder_Region,
    };

    if (id >= ARRAY_COUNT(funcs))
        return gText_ExpandedPlaceholder_Empty;
    else
        return funcs[id]();
}

u8 *StringFill(u8 *dest, u8 c, u16 n)
{
    u32 i;

    for (i = 0; i < n; i++)
        *dest++ = c;

    *dest = EOS;
    return dest;
}

u8 *StringCopyPadded(u8 *dest, const u8 *src, u8 c, u16 n)
{
    while (*src != EOS)
    {
        *dest++ = *src++;

        if (n)
            n--;
    }

    n--;

    while (n != (u16)-1)
    {
        *dest++ = c;
        n--;
    }

    *dest = EOS;
    return dest;
}

u8 *StringFillWithTerminator(u8 *dest, u16 n)
{
    return StringFill(dest, EOS, n);
}

u8 *StringCopyN_Multibyte(u8 *dest, u8 *src, u32 n)
{
    u32 i;

    for (i = n - 1; i != (u32)-1; i--)
    {
        if (*src == EOS)
        {
            break;
        }
        else
        {
            *dest++ = *src++;
            if (*(src - 1) == CHAR_EXTRA_SYMBOL)
                *dest++ = *src++;
        }
    }

    *dest = EOS;
    return dest;
}

u32 StringLength_Multibyte(const u8 *str)
{
    u32 length = 0;

    while (*str != EOS)
    {
        if (*str == CHAR_EXTRA_SYMBOL)
            str++;
        str++;
        length++;
    }

    return length;
}

u8 *WriteColorChangeControlCode(u8 *dest, enum TextColorType colorType, u8 color)
{
    *dest = EXT_CTRL_CODE_BEGIN;
    dest++;

    switch (colorType)
    {
    case TEXT_COLOR_TYPE_FOREGROUND:
        *dest = EXT_CTRL_CODE_COLOR;
        dest++;
        break;
    case TEXT_COLOR_TYPE_SHADOW:
        *dest = EXT_CTRL_CODE_SHADOW;
        dest++;
        break;
    case TEXT_COLOR_TYPE_HIGHLIGHT:
        *dest = EXT_CTRL_CODE_HIGHLIGHT;
        dest++;
        break;
    case TEXT_COLOR_TYPE_ACCENT:
        *dest = EXT_CTRL_CODE_ACCENT;
        dest++;
        break;
    case TEXT_COLOR_TYPE_BACKGROUND:
        *dest = EXT_CTRL_CODE_BACKGROUND;
        dest++;
        break;
    }

    *dest = color;
    dest++;
    *dest = EOS;
    return dest;
}

bool32 IsStringJapanese(u8 *str)
{
    while (*str != EOS)
    {
        if (*str <= JAPANESE_CHAR_END)
            if (*str != CHAR_SPACE)
                return TRUE;
        str++;
    }

    return FALSE;
}

u8 GetExtCtrlCodeLength(u8 code)
{
    static const u8 lengths[] =
    {
        [0]                                    = 1,
        [EXT_CTRL_CODE_COLOR]                  = 2,
        [EXT_CTRL_CODE_HIGHLIGHT]              = 2,
        [EXT_CTRL_CODE_SHADOW]                 = 2,
        [EXT_CTRL_CODE_COLOR_HIGHLIGHT_SHADOW] = 4,
        [EXT_CTRL_CODE_PALETTE]                = 2,
        [EXT_CTRL_CODE_FONT]                   = 2,
        [EXT_CTRL_CODE_RESET_FONT]             = 1,
        [EXT_CTRL_CODE_PAUSE]                  = 2,
        [EXT_CTRL_CODE_PAUSE_UNTIL_PRESS]      = 1,
        [EXT_CTRL_CODE_WAIT_SE]                = 1,
        [EXT_CTRL_CODE_PLAY_BGM]               = 3,
        [EXT_CTRL_CODE_ESCAPE]                 = 2,
        [EXT_CTRL_CODE_SHIFT_RIGHT]            = 2,
        [EXT_CTRL_CODE_SHIFT_DOWN]             = 2,
        [EXT_CTRL_CODE_FILL_WINDOW]            = 1,
        [EXT_CTRL_CODE_PLAY_SE]                = 3,
        [EXT_CTRL_CODE_CLEAR]                  = 2,
        [EXT_CTRL_CODE_SKIP]                   = 2,
        [EXT_CTRL_CODE_CLEAR_TO]               = 2,
        [EXT_CTRL_CODE_MIN_LETTER_SPACING]     = 2,
        [EXT_CTRL_CODE_JPN]                    = 1,
        [EXT_CTRL_CODE_ENG]                    = 1,
        [EXT_CTRL_CODE_PAUSE_MUSIC]            = 1,
        [EXT_CTRL_CODE_RESUME_MUSIC]           = 1,
        [EXT_CTRL_CODE_SPEAKER]                = 1,
        [EXT_CTRL_CODE_ACCENT]                 = 2,
        [EXT_CTRL_CODE_BACKGROUND]             = 2,
        [EXT_CTRL_CODE_TEXT_COLORS]            = 4,
    };

    u8 length = 0;
    if (code < ARRAY_COUNT(lengths))
        length = lengths[code];
    return length;
}

static const u8 *SkipExtCtrlCode(const u8 *s)
{
    while (*s == EXT_CTRL_CODE_BEGIN)
    {
        s++;
        s += GetExtCtrlCodeLength(*s);
    }

    return s;
}

s32 StringCompareWithoutExtCtrlCodes(const u8 *str1, const u8 *str2)
{
    s32 retVal = 0;

    while (1)
    {
        str1 = SkipExtCtrlCode(str1);
        str2 = SkipExtCtrlCode(str2);

        if (*str1 > *str2)
            break;

        if (*str1 < *str2)
        {
            retVal = -1;
            if (*str2 == EOS)
                retVal = 1;
        }

        if (*str1 == EOS)
            return retVal;

        str1++;
        str2++;
    }

    retVal = 1;

    if (*str1 == EOS)
        retVal = -1;

    return retVal;
}

void ConvertInternationalString(u8 *s, enum Language language)
{
    if (language == LANGUAGE_JAPANESE)
    {
        u32 i;

        StripExtCtrlCodes(s);
        i = StringLength(s);
        s[i++] = EXT_CTRL_CODE_BEGIN;
        s[i++] = EXT_CTRL_CODE_ENG;
        s[i++] = EOS;

        i--;

        while (i != -1)
        {
            s[i + 2] = s[i];
            i--;
        }

        s[0] = EXT_CTRL_CODE_BEGIN;
        s[1] = EXT_CTRL_CODE_JPN;
    }
}

void StripExtCtrlCodes(u8 *str)
{
    u16 srcIndex = 0;
    u16 destIndex = 0;
    while (str[srcIndex] != EOS)
    {
        if (str[srcIndex] == EXT_CTRL_CODE_BEGIN)
        {
            srcIndex++;
            srcIndex += GetExtCtrlCodeLength(str[srcIndex]);
        }
        else
        {
            str[destIndex++] = str[srcIndex++];
        }
    }
    str[destIndex] = EOS;
}

u8 *StringCopyUppercase(u8 *dest, const u8 *src)
{
    while (*src != EOS)
    {
        if (*src >= CHAR_a && *src <= CHAR_z)
            *dest = gCaseToggleTable[*src];
        else
            *dest = *src;
        dest++;
        src++;
    }

    *dest = EOS;
    return dest;
}

bool32 DoesStringProperlyTerminate(const u8 *str, u32 last)
{
    for (u32 i = 0; i < last; i++)
    {
        if (str[i] == EOS)
            return TRUE;
    }

    return FALSE;
}

u8* const GetStringVar(u8 index)
{
    switch (index)
    {
    case 0:
        return gStringVar1;
    case 1:
        return gStringVar2;
    case 2:
        return gStringVar3;
    default:
        errorf("Incorrect StringVar index: %d", index);
        return gStringVar1;
    }
}

static const u8 sStringBuilder_Empty[1] = { EOS };

bool32 SB_TryRaiseOverflowError(struct StringBuilder *sb)
{
    // HACK: Handle post-'SB_Get' error here.
    if (sb->maxeos == NULL)
    {
        errorf("buffer frozen by SB_Get");
        return FALSE;
    }
    else if (sb->raiseOverflowError)
    {
        sb->raiseOverflowError = FALSE;
        return TRUE;
    }
    else
    {
        return FALSE;
    }
}

struct StringBuilder ArrayStringBuilderInternal(u8 *buffer, u32 size, bool32 raiseError)
{
    struct StringBuilder sb = {0};
    sb.raiseOverflowError = sb.raiseTruncationError = raiseError;

    if (buffer == NULL || size == 0)
    {
        sb.buffer = sb.eos = sb.maxeos = (u8 *)sStringBuilder_Empty;
        errorf("buffer must be non-NULL and non-zero size");
        sb.raiseOverflowError = FALSE;
    }
    else
    {
        sb.buffer = sb.eos = buffer;
        sb.maxeos = buffer + size - 1;
        *sb.eos = *sb.maxeos = EOS;
    }

    return sb;
}

struct StringBuilder PointerStringBuilder(u8 *buffer, u32 size)
{
    return ArrayStringBuilderInternal(buffer, size, TRUE);
}

struct StringBuilder PointerStringBuilderUnchecked(u8 *buffer)
{
    struct StringBuilder sb = {0};
    sb.raiseTruncationError = TRUE;

    if (buffer == NULL)
    {
        sb.buffer = sb.eos = sb.maxeos = (u8 *)sStringBuilder_Empty;
        errorf("buffer must be non-NULL");
    }
    else
    {
        sb.buffer = sb.eos = buffer;
        sb.maxeos = buffer + EWRAM_END - EWRAM_START;
        *sb.eos = EOS;
    }

    return sb;
}

u8 *SB_Get(struct StringBuilder *sb)
{
    sb->maxeos = NULL; // Prevent further appends.
    return sb->buffer;
}

static bool32 SB_AppendCharInternal(struct StringBuilder *sb, u32 c)
{
    // TODO: Compute how many bytes we actually need. Alignment might
    // need prefixes or postfixes.
    if (sb->eos >= sb->maxeos)
        return FALSE;

    *sb->eos++ = c;
    return TRUE;
}

bool32 SB_AppendInternal(struct StringBuilder *sb, const u8 *s, s32 n)
{
    while (n-- && *s != EOS)
    {
        if (!SB_AppendCharInternal(sb, *s++))
        {
            // FIXME: If there is an open control code ('EXT_CTRL_CODE',
            // 'PLACEHOLDER_BEGIN', etc) replace the whole sequence with
            // 'EOS'.
            if (SB_TryRaiseOverflowError(sb))
                errorf("buffer out of space to write '%S'", s);
            return FALSE;
        }
    }

    *sb->eos = EOS;
    return TRUE;
}

bool32 SB_AppendSepInternal(struct StringBuilder *sb, u32 index, u32 count, const u8 *rest, const u8 *last)
{
    assertf(index < count)
    {
        return FALSE;
    }

    u32 remaining = count - index - 1;

    if (remaining >= 2)
        return SB_AppendInternal(sb, rest, -1);
    else if (remaining >= 1)
        return SB_AppendInternal(sb, last, -1);
    else
        return TRUE;
}

bool32 SB_AppendChar(struct StringBuilder *sb, u32 c)
{
    if (!SB_AppendCharInternal(sb, c))
    {
        // FIXME: If there is an open control code ('EXT_CTRL_CODE',
        // 'PLACEHOLDER_BEGIN', etc) replace the whole sequence with
        // 'EOS'.
        if (SB_TryRaiseOverflowError(sb))
            errorf("buffer out of space to write '%C'", c);
        return FALSE;
    }

    *sb->eos = EOS;
    return TRUE;
}

static bool32 SB_Digits(struct StringBuilder *sb, u8 *reversedDigits, u32 n)
{
    for (u32 i = 0; i < n; i++)
    {
        // FIXME: 'SB_AppendChar' does more work than we need.
        if (!SB_AppendChar(sb, sDigits[reversedDigits[n - i - 1]]))
            return FALSE;
    }
    return TRUE;
}

static bool32 SB_Pad(struct StringBuilder *sb, u32 padWith, u32 n)
{
    for (u32 i = 0; i < n; i++)
    {
        // FIXME: 'SB_AppendChar' does more work than we need.
        if (!SB_AppendChar(sb, padWith))
            return FALSE;
    }
    return TRUE;
}

enum IntPrefix { INT_PREFIX_NONE, INT_PREFIX_MINUS, INT_PREFIX_PLUS, INT_PREFIX_SPACE };

static bool32 SB_IntPrefix(struct StringBuilder *sb, enum IntPrefix prefix)
{
    switch (prefix)
    {
    default:
        errorf("unknown int prefix: %d", prefix);
        [[fallthrough]];
    case INT_PREFIX_NONE:
        return TRUE;
    case INT_PREFIX_MINUS:
        return SB_AppendChar(sb, CHAR_HYPHEN);
    case INT_PREFIX_PLUS:
        return SB_AppendChar(sb, CHAR_PLUS);
    case INT_PREFIX_SPACE:
        return SB_AppendChar(sb, CHAR_SPACE);
    }
}

static bool32 SB_AppendIntInternal(struct StringBuilder *sb, enum IntPrefix prefix, u32 value, enum StringConvertBase base, enum StringConvertMode mode, s32 n)
{
    u8 reversedDigits[sizeof(value) * CHAR_BIT];

    u32 digits;
    if (value == 0)
    {
        reversedDigits[0] = 0;
        digits = 1;
    }
    else
    {
        u32 remValue = value;
        digits = 0;
        while (remValue > 0)
        {
            // HINT: Explicit switch for efficiency.
            switch (base)
            {
            case STR_CONV_BASE_BIN:
                reversedDigits[digits] = remValue % 2;
                remValue /= 2;
                break;
            case STR_CONV_BASE_DEC:
                reversedDigits[digits] = remValue % 10;
                remValue /= 10;
                break;
            case STR_CONV_BASE_HEX:
                reversedDigits[digits] = remValue % 16;
                remValue /= 16;
                break;
            default:
                assertf(base <= 16, "unsupported base: %d", base)
                {
                    return FALSE;
                }
                reversedDigits[digits] = remValue % base;
                remValue /= base;
                break;
            }
            digits++;
        }
    }

    u32 prefixLength = prefix == INT_PREFIX_NONE ? 0 : 1;
    u32 length = digits + prefixLength;

    if (n < 0 || length == n) // No padding.
    {
        if (!SB_IntPrefix(sb, prefix))
            return FALSE;
        return SB_Digits(sb, reversedDigits, digits);
    }
    else if (length < n) // Pad.
    {
        switch (mode)
        {
        default:
            errorf("unknown string conversion mode: %d", mode);
            [[fallthrough]];
        case STR_CONV_MODE_LEFT_ALIGN:
            if (!SB_IntPrefix(sb, prefix))
                return FALSE;
            if (!SB_Digits(sb, reversedDigits, digits))
                return FALSE;
            return SB_Pad(sb, CHAR_SPACER, n - length);

        case STR_CONV_MODE_RIGHT_ALIGN:
            if (!SB_Pad(sb, CHAR_SPACER, n - length))
                return FALSE;
            if (!SB_IntPrefix(sb, prefix))
                return FALSE;
            return SB_Digits(sb, reversedDigits, digits);

        case STR_CONV_MODE_LEADING_ZEROS:
            if (!SB_IntPrefix(sb, prefix))
                return FALSE;
            if (!SB_Pad(sb, CHAR_0, n - length))
                return FALSE;
            return SB_Digits(sb, reversedDigits, digits);
        }
    }
    else // Truncate.
    {
        // WARNING: If we unify the text formatting functions we'll have
        // to be careful not to recursively fail here.
        if (sb->raiseTruncationError)
        {
            if (prefix == INT_PREFIX_MINUS)
                errorf("%d truncated to %d digits", -(s32)value, n);
            else
                errorf("%u truncated to %d digits", value, n);
        }

        if (!SB_IntPrefix(sb, prefix))
            return FALSE;
        return SB_Digits(sb, reversedDigits, n - prefixLength);
    }
}

bool32 SB_AppendIntS32(struct StringBuilder *sb, s32 value, enum StringConvertBase base, enum StringConvertMode mode, s32 n)
{
    if (value < 0)
        return SB_AppendIntInternal(sb, INT_PREFIX_MINUS, -(u32)value, base, mode, n);
    else
        // TODO: Mode for leading '+'.
        return SB_AppendIntInternal(sb, INT_PREFIX_NONE, (u32)value, base, mode, n);
}

bool32 SB_AppendIntU32(struct StringBuilder *sb, u32 value, enum StringConvertBase base, enum StringConvertMode mode, s32 n)
{
    return SB_AppendIntInternal(sb, INT_PREFIX_NONE, value, base, mode, n);
}

bool32 SB_AppendfInternal(struct StringBuilder *sb, const u8 *fmt, ...)
{
    va_list va;
    va_start(va, fmt);
    bool32 ok = SB_Appendvf(sb, fmt, va);
    va_end(va);
    return ok;
}

static bool32 SB_AppendfConversionSpecification(struct StringBuilder *sb, const u8 **fmt, va_list *va)
{
    u32 c = *((*fmt)++);

    enum { JUST_RIGHT, JUST_RIGHT_ZEROS, JUST_LEFT } justify = JUST_RIGHT;
    enum { SIGN_MINUS, SIGN_SPACE, SIGN_PLUS } sign = SIGN_MINUS;
    for (;;)
    {
        if (c == CHAR_HYPHEN)
            justify = max(justify, JUST_LEFT);
        else if (c == CHAR_PLUS)
            sign = max(sign, SIGN_PLUS);
        else if (c == CHAR_SPACE)
            sign = max(sign, SIGN_SPACE);
        else if (c == CHAR_0)
            justify = max(justify, JUST_RIGHT_ZEROS);
        else
            break;
        c = *((*fmt)++);
    }

    // TODO: Add '*' to the charmap and support it here.
    s32 minWidth = 0;
    while (CHAR_0 <= c && c <= CHAR_9)
    {
        minWidth = (minWidth * 10) + (c - CHAR_0);
        c = *((*fmt)++);
    }

    s32 precision = -1;
    if (c == CHAR_PERIOD)
    {
        c = *((*fmt)++);
        // TODO: Add '*' to the charmap and support it here.
        precision = 0;
        while (CHAR_0 <= c && c <= CHAR_9)
        {
            precision = (precision * 10) + (c - CHAR_0);
            c = *((*fmt)++);
        }
    }

    enum StringConvertMode mode;
    switch (justify)
    {
    case JUST_RIGHT: mode = STR_CONV_MODE_RIGHT_ALIGN; break;
    case JUST_RIGHT_ZEROS: mode = STR_CONV_MODE_LEADING_ZEROS; break;
    case JUST_LEFT: mode = STR_CONV_MODE_LEFT_ALIGN; break;
    }

    enum IntPrefix nonNegPrefix;
    switch (sign)
    {
    case SIGN_MINUS: nonNegPrefix = INT_PREFIX_NONE; break;
    case SIGN_SPACE: nonNegPrefix = INT_PREFIX_SPACE; break;
    case SIGN_PLUS: nonNegPrefix = INT_PREFIX_PLUS; break;
    }

    s32 d;
    u32 u;
    switch (c)
    {
    case CHAR_PERCENT:
        return SB_AppendChar(sb, CHAR_PERCENT);

    case CHAR_b:
    case CHAR_B:
        u = va_arg(*va, unsigned);
        if (u == 0 && precision == 0)
            return TRUE;
        return SB_AppendIntInternal(sb, INT_PREFIX_NONE, u, STR_CONV_BASE_BIN, mode, max(minWidth, CountBinDigits(u)));

    case CHAR_d:
    case CHAR_i:
        d = va_arg(*va, int);
        if (d == 0 && precision == 0)
            return TRUE;
        if (d < 0)
            return SB_AppendIntInternal(sb, INT_PREFIX_MINUS, -(u32)d, STR_CONV_BASE_DEC, mode, 1 + max(minWidth, CountDigits(d)));
        else
            return SB_AppendIntInternal(sb, nonNegPrefix, d, STR_CONV_BASE_DEC, mode, (nonNegPrefix == INT_PREFIX_NONE ? 0 : 1) + max(minWidth, CountDigits(d)));

    case CHAR_p:
        u = va_arg(*va, uintptr_t);
        return SB_AppendCharInternal(sb, CHAR_0)
            && SB_AppendCharInternal(sb, CHAR_x)
            && SB_AppendIntInternal(sb, INT_PREFIX_NONE, u, STR_CONV_BASE_HEX, STR_CONV_MODE_LEADING_ZEROS, max(7, CountHexDigits(u)));

    case CHAR_x:
        errorf("unsupported Appendf specifier: 'x', using 'X'");
        [[fallthrough]];
    case CHAR_X:
        u = va_arg(*va, unsigned);
        if (u == 0 && precision == 0)
            return TRUE;
        return SB_AppendIntInternal(sb, INT_PREFIX_NONE, u, STR_CONV_BASE_HEX, mode, max(minWidth, CountHexDigits(u)));

    case CHAR_C:
        return SB_AppendChar(sb, va_arg(*va, int));

    case CHAR_S:
        return SB_AppendInternal(sb, va_arg(*va, const u8 *), -1);

    case CHAR_COLON:
        c = *((*fmt)++);
        switch (c)
        {
        case CHAR_a: return SB_AppendArray(sb, gAbilitiesInfo[va_arg(*va, int)].name);
        case CHAR_i: return SB_AppendInternal(sb, GetItemName(va_arg(*va, int)), -1);
        case CHAR_m: return SB_AppendInternal(sb, GetMoveName(va_arg(*va, int)), -1);
        case CHAR_n: return SB_AppendInternal(sb, gNaturesInfo[va_arg(*va, int)].name, -1);
        case CHAR_s: return SB_AppendInternal(sb, GetSpeciesName(va_arg(*va, int)), POKEMON_NAME_LENGTH + 1);
        case CHAR_t: return SB_AppendArray(sb, gTypesInfo[va_arg(*va, int)].name);

        // Potential extensions: balls, stats, status1s.
        default:
            errorf("unknown Appendf enum specifier: '%C'", c);
            return FALSE;
        }

    // TODO: Support signed/unsigned .8 and .12 fixed-point numbers.
    default:
        errorf("unknown Appendf specifier: '%C'", c);
        return FALSE;
    }
}

// TODO: It would be helpful if '%'-escapes were available in '{...}',
// so that things like '{COLOR %d}' could work. This would probably
// require moving 'Appendf's format string into 'preproc' (which could
// also unlock the optimization of parsing the format string at
// compile-time).
bool32 SB_Appendvf(struct StringBuilder *sb, const u8 *fmt, va_list va)
{
    u32 n;

    for (;;)
    {
        switch (*fmt)
        {
        case CHAR_PERCENT:
            fmt++;
            if (!SB_AppendfConversionSpecification(sb, &fmt, &va))
                return FALSE;
            break;

        case CHAR_DYNAMIC:
        case CHAR_KEYPAD_ICON:
        case CHAR_EXTRA_SYMBOL:
        case PLACEHOLDER_BEGIN:
            if (sb->eos + 2 >= sb->maxeos)
                goto overflow;
            *sb->eos++ = *fmt++;
            *sb->eos++ = *fmt++;
            break;

        case EXT_CTRL_CODE_BEGIN:
            n = GetExtCtrlCodeLength(*fmt);
            if (sb->eos + n >= sb->maxeos)
                goto overflow;
            for (u32 i = 0; i < n; i++)
                *sb->eos++ = *fmt++;
            break;

        case EOS:
            if (sb->eos > sb->maxeos)
                goto overflow;
            *sb->eos++ = EOS;
            return TRUE;

        default:
            *sb->eos++ = *fmt++;
            break;
        }
    }

overflow:
    if (SB_TryRaiseOverflowError(sb))
        errorf("buffer out of space to write '%S'", fmt);
    return FALSE;
}

bool32 SB_SetEos(struct StringBuilder *sb, u8 *neweos) {
    if (neweos >= sb->eos && neweos <= sb->maxeos)
    {
        sb->eos = neweos;
        *sb->eos = EOS;
        return TRUE;
    }
    if (SB_TryRaiseOverflowError(sb))
        errorf("neweos outside of buffer");
    return FALSE;
}
