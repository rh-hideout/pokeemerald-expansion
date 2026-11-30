PlasticOx_ClairGym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, PlasticOx_ClairGym_OnLoad
	.byte 0

PlasticOx_ClairGym_OnLoad:
	call_if_gt VAR_POX_BLACKTHORN_GYM_STATE, 0, PlasticOx_ClairGym_BuildBridge1
	call_if_gt VAR_POX_BLACKTHORN_GYM_STATE, 1, PlasticOx_ClairGym_BuildBridge2
	call_if_gt VAR_POX_BLACKTHORN_GYM_STATE, 2, PlasticOx_ClairGym_BuildBridge3
	call_if_gt VAR_POX_BLACKTHORN_GYM_STATE, 3, PlasticOx_ClairGym_BuildBridge4
	end

PlasticOx_ClairGym_TriggerBridge1::
	call PlasticOx_ClairGym_BuildBridge1
	playse SE_BANG
	special DrawWholeMapView
	setvar VAR_POX_BLACKTHORN_GYM_STATE, 1
	end

PlasticOx_ClairGym_BuildBridge1:
	setmetatile 19, 47, 0x35A, FALSE
	setmetatile 19, 48, 0x35A, FALSE
	setmetatile 19, 49, 0x35A, FALSE
	setmetatile 19, 50, 0x35A, FALSE
	setmetatile 19, 51, 0x35A, FALSE
	setmetatile 19, 52, 0x35A, FALSE
	setmetatile 19, 53, 0x35A, FALSE
	setmetatile 19, 54, 0x35A, FALSE
	setmetatile 20, 47, 0x35A, FALSE
	setmetatile 20, 48, 0x35A, FALSE
	setmetatile 20, 49, 0x35A, FALSE
	setmetatile 20, 50, 0x35A, FALSE
	setmetatile 20, 51, 0x35A, FALSE
	setmetatile 20, 52, 0x35A, FALSE
	setmetatile 20, 53, 0x35A, FALSE
	setmetatile 20, 54, 0x35A, FALSE
	setmetatile 21, 47, 0x35A, FALSE
	setmetatile 21, 48, 0x35A, FALSE
	setmetatile 21, 49, 0x35A, FALSE
	setmetatile 21, 50, 0x35A, FALSE
	setmetatile 21, 51, 0x35A, FALSE
	setmetatile 21, 52, 0x35A, FALSE
	setmetatile 21, 53, 0x35A, FALSE
	setmetatile 21, 54, 0x35A, FALSE
	return

PlasticOx_ClairGym_TriggerBridge2::
	call PlasticOx_ClairGym_BuildBridge2
	playse SE_BANG
	special DrawWholeMapView
	setvar VAR_POX_BLACKTHORN_GYM_STATE, 2
	end

PlasticOx_ClairGym_BuildBridge2:
	setmetatile 17, 35, 0x35A, FALSE
	setmetatile 17, 36, 0x35A, FALSE
	setmetatile 17, 37, 0x35A, FALSE
	setmetatile 17, 38, 0x35A, FALSE
	setmetatile 17, 39, 0x35A, FALSE
	setmetatile 17, 40, 0x35A, FALSE
	setmetatile 18, 35, 0x35A, FALSE
	setmetatile 18, 36, 0x35A, FALSE
	setmetatile 18, 37, 0x35A, FALSE
	setmetatile 18, 38, 0x35A, FALSE
	setmetatile 18, 39, 0x35A, FALSE
	setmetatile 18, 40, 0x35A, FALSE
	setmetatile 19, 35, 0x35A, FALSE
	setmetatile 19, 36, 0x35A, FALSE
	setmetatile 19, 37, 0x35A, FALSE
	setmetatile 19, 38, 0x35A, FALSE
	setmetatile 19, 39, 0x35A, FALSE
	setmetatile 19, 40, 0x35A, FALSE
	setmetatile 20, 32, 0x359, FALSE
	setmetatile 21, 32, 0x359, FALSE
	setmetatile 22, 32, 0x359, FALSE
	setmetatile 20, 35, 0x361, TRUE
	setmetatile 21, 35, 0x361, TRUE
	setmetatile 22, 35, 0x361, TRUE
	setmetatile 20, 33, 0x35A, FALSE
	setmetatile 20, 34, 0x35A, FALSE
	setmetatile 21, 33, 0x35A, FALSE
	setmetatile 21, 34, 0x35A, FALSE
	setmetatile 22, 33, 0x35A, FALSE
	setmetatile 22, 34, 0x35A, FALSE
	return

