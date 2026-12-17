Crafting_EventScript_CraftTable::
	lockall
	faceplayer
	goto Crafting_EventScript_OpenMenu

Crafting_EventScript_CraftBundle::
	lockall

Crafting_EventScript_OpenMenu:
	special Crafting_ClearIngredients
	msgbox Crafting_Text_ChooseIngredients, MSGBOX_DEFAULT
Crafting_EventScript_SelectIngredient:
	special Crafting_PushBagItems
	dynmultistack 0, 0, FALSE, 8, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	switch VAR_RESULT
	case CRAFTING_MENU_FINISH, Crafting_EventScript_TryCraft
	case CRAFTING_MENU_CANCEL, Crafting_EventScript_Cancel
	case MULTI_B_PRESSED, Crafting_EventScript_TryCraft
	specialvar VAR_RESULT, Crafting_AddIngredient
	goto_if_eq VAR_RESULT, CRAFTING_MENU_CANCEL, Crafting_EventScript_SelectIngredient
	goto Crafting_EventScript_SelectIngredient

Crafting_EventScript_TryCraft:
	specialvar VAR_RESULT, Crafting_TryCraft
	switch VAR_RESULT
	case CRAFTING_RESULT_SUCCESS, Crafting_EventScript_Success
	case CRAFTING_RESULT_NO_RECIPE, Crafting_EventScript_NoRecipe
	case CRAFTING_RESULT_NO_SPACE, Crafting_EventScript_NoSpace
	case CRAFTING_RESULT_NO_INGREDIENTS, Crafting_EventScript_NoIngredients
	end

Crafting_EventScript_Success:
	msgbox Crafting_Text_Success, MSGBOX_DEFAULT
	releaseall
	end

Crafting_EventScript_NoRecipe:
	msgbox Crafting_Text_NoRecipe, MSGBOX_DEFAULT
	special Crafting_ClearIngredients
	releaseall
	end

Crafting_EventScript_NoSpace:
	msgbox Crafting_Text_NoSpace, MSGBOX_DEFAULT
	special Crafting_ClearIngredients
	releaseall
	end

Crafting_EventScript_NoIngredients:
	msgbox Crafting_Text_NoIngredients, MSGBOX_DEFAULT
	special Crafting_ClearIngredients
	releaseall
	end

Crafting_EventScript_Cancel:
	special Crafting_ClearIngredients
	releaseall
	end

Crafting_Text_ChooseIngredients:
	.string "Choose up to four items, then select\n"
	.string "Finish crafting. Ingredients are used\n"
	.string "only when a recipe matches.$"

Crafting_Text_Success:
	.string "You crafted {STR_VAR_1}!$"

Crafting_Text_NoRecipe:
	.string "Those items don't make anything.$"

Crafting_Text_NoSpace:
	.string "There's no room for the crafted item.$"

Crafting_Text_NoIngredients:
	.string "You didn't select any ingredients.$"
