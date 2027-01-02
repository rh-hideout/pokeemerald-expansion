#ifndef GUARD_STRING_UTIL_H
#define GUARD_STRING_UTIL_H

#include <stdarg.h>
#include "constants/global.h"

extern u8 gStringVar1[0x100];
extern u8 gStringVar2[0x100];
extern u8 gStringVar3[0x100];
extern u8 gStringVar4[0x3E8];

enum StringConvertBase
{
    STR_CONV_BASE_BIN = 2,
    STR_CONV_BASE_DEC = 10,
    STR_CONV_BASE_HEX = 16,
};

enum StringConvertMode
{
    STR_CONV_MODE_LEFT_ALIGN,
    STR_CONV_MODE_RIGHT_ALIGN,
    STR_CONV_MODE_LEADING_ZEROS
};

enum TextColorType
{
    TEXT_COLOR_TYPE_FOREGROUND = 0,
    TEXT_COLOR_TYPE_SHADOW,
    TEXT_COLOR_TYPE_HIGHLIGHT, // do not use, only kept for compatibility
    TEXT_COLOR_TYPE_ACCENT,
    TEXT_COLOR_TYPE_BACKGROUND,
};

u8 *StringCopy_Nickname(u8 *dest, const u8 *src);
u8 *StringGet_Nickname(u8 *str);
u8 *StringCopy_PlayerName(u8 *dest, const u8 *src);
u8 *StringCopy(u8 *dest, const u8 *src);
u8 *StringAppend(u8 *dest, const u8 *src);
u8 *StringCopyN(u8 *dest, const u8 *src, u8 n);
u8 *StringAppendN(u8 *dest, const u8 *src, u8 n);
u16 StringLength(const u8 *str);
u16 StringLineLength(const u8 *str);
s32 StringCompare(const u8 *str1, const u8 *str2);
s32 StringCompareN(const u8 *str1, const u8 *str2, u32 n);

/* WARNING: If 'mode == STR_CONV_LEFT_ALIGN' the 'n' parameter is ignored. */
u8 *ConvertIntToDecimalStringN(u8 *dest, s32 value, enum StringConvertMode mode, u8 n);
u8 *ConvertUIntToDecimalStringN(u8 *dest, u32 value, enum StringConvertMode mode, u8 n);
u8 *ConvertIntToHexStringN(u8 *dest, s32 value, enum StringConvertMode mode, u8 n);

u8 *StringExpandPlaceholders(u8 *dest, const u8 *src);
u32 StringExpandPlaceholdersLength(const u8 *src);
u8 *StringBraille(u8 *dest, const u8 *src);
const u8 *GetExpandedPlaceholder(u32 id);
u8 *StringFill(u8 *dest, u8 c, u16 n);
u8 *StringCopyPadded(u8 *dest, const u8 *src, u8 c, u16 n);
u8 *StringFillWithTerminator(u8 *dest, u16 n);
u8 *StringCopyN_Multibyte(u8 *dest, u8 *src, u32 n);
u32 StringLength_Multibyte(const u8 *str);
u8 *WriteColorChangeControlCode(u8 *dest, enum TextColorType colorType, u8 color);
bool32 IsStringJapanese(u8 *str);
u8 GetExtCtrlCodeLength(u8 code);
s32 StringCompareWithoutExtCtrlCodes(const u8 *str1, const u8 *str2);
void ConvertInternationalString(u8 *s, enum Language language);
void StripExtCtrlCodes(u8 *str);
u8 *StringCopyUppercase(u8 *dest, const u8 *src);
bool32 DoesStringProperlyTerminate(const u8 *str, u32 last);
u8* const GetStringVar(u8 index);

/* u32 CountDigits(s32)
 * u32 CountDigits(u32) */
#define CountDigits(value) _Generic((value) + 0, int: CountDigitsS32, s32: CountDigitsS32, u32: CountDigitsU32)(value)
u32 CountDigitsS32(s32 value);
u32 CountDigitsU32(u32 value);

u32 CountBinDigits(u32 value);

u32 CountHexDigits(u32 value);

struct StringBuilder
{
    u8 *buffer;
    u8 *eos;
    u8 *maxeos;
    bool32 raiseOverflowError:1;
    bool32 raiseTruncationError:1;
};

/* ArrayStringBuilder(u8 buffer[])
 * ArrayStringBuilderUnchecked(u8 buffer[]) */
#define ArrayStringBuilder(buffer) ArrayStringBuilderInternal(buffer, ARRAY_COUNT(buffer), TRUE)
#define ArrayStringBuilderUnchecked(buffer) ArrayStringBuilderInternal(buffer, ARRAY_COUNT(buffer), FALSE)
struct StringBuilder ArrayStringBuilderInternal(u8 *buffer, u32 bufferSize, bool32 raiseError);

/* StackStringBuilder(u32 size) */
#define StackStringBuilder(size) ArrayStringBuilderInternal((u8[size]){ EOS }, size, TRUE)

/* PointerStringBuilder(u8 *buffer, u32 size)
 * PointerStringBuilderUnchecked(u8 *buffer) */
