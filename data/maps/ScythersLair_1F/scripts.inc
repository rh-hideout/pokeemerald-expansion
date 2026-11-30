ScythersLair_1F_MapScripts::
	.byte 0

@ ---------- BATALHA CONTRA FABAS ----------

ScythersLair_1F_EventScript_Fabas::
	trainerbattle_single TRAINER_GOBLIN_STORE_FABAS, ScythersLair_1F_Text_FabasIntro, ScythersLair_1F_Text_FabasDefeat, ScythersLair_1F_EventScript_FabasPostBattle
	goto_if_set FLAG_RECEIVED_ITEM_FROM_FABAS, ScythersLair_1F_EventScript_FabasAlreadyRewarded
	end

ScythersLair_1F_Text_FabasIntro:
	.string "Where is my Guarana with Ginseng?\p"
	.string "Hey you!\n"
	.string "Do you dare challenge me?\p"
	.string "Don't scream!!$"

ScythersLair_1F_Text_FabasDefeat:
	.string "Ops...$"

ScythersLair_1F_EventScript_FabasPostBattle::
	msgbox ScythersLair_1F_Text_FabasDefeated, MSGBOX_DEFAULT
	giveitem ITEM_HEART_SCALE, 12
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_ITEM_FROM_FABAS
	release
	end

ScythersLair_1F_Text_FabasDefeated:
	.string "Oh man, I thought I was going to win.\p"
	.string "Well, take this, you deserverd!$"

ScythersLair_1F_EventScript_FabasAlreadyRewarded::
	msgbox ScythersLair_1F_Text_FabasAlreadyRewarded, MSGBOX_AUTOCLOSE
	end

ScythersLair_1F_Text_FabasAlreadyRewarded:
	.string "You only beat me because I was nerfed\n"
	.string "by the nature.$"