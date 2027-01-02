#include "global.h"
#include "test/test.h"
#include "string_util.h"
#include "constants/characters.h"

TEST("CountDigits")
{
    u32 uvalue = 0, expected;

    PARAMETRIZE_AUTOLABEL("uvalue=%d", uvalue);

    PARAMETRIZE { uvalue = 0; expected = 1; }
    PARAMETRIZE { uvalue = 1; expected = 1; }
    PARAMETRIZE { uvalue = 9; expected = 1; }
    PARAMETRIZE { uvalue = 10; expected = 2; }
    PARAMETRIZE { uvalue = 99; expected = 2; }
    PARAMETRIZE { uvalue = 100; expected = 3; }
    PARAMETRIZE { uvalue = 999; expected = 3; }
    PARAMETRIZE { uvalue = 999999990; expected = 9; }
    PARAMETRIZE { uvalue = 1000000000; expected = 10; }
    PARAMETRIZE { uvalue = INT32_MAX; expected = 10; }
    PARAMETRIZE { uvalue = (u32)INT32_MAX + 1; expected = 10; }
    PARAMETRIZE { uvalue = UINT32_MAX; expected = 10; }

    EXPECT_EQ(expected, CountDigits(uvalue));
    if (uvalue <= (u32)INT32_MAX + 1)
    {
        s32 svalue = -uvalue;
        EXPECT_EQ(expected, CountDigits(svalue));
    }
}

static const u8 sText_Foo[] = _("Foo");
static const u8 sText_Bar[] = _("Bar");

TEST("SB_Append: ArrayStringBuilder")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("Foo");
        SB_Append(&sb, sText_Foo);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Foo");
        SB_Append(&sb, COMPOUND_STRING("Foo"));
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Foo");
        SB_Append(&sb, "Foo");
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_Append(&sb, sText_Foo);
        SB_Append(&sb, sText_Bar);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_Append(&sb, COMPOUND_STRING("Foo"));
        SB_Append(&sb, COMPOUND_STRING("Bar"));
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_Append(&sb, "Foo");
        SB_Append(&sb, "Bar");
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

static const u8 sArray_Foo[3] = {CHAR_F, CHAR_o, CHAR_o};

