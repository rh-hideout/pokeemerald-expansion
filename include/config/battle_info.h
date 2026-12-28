#ifndef GUARD_CONFIG_BATTLE_INFO_H
#define GUARD_CONFIG_BATTLE_INFO_H

#define B_INFO_ENABLED TRUE // If FALSE, battle info will be disabled

#define B_INFO_OPPOSING_INFORMATION_SHOW_NEVER   0
#define B_INFO_OPPOSING_INFORMATION_SHOW_ALWAYS  1
#define B_INFO_OPPOSING_INFORMATION_SHOW_TRAINER 2
#define B_INFO_OPPOSING_INFORMATION_SHOW_WILD    3

#define B_INFO_OPPOSING_INFORMATION B_INFO_OPPOSING_INFORMATION_SHOW_ALWAYS // Shows abilities and items for opposing Pokémon
#define B_INFO_ALWAYS_SHOW_ACCURATE_DURATION FALSE // Shows the increased duration of Light Clay / Weather Rocks / Terrain Extenders for both sides

#define B_INFO_SHOW_TRAINER_NAMES_BLANK  0 // No trainer names will be shown in the menu
#define B_INFO_SHOW_TRAINER_NAMES_LINK   1 // Trainer names only shown in link battles
#define B_INFO_SHOW_TRAINER_NAMES_ALWAYS 2 // Trainer names are always shown

#define B_INFO_SHOW_TRAINER_NAMES B_INFO_SHOW_TRAINER_NAMES_ALWAYS

#endif // GUARD_CONFIG_BATTLE_INFO_H
