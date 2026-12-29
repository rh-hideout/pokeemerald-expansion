#ifndef GUARD_BATTLE_MOVE_RESOLUTION_H
#define GUARD_BATTLE_MOVE_RESOLUTION_H

#include "constants/battle_move_resolution.h"

enum MoveResult DoMoveResolution(void);
enum MoveResult DoStatChange(struct BattleCalcValues *cv);
void SetTargetMoveFailureFlags(enum BattlerId battlerAtk, enum MoveTarget moveTarget);

#endif // GUARD_BATTLE_MOVE_RESOLUTION_H