PlasticOx_ClairGym_TriggerBridge3::
	call PlasticOx_ClairGym_BuildBridge3
	playse SE_BANG
	special DrawWholeMapView
	setvar VAR_POX_BLACKTHORN_GYM_STATE, 3
	end

PlasticOx_ClairGym_BuildBridge3:
	setmetatile 17, 26, 0x359, FALSE
	setmetatile 18, 26, 0x359, FALSE
	setmetatile 19, 26, 0x359, FALSE
	setmetatile 20, 26, 0x359, FALSE
	setmetatile 21, 26, 0x359, FALSE
	setmetatile 22, 26, 0x359, FALSE
	setmetatile 23, 26, 0x359, FALSE
	setmetatile 17, 29, 0x361, TRUE
	setmetatile 18, 29, 0x361, TRUE
	setmetatile 19, 29, 0x361, TRUE
	setmetatile 20, 29, 0x361, TRUE
	setmetatile 21, 29, 0x361, TRUE
	setmetatile 22, 29, 0x361, TRUE
	setmetatile 23, 29, 0x361, TRUE
	setmetatile 17, 27, 0x35A, FALSE
	setmetatile 17, 28, 0x35A, FALSE
	setmetatile 18, 27, 0x35A, FALSE
	setmetatile 18, 28, 0x35A, FALSE
	setmetatile 19, 27, 0x35A, FALSE
	setmetatile 19, 28, 0x35A, FALSE
	setmetatile 20, 27, 0x35A, FALSE
	setmetatile 20, 28, 0x35A, FALSE
	setmetatile 21, 27, 0x35A, FALSE
	setmetatile 21, 28, 0x35A, FALSE
	setmetatile 22, 27, 0x35A, FALSE
	setmetatile 22, 28, 0x35A, FALSE
	setmetatile 23, 27, 0x35A, FALSE
	setmetatile 23, 28, 0x35A, FALSE
	return

PlasticOx_ClairGym_TriggerBridge4::
	call PlasticOx_ClairGym_BuildBridge4
	playse SE_BANG
	special DrawWholeMapView
	setvar VAR_POX_BLACKTHORN_GYM_STATE, 4
	end

PlasticOx_ClairGym_BuildBridge4:
	setmetatile 19, 11, 0x35A, FALSE
	setmetatile 19, 12, 0x35A, FALSE
	setmetatile 19, 13, 0x35A, FALSE
	setmetatile 19, 14, 0x35A, FALSE
	setmetatile 19, 15, 0x35A, FALSE
	setmetatile 20, 11, 0x35A, FALSE
	setmetatile 20, 12, 0x35A, FALSE
	setmetatile 20, 13, 0x35A, FALSE
	setmetatile 20, 14, 0x35A, FALSE
	setmetatile 20, 15, 0x35A, FALSE
	setmetatile 21, 11, 0x35A, FALSE
	setmetatile 21, 12, 0x35A, FALSE
	setmetatile 21, 13, 0x35A, FALSE
	setmetatile 21, 14, 0x35A, FALSE
	setmetatile 21, 15, 0x35A, FALSE
	return

PlasticOx_ClairGym_EventScript_Statue::
	lockall
	goto_if_set FLAG_BADGE08_GET, PlasticOx_ClairGym_EventScript_StatueWon
	msgbox PlasticOx_ClairGym_Text_Statue, MSGBOX_DEFAULT
	releaseall
	end

PlasticOx_ClairGym_EventScript_StatueWon:
	msgbox PlasticOx_ClairGym_Text_StatueWon, MSGBOX_DEFAULT
	releaseall
	end

PlasticOx_ClairGym_Text_Statue:
	.string "BLACKTHORN CITY POKéMON GYM\n"
	.string "LEADER: CLAIR$"

PlasticOx_ClairGym_Text_StatueWon:
	.string "BLACKTHORN CITY POKéMON GYM\n"
	.string "LEADER: CLAIR\p"
	.string "WINNING TRAINERS:\n"
	.string "{PLAYER}$"

PlasticOx_ClairGym_EventScript_Tobin::
	trainerbattle_single TRAINER_PLASTIC_OX_BLACKTHORN_TOBIN, PlasticOx_ClairGym_Text_TobinIntro, PlasticOx_ClairGym_Text_TobinDefeat
	msgbox PlasticOx_ClairGym_Text_TobinAfter, MSGBOX_AUTOCLOSE
	end

