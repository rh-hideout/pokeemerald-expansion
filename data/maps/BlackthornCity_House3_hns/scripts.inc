BlackthornCity_House3_hns_MapScripts::
	.byte 0

BlackthornCity_House3_EventScript_MoveTutor::
	goto Common_EventScript_MoveRelearner
	end

BlackthornCity_House3_EventScript_MoveDeleter::
	lockall
	faceplayer
	msgbox BlackthornCity_House3_Text_ICanMakeMonForget, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackthornCity_House3_EventScript_ComeAgain
BlackthornCity_House3_EventScript_ChooseMon::
	msgbox BlackthornCity_House3_Text_WhichMon, MSGBOX_DEFAULT
	special ChoosePartyMon
	waitstate
	goto_if_eq VAR_0x8004, PARTY_NOTHING_CHOSEN, BlackthornCity_House3_EventScript_ComeAgain
	special IsSelectedMonEgg
	goto_if_eq VAR_RESULT, TRUE, BlackthornCity_House3_EventScript_Egg
	special GetNumMovesSelectedMonHas
	goto_if_eq VAR_RESULT, 1, BlackthornCity_House3_EventScript_OneMove
	msgbox BlackthornCity_House3_Text_WhichMove, MSGBOX_DEFAULT
	fadescreen FADE_TO_BLACK
	special MoveDeleterChooseMoveToForget
	fadescreen FADE_FROM_BLACK
	goto_if_eq VAR_0x8005, MAX_MON_MOVES, BlackthornCity_House3_EventScript_ChooseMon
	special BufferMoveDeleterNicknameAndMove
	msgbox BlackthornCity_House3_Text_Confirm, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, BlackthornCity_House3_EventScript_ComeAgain
	special IsLastMonThatKnowsSurf
	goto_if_eq VAR_RESULT, TRUE, BlackthornCity_House3_EventScript_Surf
	special MoveDeleterForgetMove
	playfanfare MUS_MOVE_DELETED
	waitfanfare
	msgbox BlackthornCity_House3_Text_Forgotten, MSGBOX_DEFAULT
	releaseall
	end

BlackthornCity_House3_EventScript_OneMove::
	special BufferMoveDeleterNicknameAndMove
	msgbox BlackthornCity_House3_Text_OneMove, MSGBOX_DEFAULT
	releaseall
	end

BlackthornCity_House3_EventScript_Egg::
	msgbox BlackthornCity_House3_Text_Egg, MSGBOX_DEFAULT
	releaseall
	end

BlackthornCity_House3_EventScript_Surf::
	special BufferMoveDeleterNicknameAndMove
	msgbox BlackthornCity_House3_Text_Surf, MSGBOX_DEFAULT
	releaseall
	end

BlackthornCity_House3_EventScript_ComeAgain::
	msgbox BlackthornCity_House3_Text_ComeAgain, MSGBOX_DEFAULT
	releaseall
	end

BlackthornCity_House3_Text_ICanMakeMonForget:
	.string "My brother next to me teaches moves.\n"
	.string "I take them away again.\p"
	.string "Between us the house breaks even.\n"
	.string "Shall one of yours forget a move?$"

BlackthornCity_House3_Text_WhichMon:
	.string "Which POKéMON, then?$"

BlackthornCity_House3_Text_WhichMove:
	.string "And which move goes?$"

BlackthornCity_House3_Text_Confirm:
	.string "{STR_VAR_1} forgets {STR_VAR_2}.\n"
	.string "No taking it back. Go on?$"

BlackthornCity_House3_Text_Forgotten:
	.string "Done. {STR_VAR_1} has forgotten\n"
	.string "{STR_VAR_2}. Lighter already.$"

BlackthornCity_House3_Text_OneMove:
	.string "{STR_VAR_1} knows only the one move.\n"
	.string "I won't leave it with nothing.$"

BlackthornCity_House3_Text_Egg:
	.string "An EGG? There's nothing in there\n"
	.string "to forget yet.$"

BlackthornCity_House3_Text_Surf:
	.string "{STR_VAR_1} is the last one carrying\n"
	.string "SURF. You'd be stranded. No.$"

BlackthornCity_House3_Text_ComeAgain:
	.string "We're open till the lamps go off.$"
