Route45_hns_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_Route45_hns
	.byte 0

Route45_EventScript_Hiker1::
	lock
	faceplayer
	msgbox Route45_EventScript_Hiker1_Text, MSGBOX_NPC
	release
	end

Route45_EventScript_Hiker2::
	lock
	faceplayer
	msgbox Route45_EventScript_Hiker2_Text, MSGBOX_NPC
	release
	end

Route45_EventScript_Brice::
	trainerbattle_single TRAINER_BRICE, Route45_Text_BriceIntro, Route45_Text_BriceDefeat
	msgbox Route45_Text_BricePostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Hiker4::
	lock
	faceplayer
	msgbox Route45_EventScript_Hiker4_Text, MSGBOX_NPC
	release
	end

Route45_EventScript_Hiker5::
	lock
	faceplayer
	msgbox Route45_EventScript_Hiker5_Text, MSGBOX_NPC
	release
	end

Route45_EventScript_Daisuke::
	trainerbattle_single TRAINER_DAISUKE, Route45_Text_DaisukeIntro, Route45_Text_DaisukeDefeat
	msgbox Route45_Text_DaisukePostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Hiker7::
	lock
	faceplayer
	msgbox Route45_EventScript_Hiker7_Text, MSGBOX_NPC
	release
	end

Route45_EventScript_Lenny::
	trainerbattle_single TRAINER_LENNY, Route45_Text_LennyIntro, Route45_Text_LennyDefeat
	msgbox Route45_Text_LennyPostBattle, MSGBOX_AUTOCLOSE
	end

Route45_EventScript_Hiker1_Text:
	.string "New blaze every spring. The old\nones go grey and people miss\nthe turn.$"

Route45_EventScript_Hiker2_Text:
	.string "You're going down? Sensible.\nI came up in the dark and I'd\nlike that on the record.$"

Route45_Text_BricePostBattle:
	.string "The culvert washed out below\nthe third bend. Mind the\nshovel.$"

Route45_EventScript_Hiker4_Text:
	.string "I paint the cairns. The pass\nis clear today, if that's what\nyou're asking.$"

Route45_EventScript_Hiker5_Text:
	.string "They come off the plateau\nsmelling of cave and wanting\nwater. Barrel's behind me.$"

Route45_Text_DaisukePostBattle:
	.string "The descent is the reward.\nThat's what I tell my knees.$"

Route45_EventScript_Hiker7_Text:
	.string "If you're heading for ROUTE 46,\ndon't take the short grass.\nThere's a nest in it.$"

Route45_Text_LennyPostBattle:
	.string "My grandfather walked this\nroad before the gate opened.\nHe says it was quieter.$"

Route45_Text_BriceIntro:
	.string "Careful on the shovel. And on\nme, while you're at it!$"

Route45_Text_BriceDefeat:
	.string "Fine, fine. Back to digging.$"

Route45_Text_DaisukeIntro:
	.string "Hup! I run this slope twice a\nday. Run it with me!$"

Route45_Text_DaisukeDefeat:
	.string "Winded. On the flat part, too.$"

Route45_Text_LennyIntro:
	.string "Last bend before the bottom.\nNobody passes without a stop.$"

Route45_Text_LennyDefeat:
	.string "Go on, then. Mind the grass.$"