PlasticOx_ClairGym_Text_TobinIntro:
	.string "Nobody walks straight up to CLAIR.\n"
	.string "The floor makes you earn every step.$"

PlasticOx_ClairGym_Text_TobinDefeat:
	.string "The floor wins again.\n"
	.string "Just not against you.$"

PlasticOx_ClairGym_Text_TobinAfter:
	.string "Step on the marked stones and the next\n"
	.string "bridge comes down. Mind the edges.\p"
	.string "The lava doesn't care who you are.$"


PlasticOx_ClairGym_EventScript_Maren::
	trainerbattle_single TRAINER_PLASTIC_OX_BLACKTHORN_MAREN, PlasticOx_ClairGym_Text_MarenIntro, PlasticOx_ClairGym_Text_MarenDefeat
	msgbox PlasticOx_ClairGym_Text_MarenAfter, MSGBOX_AUTOCLOSE
	end

PlasticOx_ClairGym_Text_MarenIntro:
	.string "The heat keeps my MILOTIC's scales\n"
	.string "soft. Yours look a little dry.$"

PlasticOx_ClairGym_Text_MarenDefeat:
	.string "Fine, fine.\n"
	.string "Go on and sweat, then.$"

PlasticOx_ClairGym_Text_MarenAfter:
	.string "CLAIR keeps the hall this hot on\n"
	.string "purpose.\p"
	.string "She says a temper shows by the\n"
	.string "third bridge.$"


PlasticOx_ClairGym_EventScript_Keiran::
	trainerbattle_single TRAINER_PLASTIC_OX_BLACKTHORN_KEIRAN, PlasticOx_ClairGym_Text_KeiranIntro, PlasticOx_ClairGym_Text_KeiranDefeat
	msgbox PlasticOx_ClairGym_Text_KeiranAfter, MSGBOX_AUTOCLOSE
	end

PlasticOx_ClairGym_Text_KeiranIntro:
	.string "I've stood on this landing since\n"
	.string "sunrise.\p"
	.string "You're the first one who looked like\n"
	.string "they meant it.$"

PlasticOx_ClairGym_Text_KeiranDefeat:
	.string "Meant it, and then some.$"

PlasticOx_ClairGym_Text_KeiranAfter:
	.string "CLAIR lost a match once, years ago.\n"
	.string "She still trains like it was this\l"
	.string "morning.$"


PlasticOx_ClairGym_EventScript_Ansel::
	trainerbattle_single TRAINER_PLASTIC_OX_BLACKTHORN_ANSEL, PlasticOx_ClairGym_Text_AnselIntro, PlasticOx_ClairGym_Text_AnselDefeat
	msgbox PlasticOx_ClairGym_Text_AnselAfter, MSGBOX_AUTOCLOSE
	end

PlasticOx_ClairGym_Text_AnselIntro:
	.string "Last two before CLAIR.\p"
	.string "We fight like the bridges here:\n"
	.string "one at a time, and no railings.$"

PlasticOx_ClairGym_Text_AnselDefeat:
	.string "No railings.\n"
	.string "I should have remembered that.$"

PlasticOx_ClairGym_Text_AnselAfter:
	.string "She tests everything you brought,\n"
	.string "not just the strongest one.$"


PlasticOx_ClairGym_EventScript_Sera::
	trainerbattle_single TRAINER_PLASTIC_OX_BLACKTHORN_SERA, PlasticOx_ClairGym_Text_SeraIntro, PlasticOx_ClairGym_Text_SeraDefeat
	msgbox PlasticOx_ClairGym_Text_SeraAfter, MSGBOX_AUTOCLOSE
	end

PlasticOx_ClairGym_Text_SeraIntro:
	.string "My KINGDRA was a HORSEA I pulled out\n"
	.string "of the lake behind town.\p"
	.string "Not every dragon falls from the sky.$"

PlasticOx_ClairGym_Text_SeraDefeat:
	.string "Ha! Into the lake with me, then.$"

PlasticOx_ClairGym_Text_SeraAfter:
	.string "That lake is colder than it looks.\n"
	.string "CLAIR swims it every morning anyway.$"


