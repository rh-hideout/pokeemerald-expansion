PetalburgCity_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PetalburgCity_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

PetalburgCity_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_PETALBURG_CITY
	call Common_EventScript_UpdateBrineyLocation
	end

PetalburgCity_PokemonCenter_1F_EventScript_Nurse::
	setvar VAR_0x800B, LOCALID_PETALBURG_NURSE
	call Common_EventScript_PkmnCenterNurse
	waitmessage
	waitbuttonpress
	release
	end

PetalburgCity_PokemonCenter_1F_EventScript_FatMan::
	msgbox PetalburgCity_PokemonCenter_1F_Text_PCStorageSystem, MSGBOX_NPC
	end

PetalburgCity_PokemonCenter_1F_EventScript_Youngster::
	msgbox PetalburgCity_PokemonCenter_1F_Text_OranBerryRegainedHP, MSGBOX_NPC
	end

PetalburgCity_PokemonCenter_1F_EventScript_Woman::
	lock
	faceplayer
	msgbox PetalburgCity_PokemonCenter_1F_Text_ManyTypesOfPokemon, MSGBOX_DEFAULT
	specialvar VAR_RESULT, IsStarterInParty
	goto_if_eq VAR_RESULT, TRUE, PetalburgCity_PokemonCenter_1F_EventScript_SayStarterTypeInfo
	release
	end

PetalburgCity_PokemonCenter_1F_EventScript_SayStarterTypeInfo::
	call_if_eq VAR_STARTER_MON, 0, PetalburgCity_PokemonCenter_1F_EventScript_SaySandileType
	call_if_eq VAR_STARTER_MON, 1, PetalburgCity_PokemonCenter_1F_EventScript_SayRolycolyType
	call_if_eq VAR_STARTER_MON, 2, PetalburgCity_PokemonCenter_1F_EventScript_SayFrigibaxType
	release
	end

PetalburgCity_PokemonCenter_1F_EventScript_SaySandileType::
	msgbox PetalburgCity_PokemonCenter_1F_Text_SandileTypes, MSGBOX_DEFAULT
	return

PetalburgCity_PokemonCenter_1F_EventScript_SayRolycolyType::
	msgbox PetalburgCity_PokemonCenter_1F_Text_RolycolyType, MSGBOX_DEFAULT
	return

PetalburgCity_PokemonCenter_1F_EventScript_SayFrigibaxType::
	msgbox PetalburgCity_PokemonCenter_1F_Text_FrigibaxTypes, MSGBOX_DEFAULT
	return

PetalburgCity_PokemonCenter_1F_Text_PCStorageSystem:
	.string "That PC-based POKéMON Storage\n"
	.string "System…\p"
	.string "Whoever made it must be some kind\n"
	.string "of a scientific wizard!$"

PetalburgCity_PokemonCenter_1F_Text_OranBerryRegainedHP:
	.string "When my POKéMON ate an\n"
	.string "ORAN BERRY, it regained HP!$"

PetalburgCity_PokemonCenter_1F_Text_ManyTypesOfPokemon:
	.string "There are many types of POKéMON.\p"
	.string "All types have their strengths and\n"
	.string "weaknesses against other types.\p"
	.string "Depending on the types of POKéMON,\n"
	.string "a battle could be easy or hard.$"

PetalburgCity_PokemonCenter_1F_Text_SandileTypes:
	.string "For example, your SANDILE\n"
	.string "is a GROUND- and DARK-type.\p"
	.string "GROUND is strong against FIRE,\n"
	.string "ROCK and ELECTRIC types.\p"
	.string "DARK is strong against GHOST and\n"
	.string "PSYCHIC types.\p"
	.string "But, it's weak to WATER, GRASS,\n"
	.string "ICE, FIGHTING, BUG and FAIRY.$"

PetalburgCity_PokemonCenter_1F_Text_RolycolyType:
	.string "For example, your ROLYCOLY\n"
	.string "is a ROCK type.\p"
	.string "ROCK is strong against FIRE, ICE,\n"
	.string "FLYING and BUG types.\p"
	.string "But, it's weak against WATER,\n"
	.string "GRASS, FIGHTING, GROUND and\n"
	.string "STEEL types.$"

PetalburgCity_PokemonCenter_1F_Text_FrigibaxTypes:
	.string "For example, your FRIGIBAX\n"
	.string "is a DRAGON- and ICE-type.\p"
	.string "DRAGON is strong against DRAGON.\p"
	.string "ICE is strong against GRASS,\n"
	.string "GROUND, FLYING and DRAGON.\p"
	.string "But, it's weak to FIGHTING, ROCK,\n"
	.string "STEEL, FIRE, DRAGON and FAIRY.$"

