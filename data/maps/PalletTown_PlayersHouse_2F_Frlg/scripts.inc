# 1 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_Frlg_MapScripts::
# 2 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	map_script MAP_SCRIPT_ON_TRANSITION, PalletTown_PlayersHouse_2F_OnTransition
# 3 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, PalletTown_PlayersHouse_2F_OnWarp
# 4 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	.byte 0
# 5 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"

# 6 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_OnTransition::
# 7 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	call_if_eq VAR_MAP_SCENE_PALLET_TOWN_PLAYERS_HOUSE_2F, 0, PalletTown_PlayersHouse_2F_EventScript_SetRespawn
# 8 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	end
# 9 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"

# 10 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_EventScript_SetRespawn::
# 11 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	setrespawn HEAL_LOCATION_PALLET_TOWN
# 12 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	return
# 13 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"

# 14 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_OnWarp::
# 15 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	map_script_2 VAR_MAP_SCENE_PALLET_TOWN_PLAYERS_HOUSE_2F, 0, PalletTown_PlayersHouse_2F_FirstWarpIn
# 16 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	.2byte 0
# 17 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"

# 18 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_FirstWarpIn::
# 19 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	turnobject LOCALID_PLAYER, DIR_NORTH
# 20 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	setvar VAR_MAP_SCENE_PALLET_TOWN_PLAYERS_HOUSE_2F, 1
# 21 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	end
# 22 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"

# 23 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_EventScript_NES::
# 24 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
    callnative StartNewPokeballCaseUI
# 25 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
    waitstate
# 26 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
    end
# 27 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"

# 28 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_EventScript_Sign::
# 29 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	msgbox PalletTown_PlayersHouse_2F_Text_PressLRForHelp, MSGBOX_SIGN
# 30 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	end
# 31 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"

# 32 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
PalletTown_PlayersHouse_2F_Text_PressLRForHelp::
# 33 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	.string "It's a posted notice…\p"
# 34 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	.string "If you're confused, ask for HELP!\n"
# 35 "data/maps/PalletTown_PlayersHouse_2F_Frlg/scripts.pory"
	.string "Press the L or R Button!$"