TEST("SB_AppendN")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("");
        SB_Append(&sb, "Foo", 0);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("F");
        SB_Append(&sb, "Foo", 1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Fo");
        SB_Append(&sb, "Foo", 2);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Foo");
        SB_Append(&sb, "Foo", 3);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Foo");
        SB_Append(&sb, "Foo", 4);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Foo");
        SB_Append(&sb, "Foo", 5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Foo");
        SB_AppendArray(&sb, sArray_Foo);
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

TEST("SB_Append: StackStringBuilder")
{
    struct StringBuilder sb = StackStringBuilder(16);

    SB_Append(&sb, "Foo");
    SB_Append(&sb, "Bar");

    EXPECT_STR_EQ("FooBar", SB_Get(&sb));
}

TEST("SB_Append: PointerStringBuilder")
{
    struct StringBuilder sb = PointerStringBuilder(gStringVar1, sizeof(gStringVar1));

    SB_Append(&sb, "Foo");
    SB_Append(&sb, "Bar");

    EXPECT_STR_EQ("FooBar", SB_Get(&sb));
}

TEST("SB_AppendSep")
{
    u32 count;
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        count = 0;
        expected = COMPOUND_STRING("");
    }

    PARAMETRIZE {
        count = 1;
        expected = COMPOUND_STRING("Foo");
    }

    PARAMETRIZE {
        count = 2;
        expected = COMPOUND_STRING("Foo and Bar");
    }

    PARAMETRIZE {
        count = 3;
        expected = COMPOUND_STRING("Foo, Bar and Baz");
    }

    PARAMETRIZE {
        count = 4;
        expected = COMPOUND_STRING("Foo, Bar, Baz and Qux");
    }

    static const u8 *names[] =
    {
        COMPOUND_STRING("Foo"),
        COMPOUND_STRING("Bar"),
        COMPOUND_STRING("Baz"),
        COMPOUND_STRING("Qux"),
    };
    for (u32 i = 0; i < count; i++)
    {
        SB_Append(&sb, names[i]);
        SB_AppendSep(&sb, i, count, ", ", " and ");
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

TEST("SB_AppendChar")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("F");
        SB_AppendChar(&sb, CHAR_F);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Fo");
        SB_AppendChar(&sb, CHAR_F);
        SB_AppendChar(&sb, CHAR_o);
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

TEST("SB_AppendDec")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("0");
        SB_AppendDec(&sb, 0);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("1020");
        SB_AppendDec(&sb, 10);
        SB_AppendDec(&sb, 20);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("2147483647");
        SB_AppendDec(&sb, INT32_MAX);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("-2147483648");
        SB_AppendDec(&sb, INT32_MIN);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("4294967295");
        SB_AppendDec(&sb, UINT32_MAX);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("123{UNK_SPACER UNK_SPACER}");
        SB_AppendDec(&sb, 123, STR_CONV_MODE_LEFT_ALIGN, 5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("{UNK_SPACER UNK_SPACER}123");
        SB_AppendDec(&sb, 123, STR_CONV_MODE_RIGHT_ALIGN, 5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("{UNK_SPACER}-123");
        SB_AppendDec(&sb, -123, STR_CONV_MODE_RIGHT_ALIGN, 5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("00123");
        SB_AppendDec(&sb, 123, STR_CONV_MODE_LEADING_ZEROS, 5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("-0123");
        SB_AppendDec(&sb, -123, STR_CONV_MODE_LEADING_ZEROS, 5);
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

TEST("SB_AppendBin")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("00000101");
        SB_AppendBin(&sb, (u8)5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("0000000000000101");
        SB_AppendBin(&sb, (u16)5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("00000000000000000000000000000101");
        SB_AppendBin(&sb, (u32)5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("11111011");
        SB_AppendBin(&sb, (s8)-5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("1111111111111011");
        SB_AppendBin(&sb, (s16)-5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("11111111111111111111111111111011");
        SB_AppendBin(&sb, (s32)-5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("0101");
        SB_AppendBin(&sb, 5, 4);
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

TEST("SB_AppendHex")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("F8");
        SB_AppendHex(&sb, (u8)0xF8);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("F8E7");
        SB_AppendHex(&sb, (u16)0xF8E7);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("F8E7D6C5");
        SB_AppendHex(&sb, (u32)0xF8E7D6C5);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FF");
        SB_AppendHex(&sb, (s8)-1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FFFF");
        SB_AppendHex(&sb, (s16)-1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FFFFFFFF");
        SB_AppendHex(&sb, (s32)-1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("ABC");
        SB_AppendHex(&sb, 0xABC, 3);
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

TEST("SB_Appendf")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("");
        SB_Appendf(&sb, "");
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("%.");
        SB_Appendf(&sb, "%%.");
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("101.");
        SB_Appendf(&sb, "%b.", 0b0101);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("0101.");
        SB_Appendf(&sb, "%04b.", 0b0101);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("1.");
        SB_Appendf(&sb, "%d.", 1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("1.");
        SB_Appendf(&sb, "%-d.", 1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING(" 1.");
        SB_Appendf(&sb, "% d.", 1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("+1.");
        SB_Appendf(&sb, "%+d.", 1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("-1.");
        SB_Appendf(&sb, "%d.", -1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("-1.");
        SB_Appendf(&sb, "%-d.", -1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("-1.");
        SB_Appendf(&sb, "% d.", -1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("-1.");
        SB_Appendf(&sb, "%+ d.", -1);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("A.");
        SB_Appendf(&sb, "%X.", 0xa);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("0x0000000.");
        SB_Appendf(&sb, "%p.", NULL);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("A.");
        SB_Appendf(&sb, "%C.", CHAR_A);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Abc.");
        SB_Appendf(&sb, "%S.", COMPOUND_STRING("Abc"));
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Overgrow.");
        SB_Appendf(&sb, "%:a.", ABILITY_OVERGROW);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Power Herb.");
        SB_Appendf(&sb, "%:i.", ITEM_POWER_HERB);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Leech Seed.");
        SB_Appendf(&sb, "%:m.", MOVE_LEECH_SEED);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Modest.");
        SB_Appendf(&sb, "%:n.", NATURE_MODEST);
    }

    if (IsSpeciesEnabled(SPECIES_BULBASAUR))
    {
        PARAMETRIZE {
            expected = COMPOUND_STRING("Bulbasaur.");
            SB_Appendf(&sb, "%:s.", SPECIES_BULBASAUR);
        }
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("Grass.");
        SB_Appendf(&sb, "%:t.", TYPE_GRASS);
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}

static u8 *StringPrintf(u8 *dest, const u8 *fmt, ...)
{
    va_list va;
    va_start(va, fmt);
    struct StringBuilder sb = PointerStringBuilderUnchecked(dest);
    SB_Appendvf(&sb, fmt, va);
    va_end(va);
    return SB_Get(&sb);
}

TEST("SB_Appendvf")
{
    EXPECT_STR_EQ("i = 2", StringPrintf(gStringVar1, COMPOUND_STRING("i = %d"), 2));
}

TEST("ConvertIntToDecimalStringN: STR_CONV_MODE_LEFT_ALIGN")
{
    const u8 *expected = NULL;

    PARAMETRIZE {
        expected = COMPOUND_STRING("1");
        ConvertIntToDecimalStringN(gStringVar1, 1, STR_CONV_MODE_LEFT_ALIGN, 2);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("10");
        ConvertIntToDecimalStringN(gStringVar1, 10, STR_CONV_MODE_LEFT_ALIGN, 2);
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("00");
        ConvertIntToDecimalStringN(gStringVar1, 100, STR_CONV_MODE_LEFT_ALIGN, 2);
    }

    EXPECT_STR_EQ(expected, gStringVar1);
}

TEST("SB_SetEos")
{
    const u8 *expected = NULL;
    struct StringBuilder sb = ArrayStringBuilder(gStringVar1);

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_Append(&sb, "Foo");
        SB_SetEos(&sb, StringCopy(sb.eos, sText_Bar));
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_SetEos(&sb, StringCopy(sb.eos, sText_Foo));
        SB_Append(&sb, "Bar");
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_Append(&sb, "Foo");
        SB_SetEos(&sb, StringAppend(sb.buffer, sText_Bar));
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_SetEos(&sb, StringCopy(sb.buffer, sText_Foo));
        SB_Append(&sb, "Bar");
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        StringCopy(sb.buffer, sText_Foo);
        SB_SetEos(&sb, StringAppend(sb.buffer, sText_Bar));
    }

    PARAMETRIZE {
        expected = COMPOUND_STRING("FooBar");
        SB_SetEos(&sb, StringCopy(sb.buffer, sText_Foo));
        SB_SetEos(&sb, StringAppend(sb.eos, sText_Bar));
    }

    EXPECT_STR_EQ(expected, SB_Get(&sb));
}