struct StringBuilder PointerStringBuilder(u8 *buffer, u32 size);
struct StringBuilder PointerStringBuilderUnchecked(u8 *buffer);

/* u8 *SB_Get(struct StringBuilder *) */
u8 *SB_Get(struct StringBuilder *sb);

/* bool32 SB_Append(struct StringBuilder *, const u8 *)
 * bool32 SB_Append(struct StringBuilder *, string)
 * bool32 SB_Append(struct StringBuilder *, const u8 *, s32)
 * bool32 SB_Append(struct StringBuilder *, string, s32) */
#define SB_Append(sb, s, ...) SB_AppendInternal(sb, MAYBE_COMPOUND_STRING(s), IF_EMPTY1((-1) __VA_OPT__(, __VA_ARGS__)))
bool32 SB_AppendInternal(struct StringBuilder *sb, const u8 *s, s32 size);

/* SB_AppendArray(sb, u8[N]) */
#define SB_AppendArray(sb, s) SB_AppendInternal(sb, s, ARRAY_COUNT(s))

/* bool32 SB_AppendSep(struct StringBuilder *, u32 index, u32 count, const u8 *rest, const u8 *last)
 * bool32 SB_AppendSep(struct StringBuilder *, u32 index, u32 count, string rest, string last) */
#define SB_AppendSep(sb, i, n, rest, last) SB_AppendSepInternal(sb, i, n, MAYBE_COMPOUND_STRING(rest), MAYBE_COMPOUND_STRING(last))
bool32 SB_AppendSepInternal(struct StringBuilder *sb, u32 index, u32 count, const u8 *rest, const u8 *last);

/* bool32 SB_AppendChar(struct StringBuilder *, u8) */
bool32 SB_AppendChar(struct StringBuilder *sb, u32 c);

/* bool32 SB_AppendDec(struct StringBuilder *, s32 value)
 * bool32 SB_AppendDec(struct StringBuilder *, s32 value, enum StringConvertMode, u32 n)
 * bool32 SB_AppendDec(struct StringBuilder *, u32 value)
 * bool32 SB_AppendDec(struct StringBuilder *, u32 value, enum StringConvertMode, u32 n) */
#define SB_AppendDec(sb, i, ...) _Generic((i) + 0, int: SB_AppendIntS32, s32: SB_AppendIntS32, u32: SB_AppendIntU32)(sb, i, STR_CONV_BASE_DEC, IF_EMPTY2(STR_CONV_MODE_LEFT_ALIGN, -1 __VA_OPT__(, __VA_ARGS__)))
bool32 SB_AppendIntS32(struct StringBuilder *sb, s32 value, enum StringConvertBase base, enum StringConvertMode mode, s32 n);
bool32 SB_AppendIntU32(struct StringBuilder *sb, u32 value, enum StringConvertBase base, enum StringConvertMode mode, s32 n);

/* bool32 SB_AppendBin(struct StringBuilder *, u32 value)
 * bool32 SB_AppendBin(struct StringBuilder *, u32 value, u32 n) */
#define SB_AppendBin(sb, i, ...) SB_AppendIntU32(sb, (u32)(i) & (0xFFFFFFFF >> (32 - (sizeof(i) * 8))), STR_CONV_BASE_BIN, STR_CONV_MODE_LEADING_ZEROS, IF_EMPTY1((sizeof(i) * 8) __VA_OPT__(, __VA_ARGS__)))

/* bool32 SB_AppendHex(struct StringBuilder *, u32 value)
 * bool32 SB_AppendHex(struct StringBuilder *, u32 value, u32 n) */
#define SB_AppendHex(sb, i, ...) SB_AppendIntU32(sb, (u32)(i) & (0xFFFFFFFF >> (32 - (sizeof(i) * 8))), STR_CONV_BASE_HEX, STR_CONV_MODE_LEADING_ZEROS, IF_EMPTY1((sizeof(i) * 2) __VA_OPT__(, __VA_ARGS__)))

/* bool32 SB_Appendf(struct StringBuilder *, string format, ...)
 * bool32 SB_Appendvf(struct StringBuilder *, const u8 *format, va_list)
 *
 * 'printf'-style. Supported conversions:
 * - '%b'/'%B': binary.
 * - '%d'/'%i': signed integer.
 * - '%p': pointer.
 * - '%X': hexadecimal.
 * - '%C': GF-encoded character.
 * - '%S': GF-encoded string.
 * - '%:a': ability.
 * - '%:i': item.
 * - '%:m': move.
 * - '%:n': nature.
 * - '%:s': species.
 * - '%:t': type. */
#define SB_Appendf(sb, fmt, ...) SB_AppendfInternal(sb, COMPOUND_STRING(fmt) __VA_OPT__(, __VA_ARGS__))
bool32 SB_AppendfInternal(struct StringBuilder *sb, const u8 *fmt, ...);
bool32 SB_Appendvf(struct StringBuilder *sb, const u8 *fmt, va_list va);

/* bool32 SB_SetEos(struct StringBuilder *sb, u8 *neweos) */
bool32 SB_SetEos(struct StringBuilder *sb, u8 *neweos);

#endif // GUARD_STRING_UTIL_H
