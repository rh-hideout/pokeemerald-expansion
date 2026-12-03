BlackthornCity_Mart_hns_MapScripts::
	.byte 0

BlackthornCity_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart BlackthornCity_Mart_Pokemart
	msgbox BlackthornCity_Mart_Text_Closing, MSGBOX_DEFAULT
	release
	end

	.align 2
BlackthornCity_Mart_Pokemart:
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_REPEAT_BALL
	.2byte ITEM_HEAVY_BALL
	.2byte ITEM_LEVEL_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_LEFTOVERS
	pokemartlistend

BlackthornCity_Mart_EventScript_BlackBelt::
	msgbox BlackthornCity_Mart_Text_BlackBelt, MSGBOX_NPC
	end

BlackthornCity_Mart_EventScript_CooltrainerM::
	msgbox BlackthornCity_Mart_Text_CooltrainerM, MSGBOX_NPC
	end

BlackthornCity_Mart_Text_Closing:
	.string "Shutters come down at six.\n"
	.string "Everything up here costs a climb.$"

BlackthornCity_Mart_Text_BlackBelt:
	.string "I came in for one FULL RESTORE.\p"
	.string "Then I remembered whose GYM\n"
	.string "is up the road and bought ten.$"

BlackthornCity_Mart_Text_CooltrainerM:
	.string "The delivery comes up through\n"
	.string "METEOR FALLS on somebody's back.\p"
	.string "That's why the prices. Pay them\n"
	.string "and say thank you.$"
