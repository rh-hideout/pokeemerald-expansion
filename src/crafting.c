#include "global.h"
#include "crafting.h"
#include "event_data.h"
#include "item.h"
#include "malloc.h"
#include "script.h"
#include "script_menu.h"
#include "string_util.h"
#include "constants/crafting.h"
#include "constants/flags.h"
#include "constants/items.h"

static EWRAM_DATA u16 sCraftingIngredients[CRAFTING_MAX_INGREDIENTS] = {0};
static EWRAM_DATA u8 sCraftingIngredientCount = 0;

const struct CraftRecipe gCraftingRecipes[] =
{
    // Berry juice and berry-based status remedies.
    {
        .ingredients = {ITEM_ORAN_BERRY, ITEM_ORAN_BERRY},
        .ingredientCount = 2,
        .resultItem = ITEM_BERRY_JUICE,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_PECHA_BERRY, ITEM_POTION},
        .ingredientCount = 2,
        .resultItem = ITEM_ANTIDOTE,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_CHERI_BERRY, ITEM_POTION},
        .ingredientCount = 2,
        .resultItem = ITEM_PARALYZE_HEAL,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_RAWST_BERRY, ITEM_POTION},
        .ingredientCount = 2,
        .resultItem = ITEM_BURN_HEAL,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_ASPEAR_BERRY, ITEM_POTION},
        .ingredientCount = 2,
        .resultItem = ITEM_ICE_HEAL,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_CHESTO_BERRY, ITEM_POTION},
        .ingredientCount = 2,
        .resultItem = ITEM_AWAKENING,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_LUM_BERRY, ITEM_POTION},
        .ingredientCount = 2,
        .resultItem = ITEM_FULL_HEAL,
        .resultCount = 1,
        .requiredFlag = 0,
    },

    // Healing item upgrades.
    {
        .ingredients = {ITEM_POTION, ITEM_POTION, ITEM_POTION},
        .ingredientCount = 3,
        .resultItem = ITEM_SUPER_POTION,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_SUPER_POTION, ITEM_SUPER_POTION, ITEM_SUPER_POTION},
        .ingredientCount = 3,
        .resultItem = ITEM_HYPER_POTION,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_HYPER_POTION, ITEM_HYPER_POTION, ITEM_HYPER_POTION},
        .ingredientCount = 3,
        .resultItem = ITEM_MAX_POTION,
        .resultCount = 1,
        .requiredFlag = 0,
    },

    // Repel and Poke Ball recipes.
    {
        .ingredients = {ITEM_REPEL, ITEM_REPEL, ITEM_REPEL},
        .ingredientCount = 3,
        .resultItem = ITEM_SUPER_REPEL,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_SUPER_REPEL, ITEM_SUPER_REPEL, ITEM_SUPER_REPEL},
        .ingredientCount = 3,
        .resultItem = ITEM_MAX_REPEL,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_POKE_BALL, ITEM_MAX_REPEL},
        .ingredientCount = 2,
        .resultItem = ITEM_SMOKE_BALL,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_POKE_BALL, ITEM_POKE_BALL, ITEM_POKE_BALL},
        .ingredientCount = 3,
        .resultItem = ITEM_GREAT_BALL,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_GREAT_BALL, ITEM_GREAT_BALL, ITEM_GREAT_BALL},
        .ingredientCount = 3,
        .resultItem = ITEM_ULTRA_BALL,
        .resultCount = 1,
        .requiredFlag = 0,
    },

    // Leppa Berry and Ether recipes.
    {
        .ingredients = {ITEM_LEPPA_BERRY, ITEM_POTION},
        .ingredientCount = 2,
        .resultItem = ITEM_ETHER,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_ETHER, ITEM_ETHER, ITEM_ETHER},
        .ingredientCount = 3,
        .resultItem = ITEM_MAX_ETHER,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_LEPPA_BERRY, ITEM_ETHER},
        .ingredientCount = 2,
        .resultItem = ITEM_ELIXIR,
        .resultCount = 1,
        .requiredFlag = 0,
    },
    {
        .ingredients = {ITEM_ELIXIR, ITEM_ELIXIR, ITEM_ELIXIR},
        .ingredientCount = 3,
        .resultItem = ITEM_MAX_ELIXIR,
        .resultCount = 1,
        .requiredFlag = 0,
    },
};

static void PushCraftingMenuItem(const u8 *name, s32 id)
{
    struct ListMenuItem item;
    u8 *nameBuffer = Alloc(100);

    StringCopy(nameBuffer, name);
    item.name = nameBuffer;
    item.id = id;
    MultichoiceDynamic_PushElement(item);
}

static bool32 IsCraftableBagPocket(enum Pocket pocket)
{
    return pocket != POCKET_KEY_ITEMS;
}

static u16 CountSelectedIngredient(u16 itemId)
{
    u32 i;
    u16 count = 0;

    for (i = 0; i < sCraftingIngredientCount; i++)
    {
        if (sCraftingIngredients[i] == itemId)
            count++;
    }

    return count;
}

