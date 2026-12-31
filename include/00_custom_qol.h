#ifndef GUARD_CUSTOM_QOL_H
#define GUARD_CUSTOM_QOL_H

// Custom QoL Flags
#define FLAG_CUSTOM_EXP_SHARE       FLAG_UNUSED_0x4A7
#define FLAG_CUSTOM_AUTO_RUN        FLAG_UNUSED_0x4A8
#define FLAG_CUSTOM_NO_ENCOUNTERS   FLAG_UNUSED_0x4A9
#define FLAG_CUSTOM_LEVEL_CAP       FLAG_UNUSED_0x4AA
#define FLAG_CUSTOM_NO_COLLISION    FLAG_UNUSED_0x4AB
#define FLAG_CUSTOM_NO_TRAINER_SEE  FLAG_UNUSED_0x4AC
#define FLAG_CUSTOM_NO_CATCHING     FLAG_UNUSED_0x4AD

#ifdef GUARD_GLOBAL_H
#include "constants/field_move.h"

struct Pokemon;

// Custom QoL Functions
void CustomQoL_InitNewGame(void);
void CustomQoL_HandleOverworldInput(u16 newKeys, u16 heldKeys);
bool32 CustomQoL_IsAutoRunning(u16 heldKeys);
bool32 CustomQoL_CanMonUseFieldMove(struct Pokemon *mon, enum FieldMove fieldMove);
bool32 CustomQoL_CanMonUseFieldMoveInSlot(struct Pokemon *mon, enum FieldMove fieldMove, u8 moveSlot);
bool32 CustomQoL_IsLevelCapEnabled(void);
#endif // GUARD_GLOBAL_H

#endif // GUARD_CUSTOM_QOL_H
