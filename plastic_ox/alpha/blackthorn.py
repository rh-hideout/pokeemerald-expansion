"""Blackthorn City: doors, the Ice Path mouth, and the town's own lines.

Applied by build_story.py after region_v7.apply_region. Owns, on
BlackthornCity_hns:

* every front door as a real warp, by tile (indices 0-3 are kept for the
  Pokemon Center, Mart, Gym and Dragon's Den, which other maps point at):
    0 (27,48) Pokemon Center      4 (21,39) House 1 (grandmother, DRATINI)
    1 (16,48) Blackthorn Mart     5 (36,41) House 2 (laundress)
    2 (24,26) CLAIR's Gym         6 (10,49) House 3 (move deleter, tutor)
    3 (26,12) Dragon's Den        7 (42,22) the old Ice Path mouth
* the Ice Path mouth on the east side as the north end of METEOR FALLS:
  it pairs with MeteorFalls_1F_1R's east stair (27,18), which used to warp to
  itself while a coord trigger teleported the player into the middle of town;
* the Gym's own front door (24,26) instead of a trigger on a plain tile at
  (16,28); the doorman stands beside the real door;
* the two outdoor NPC lines that duplicated each other.

The interiors themselves are imported once by import_blackthorn_interiors.py.
Route 45 joins Blackthorn's south edge by its native HNS map connection
(region_v7.SEAM_TRAILS 'blackthorn_route45').
"""
import json
import re

TOWN = 'BlackthornCity_hns'
FALLS = 'MeteorFalls_1F_1R'
FALLS_STAIR = (27, 18)      # MeteorFalls_1F_1R warp 0
ICE_MOUTH = (42, 22)
GYM_DOOR = (24, 26)
DOORMAN = (23, 27)

# name -> (Blackthorn door, Blackthorn warp id)
INTERIORS = {
    'BlackthornCity_House1_hns': ((21, 39), 4),
    'BlackthornCity_House2_hns': ((36, 41), 5),
    'BlackthornCity_House3_hns': ((10, 49), 6),
    'BlackthornCity_Mart_hns': ((16, 48), 1),
}


def warp(x, y, dest, wid):
    return dict(x=x, y=y, elevation=0, dest_map=dest, dest_warp_id=str(wid))


NPC_TEXT = {
    'BlackthornCity_EventScript_Npc3_Text':
        'The feed order comes up from\\nROUTE 45 on Tuesdays.\\pMiss the truck and the whole town\\neats rice until the next one.$',
    'BlackthornCity_EventScript_Npc4_Text':
        "That cave mouth is the long way\\ndown into METEOR FALLS.\\pThe cold comes up it after dark.\\nI'd be through before then.$",
}


def install(read, put):
    path = f'data/maps/{TOWN}/map.json'
    d = json.loads(read(path))
    old = d['warp_events']
    gym = next((w for w in old if w['dest_map'] == 'MAP_PLASTIC_OX_CLAIR_GYM'), None)
    den = next(w for w in old if w['dest_map'] == 'MAP_DRAGONS_DEN_ENTRANCE_HNS')
    d['warp_events'] = [
        warp(27, 48, 'MAP_POKEMON_CENTER_JOHTO_HNS', 0),
        warp(16, 48, 'MAP_BLACKTHORN_CITY_MART_HNS', 0),
        warp(*GYM_DOOR, 'MAP_PLASTIC_OX_CLAIR_GYM', gym['dest_warp_id'] if gym else 0),
        warp(*(den['x'], den['y']), den['dest_map'], den['dest_warp_id']),
        warp(21, 39, 'MAP_BLACKTHORN_CITY_HOUSE1_HNS', 0),
        warp(36, 41, 'MAP_BLACKTHORN_CITY_HOUSE2_HNS', 0),
        warp(10, 49, 'MAP_BLACKTHORN_CITY_HOUSE3_HNS', 0),
        warp(*ICE_MOUTH, 'MAP_METEOR_FALLS_1F_1R', 0),
    ]
    for w in d['warp_events']:
        if w['dest_map'] in ('MAP_POKEMON_CENTER_JOHTO_HNS', 'MAP_BLACKTHORN_CITY_MART_HNS') or 'HOUSE' in w['dest_map']:
            w['elevation'] = 3
    d['coord_events'] = [c for c in d.get('coord_events', []) if c.get('script') != 'BlackthornCity_EventScript_GymDoor']
    for o in d['object_events']:
        if o.get('script') == 'Pox_ClairGuide':
            o['x'], o['y'] = DOORMAN
    put(path, json.dumps(d, indent=2) + '\n')

    path = f'data/maps/{TOWN}/scripts.inc'
    s = read(path)
    # The Gym door is a real door now; drop the trigger script and its note.
    s = re.sub(r'@ The GYM door at \(16,28\).*?BlackthornCity_EventScript_GymDoor::\n.*?\tend\n\n', '', s, flags=re.S)
    # Npc1/Npc2 have no object; their lines were copied onto Npc3/Npc4.
    for n in ('Npc1', 'Npc2'):
        s = re.sub(rf'BlackthornCity_EventScript_{n}::\n.*?\tend\n\n', '', s, flags=re.S)
        s = re.sub(rf'BlackthornCity_EventScript_{n}_Text:\n\t\.string "[^\n]*"\n\n', '', s)
    for label, text in NPC_TEXT.items():
        s = re.sub(rf'({label}:\n\t\.string )"[^\n]*"', lambda m: m[1] + '"' + text + '"', s)
    put(path, s)

    path = f'data/maps/{FALLS}/map.json'
    d = json.loads(read(path))
    w = d['warp_events'][0]
    assert (w['x'], w['y']) == FALLS_STAIR, w
    w.update(dest_map='MAP_BLACKTHORN_CITY_HNS', dest_warp_id='7')
    put(path, json.dumps(d, indent=2) + '\n')