void Crafting_ClearIngredients(void)
{
    memset(sCraftingIngredients, 0, sizeof(sCraftingIngredients));
    sCraftingIngredientCount = 0;
}

void Crafting_PushBagItems(void)
{
    enum Pocket pocket;
    u32 slot;

    if (sCraftingIngredientCount != 0)
        PushCraftingMenuItem(COMPOUND_STRING("Finish crafting"), CRAFTING_MENU_FINISH);

    for (pocket = 0; pocket < POCKETS_COUNT; pocket++)
    {
        if (!IsCraftableBagPocket(pocket))
            continue;

        for (slot = 0; slot < gBagPockets[pocket].capacity; slot++)
        {
            u16 itemId = GetBagItemId(pocket, slot);
            u16 available, selected;
            u8 *nameBuffer;

            if (itemId == ITEM_NONE)
                continue;

            available = CountTotalItemQuantityInBag(itemId);
            selected = CountSelectedIngredient(itemId);
            if (available <= selected)
                continue;
            available -= selected;

            nameBuffer = Alloc(100);
            StringCopy(nameBuffer, GetItemName(itemId));
            StringAppend(nameBuffer, COMPOUND_STRING(" x "));
            ConvertIntToDecimalStringN(gStringVar2, available, STR_CONV_MODE_LEFT_ALIGN, 3);
            StringAppend(nameBuffer, gStringVar2);
            PushCraftingMenuItem(nameBuffer, itemId);
            Free(nameBuffer);
        }
    }

    PushCraftingMenuItem(COMPOUND_STRING("Cancel"), CRAFTING_MENU_CANCEL);
}

u16 Crafting_AddIngredient(void)
{
    u16 itemId = gSpecialVar_Result;

    if (itemId == ITEM_NONE
     || itemId >= ITEMS_COUNT
     || GetItemPocket(itemId) == POCKET_KEY_ITEMS
     || sCraftingIngredientCount >= CRAFTING_MAX_INGREDIENTS
     || CountTotalItemQuantityInBag(itemId) <= CountSelectedIngredient(itemId))
        return CRAFTING_MENU_CANCEL;

    sCraftingIngredients[sCraftingIngredientCount++] = itemId;
    return sCraftingIngredientCount;
}

static bool32 RecipeMatches(const struct CraftRecipe *recipe)
{
    bool8 matched[CRAFTING_MAX_INGREDIENTS] = {FALSE};
    u32 i, j;

    if (recipe->ingredientCount == 0
     || recipe->ingredientCount > CRAFTING_MAX_INGREDIENTS
     || recipe->resultItem == ITEM_NONE
     || recipe->resultCount == 0
     || recipe->ingredientCount != sCraftingIngredientCount)
        return FALSE;
    if (recipe->requiredFlag != 0 && !FlagGet(recipe->requiredFlag))
        return FALSE;

    for (i = 0; i < recipe->ingredientCount; i++)
    {
        for (j = 0; j < sCraftingIngredientCount; j++)
        {
            if (!matched[j] && recipe->ingredients[i] == sCraftingIngredients[j])
            {
                matched[j] = TRUE;
                break;
            }
        }
        if (j == sCraftingIngredientCount)
            return FALSE;
    }

    return TRUE;
}

u16 Crafting_TryCraft(void)
{
    u32 i, ingredient;
    const struct CraftRecipe *recipe = NULL;

    if (sCraftingIngredientCount == 0)
        return CRAFTING_RESULT_NO_INGREDIENTS;

    for (i = 0; i < ARRAY_COUNT(gCraftingRecipes); i++)
    {
        if (RecipeMatches(&gCraftingRecipes[i]))
        {
            recipe = &gCraftingRecipes[i];
            break;
        }
    }

    if (recipe == NULL)
        return CRAFTING_RESULT_NO_RECIPE;

    for (i = 0; i < sCraftingIngredientCount; i++)
    {
        u16 needed = CountSelectedIngredient(sCraftingIngredients[i]);
        if (!CheckBagHasItem(sCraftingIngredients[i], needed))
            return CRAFTING_RESULT_NO_INGREDIENTS;
    }

    if (!CheckBagHasSpace(recipe->resultItem, recipe->resultCount))
        return CRAFTING_RESULT_NO_SPACE;

    if (!AddBagItem(recipe->resultItem, recipe->resultCount))
        return CRAFTING_RESULT_NO_SPACE;

    for (ingredient = 0; ingredient < sCraftingIngredientCount; ingredient++)
    {
        if (!RemoveBagItem(sCraftingIngredients[ingredient], 1))
        {
            RemoveBagItem(recipe->resultItem, recipe->resultCount);
            for (i = 0; i < ingredient; i++)
                AddBagItem(sCraftingIngredients[i], 1);
            return CRAFTING_RESULT_NO_INGREDIENTS;
        }
    }

    CopyItemNameHandlePlural(recipe->resultItem, gStringVar1, recipe->resultCount);
    Crafting_ClearIngredients();
    return CRAFTING_RESULT_SUCCESS;
}
