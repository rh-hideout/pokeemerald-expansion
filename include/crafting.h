#ifndef GUARD_CRAFTING_H
#define GUARD_CRAFTING_H

#include "global.h"
#include "constants/crafting.h"

struct CraftRecipe
{
    u16 ingredients[CRAFTING_MAX_INGREDIENTS]; // Ingredient order does not matter.
    u16 resultItem;
    u16 requiredFlag; // 0 makes the recipe always available.
    u8 ingredientCount;
    u8 resultCount;
};

extern const struct CraftRecipe gCraftingRecipes[];

#endif // GUARD_CRAFTING_H