PlasticOx_ClairGym_EventScript_Greeter::
	lock
	faceplayer
	msgbox PlasticOx_ClairGym_Text_Greeter, MSGBOX_DEFAULT
	specialvar VAR_RESULT, CheckBlackthornGymOURules
	goto_if_eq VAR_RESULT, 1, PlasticOx_ClairGym_EventScript_GreeterBannedMove
	goto_if_eq VAR_RESULT, 2, PlasticOx_ClairGym_EventScript_GreeterBannedItem
	goto_if_eq VAR_RESULT, 3, PlasticOx_ClairGym_EventScript_GreeterBannedSpecies
	goto_if_eq VAR_RESULT, 4, PlasticOx_ClairGym_EventScript_GreeterDuplicate
	goto_if_eq VAR_RESULT, 5, PlasticOx_ClairGym_EventScript_GreeterBannedAbility
	goto_if_eq VAR_RESULT, 6, PlasticOx_ClairGym_EventScript_GreeterBatonPass
	goto_if_eq VAR_RESULT, 7, PlasticOx_ClairGym_EventScript_GreeterBoostPasser
	release
	end

PlasticOx_ClairGym_EventScript_GreeterBannedMove::
	msgbox PlasticOx_ClairGym_Text_GreeterBannedMove, MSGBOX_DEFAULT
	release
	end

PlasticOx_ClairGym_EventScript_GreeterBannedItem::
	msgbox PlasticOx_ClairGym_Text_GreeterBannedItem, MSGBOX_DEFAULT
	release
	end

PlasticOx_ClairGym_EventScript_GreeterBannedSpecies::
	msgbox PlasticOx_ClairGym_Text_GreeterBannedSpecies, MSGBOX_DEFAULT
	release
	end

PlasticOx_ClairGym_EventScript_GreeterDuplicate::
	msgbox PlasticOx_ClairGym_Text_GreeterDuplicate, MSGBOX_DEFAULT
	release
	end

PlasticOx_ClairGym_EventScript_GreeterBannedAbility::
	msgbox PlasticOx_ClairGym_Text_GreeterBannedAbility, MSGBOX_DEFAULT
	release
	end

PlasticOx_ClairGym_EventScript_GreeterBatonPass::
	msgbox PlasticOx_ClairGym_Text_GreeterBatonPass, MSGBOX_DEFAULT
	release
	end

PlasticOx_ClairGym_EventScript_GreeterBoostPasser::
	msgbox PlasticOx_ClairGym_Text_GreeterBoostPasser, MSGBOX_DEFAULT
	release
	end

PlasticOx_ClairGym_Text_Greeter:
	.string "Yo! Champ in the making!\n"
	.string "Welcome to BLACKTHORN GYM.\p"
	.string "This GYM follows OU tier rules.\p"
	.string "Bring your best OU-tier POKéMON!$"

PlasticOx_ClairGym_Text_GreeterBannedMove:
	.string "BLACKTHORN GYM uses OU rules.\p"
	.string "That move is banned here.\n"
	.string "Please change it before entering.$"

PlasticOx_ClairGym_Text_GreeterBannedItem:
	.string "BLACKTHORN GYM uses OU rules.\p"
	.string "That item is banned here.\n"
	.string "Please remove it before entering.$"

PlasticOx_ClairGym_Text_GreeterBannedSpecies:
	.string "BLACKTHORN GYM uses OU rules.\p"
	.string "{STR_VAR_1} is a {STR_VAR_2}.\p"
	.string "That POKéMON is over the tier.\n"
	.string "Please leave it in the PC.$"

PlasticOx_ClairGym_Text_GreeterDuplicate:
	.string "BLACKTHORN GYM uses OU rules.\p"
	.string "{STR_VAR_1} is a second {STR_VAR_2}.\p"
	.string "Only one of each POKéMON.\n"
	.string "Please leave one in the PC.$"

PlasticOx_ClairGym_Text_GreeterBannedAbility:
	.string "BLACKTHORN GYM uses OU rules.\p"
	.string "{STR_VAR_1} has {STR_VAR_2}.\p"
	.string "That ability is banned here.\n"
	.string "Please leave it in the PC.$"

PlasticOx_ClairGym_Text_GreeterBatonPass:
	.string "BLACKTHORN GYM uses OU rules.\p"
	.string "{STR_VAR_1} has BATON PASS\n"
	.string "with {STR_VAR_2}.\p"
	.string "That combination is banned here.\n"
	.string "Please change its moves.$"

PlasticOx_ClairGym_Text_GreeterBoostPasser:
	.string "BLACKTHORN GYM uses OU rules.\p"
	.string "{STR_VAR_1} can BATON PASS\n"
	.string "{STR_VAR_2} boosts too.\p"
	.string "Only one POKéMON may pass boosts.\n"
	.string "Please change its moves.$"
