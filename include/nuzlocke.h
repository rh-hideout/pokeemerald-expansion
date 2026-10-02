#ifndef GUARD_NUZLOCKE_H
#define GUARD_NUZLOCKE_H

#include "pokemon.h"

bool8 IsNuzlockeActive(void);
bool8 IsNuzlockeCatchable(void);
bool8 IsNuzlockeLocationUsed(u16 location);
void NuzlockePrepareWildEncounter(u16 species);
void NuzlockeResetEncounter(void);
void NuzlockeMarkMonDead(struct Pokemon *mon);
void NuzlockeHandleFaint(struct Pokemon *mon);

#endif // GUARD_NUZLOCKE_H
