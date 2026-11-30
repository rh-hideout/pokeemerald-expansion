BlackthornCity_hns_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_BlackthornCity_hns
	.byte 0

BlackthornCity_EventScript_Npc3::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc3_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_Npc4::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc4_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_Npc5::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc5_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_Npc6::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc6_Text, MSGBOX_NPC
	release
	end

@ Dragon's Den door (26,12). The elder is hidden by FLAG_SYS_GAME_CLEAR, so
@ the Den opens with the Hall of Fame.
BlackthornCity_EventScript_DenElder::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_DenElder_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_DenElder_Text:
	.string "This is the DRAGON'S DEN, and I\nhave kept its door for forty years.\pThe POKéMON inside are far too\npowerful. I've turned GYM LEADERS\laround on this step.\pThe only name that opens it is one\nwritten in the HALL OF FAME.$"

BlackthornCity_EventScript_Npc3_Text:
	.string "The feed order comes up from\nROUTE 45 on Tuesdays.\pMiss the truck and the whole town\neats rice until the next one.$"

BlackthornCity_EventScript_Npc4_Text:
	.string "That cave mouth is the long way\ndown into METEOR FALLS.\pThe cold comes up it after dark.\nI'd be through before then.$"

BlackthornCity_EventScript_Npc5_Text:
	.string "I cycle the switchbacks up from\nROUTE 45 every morning. My legs\phave stopped speaking to me.$"

BlackthornCity_EventScript_Npc6_Text:
	.string "I meditate under the falls\nbehind town. The cold water\psharpens the mind.$"
