BlackthornCity_House1_hns_MapScripts::
	.byte 0

BlackthornCity_House1_EventScript_Granny::
	msgbox BlackthornCity_House1_Text_Granny, MSGBOX_NPC
	end

BlackthornCity_House1_EventScript_Dratini::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_DRATINI, CRY_MODE_NORMAL
	msgbox BlackthornCity_House1_Text_Dratini, MSGBOX_DEFAULT
	waitmoncry
	release
	end

BlackthornCity_House1_Text_Granny:
	.string "The last bus down to ROUTE 45\n"
	.string "leaves at four.\p"
	.string "Sixty years I've watched it go,\n"
	.string "and never once been on it.\p"
	.string "Why would I? Everything I want\n"
	.string "is asleep by the stove.$"

BlackthornCity_House1_Text_Dratini:
	.string "DRATINI: Draaa…\p"
	.string "It curls tighter and goes back\n"
	.string "to sleep.$"
