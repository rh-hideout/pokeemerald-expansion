MeteorFalls_1F_2R_MapScripts::
	.byte 0

@ Plastic Ox: the cave's two fights on the way down to Blackthorn. No
@ rematches or match calls; the lines are the same before and after badge 8.
MeteorFalls_1F_2R_EventScript_Nicolas::
	trainerbattle_single TRAINER_NICOLAS_1, MeteorFalls_1F_2R_Text_NicolasIntro, MeteorFalls_1F_2R_Text_NicolasDefeat
	msgbox MeteorFalls_1F_2R_Text_NicolasPostBattle, MSGBOX_AUTOCLOSE
	end

MeteorFalls_1F_2R_EventScript_John::
	trainerbattle_double TRAINER_JOHN_AND_JAY_1, MeteorFalls_1F_2R_Text_JohnIntro, MeteorFalls_1F_2R_Text_JohnDefeat, MeteorFalls_1F_2R_Text_JohnNotEnoughMons
	msgbox MeteorFalls_1F_2R_Text_JohnPostBattle, MSGBOX_AUTOCLOSE
	end

MeteorFalls_1F_2R_EventScript_Jay::
	trainerbattle_double TRAINER_JOHN_AND_JAY_1, MeteorFalls_1F_2R_Text_JayIntro, MeteorFalls_1F_2R_Text_JayDefeat, MeteorFalls_1F_2R_Text_JayNotEnoughMons
	msgbox MeteorFalls_1F_2R_Text_JayPostBattle, MSGBOX_AUTOCLOSE
	end

MeteorFalls_1F_2R_Text_NicolasIntro:
	.string "Everyone said the mountain would\n"
	.string "make me stronger.\p"
	.string "Let's find out if it did.$"

MeteorFalls_1F_2R_Text_NicolasDefeat:
	.string "Mostly it made me cold.$"

MeteorFalls_1F_2R_Text_NicolasPostBattle:
	.string "I came up here to get strong.\n"
	.string "It mostly made me cold.\p"
	.string "I stayed anyway. Don't ask me why.$"

MeteorFalls_1F_2R_Text_JohnIntro:
	.string "JOHN: Fifty years, and she still\n"
	.string "leads with the same POKéMON she had\l"
	.string "the day we met.\p"
	.string "I've never once been ready for it.\n"
	.string "Let's see if you are.$"

MeteorFalls_1F_2R_Text_JohnDefeat:
	.string "JOHN: That was my fault.\n"
	.string "She'll tell you it was my fault.$"

MeteorFalls_1F_2R_Text_JohnPostBattle:
	.string "JOHN: We walk up here every autumn.\n"
	.string "The thermos is hers. The map is mine.\p"
	.string "Neither of us has needed the map\n"
	.string "in thirty years.$"

MeteorFalls_1F_2R_Text_JohnNotEnoughMons:
	.string "JOHN: We only battle two against two.\n"
	.string "Come back with a second POKéMON.$"

MeteorFalls_1F_2R_Text_JayIntro:
	.string "JAY: He says I always lead with the\n"
	.string "same POKéMON.\p"
	.string "He's right. He just never learns\n"
	.string "what to do about it.$"

MeteorFalls_1F_2R_Text_JayDefeat:
	.string "JAY: Well. That's a first.\n"
	.string "Don't let him gloat; it wasn't him.$"

MeteorFalls_1F_2R_Text_JayPostBattle:
	.string "JAY: Have some tea before you go on.\n"
	.string "The falls get colder the deeper you\l"
	.string "walk, and nobody down there will\l"
	.string "offer you any.$"

MeteorFalls_1F_2R_Text_JayNotEnoughMons:
	.string "JAY: Two of us, two of yours, dear.\n"
	.string "Fetch another and we'll wait.$"
