FabasForest_MapScripts::
	.byte 0

FabasForest_EventScript_RiverSign::
	msgbox FabasForest_Text_RiverSign, MSGBOX_SIGN
	end

FabasForest_Text_RiverSign:
	.string "RIVER OF STONES\n"
	.string "“A beautiful and peaceful place!”$"

FabasForest_EventScript_HouseSign::
	msgbox FabasForest_Text_HouseSign, MSGBOX_SIGN
	end

FabasForest_Text_HouseSign:
	.string "BUG CATCHERS' RETREAT$"

FabasForest_EventScript_LairSign::
	msgbox FabasForest_Text_LairSign, MSGBOX_SIGN
	end

FabasForest_Text_LairSign:
	.string "BEWARE OF WILD BUGS!!!$"