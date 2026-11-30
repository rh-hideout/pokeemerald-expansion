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
* the two outdoor NPC lines that duplicated each other;
* the town's music (a Kanto route theme before; now an RG town theme);
* CLAIR's Gym interior beyond what build_story.room() lays down: the HNS lava
  hall's four bridges (VAR_POX_BLACKTHORN_GYM_STATE), its two statues, five
  Gym trainers (TRAINER_PLASTIC_OX_BLACKTHORN_*, ids 987-991, win flags in the
  POX_KANTO_TRAINER_FLAGS block) and the dragons resting on the ledges.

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


TOWN_MUSIC = 'MUS_RG_FUCHSIA'

GYM = 'PlasticOx_ClairGym'
GYM_VAR = 'VAR_POX_BLACKTHORN_GYM_STATE'
GYM_TRAINER_ID_START = 987
# (suffix, name, pic, gender, object gfx, x, y, facing, intro, defeat, after)
# In walking order: the two on the first landing, the one at the east turn,
# then the last pair in front of CLAIR's dais.
GYM_TRAINERS = [
    ('TOBIN', 'TOBIN', 'Cooltrainer M', 'Male', 'OBJ_EVENT_GFX_COOLTRAINER_M_HNS', 15, 42, 'RIGHT',
     "Nobody walks straight up to CLAIR.\\nThe floor makes you earn every step.",
     "The floor wins again.\\nJust not against you.",
     "Step on the marked stones and the next\\nbridge comes down. Mind the edges.\\pThe lava doesn't care who you are."),
    ('MAREN', 'MAREN', 'Cooltrainer F', 'Female', 'OBJ_EVENT_GFX_COOLTRAINER_F_HNS', 21, 42, 'LEFT',
     "The heat keeps my MILOTIC's scales\\nsoft. Yours look a little dry.",
     "Fine, fine.\\nGo on and sweat, then.",
     "CLAIR keeps the hall this hot on\\npurpose.\\pShe says a temper shows by the\\nthird bridge."),
    ('KEIRAN', 'KEIRAN', 'Cooltrainer M', 'Male', 'OBJ_EVENT_GFX_COOLTRAINER_M_HNS', 30, 30, 'DOWN',
     "I've stood on this landing since\\nsunrise.\\pYou're the first one who looked like\\nthey meant it.",
     "Meant it, and then some.",
     "CLAIR lost a match once, years ago.\\nShe still trains like it was this\\lmorning."),
    ('ANSEL', 'ANSEL', 'Cooltrainer M', 'Male', 'OBJ_EVENT_GFX_COOLTRAINER_M_HNS', 18, 17, 'RIGHT',
     "Last two before CLAIR.\\pWe fight like the bridges here:\\none at a time, and no railings.",
     "No railings.\\nI should have remembered that.",
     "She tests everything you brought,\\nnot just the strongest one."),
    ('SERA', 'SERA', 'Cooltrainer F', 'Female', 'OBJ_EVENT_GFX_COOLTRAINER_F_HNS', 22, 17, 'LEFT',
     "My KINGDRA was a HORSEA I pulled out\\nof the lake behind town.\\pNot every dragon falls from the sky.",
     "Ha! Into the lake with me, then.",
     "That lake is colder than it looks.\\nCLAIR swims it every morning anyway."),
]
# Dragons resting on the ledges (donor art positions; the Magcargo is pinned).
GYM_DECOR = [('DRAGONITE', 11, 15), ('CHARIZARD', 28, 20), ('DRAGONAIR', 14, 50),
             ('DRAGONAIR', 26, 50), ('MAGCARGO', 28, 53)]
# Bridges: stepping on a trigger row lays the next bridge (donor metatiles).
# (state that arms the trigger, trigger tiles, setmetatile list)
BRIDGE_FLOOR, BRIDGE_TOP, BRIDGE_BOTTOM = 0x35A, 0x359, 0x361


def _rect(xs, ys, tile, solid=False):
    return [(x, y, tile, solid) for x in xs for y in ys]


BRIDGES = [
    (0, [(19, 55), (20, 55), (21, 55)], _rect(range(19, 22), range(47, 55), BRIDGE_FLOOR)),
    (1, [(17, 41), (18, 41), (19, 41)],
     _rect(range(17, 20), range(35, 41), BRIDGE_FLOOR) + _rect(range(20, 23), [32], BRIDGE_TOP)
     + _rect(range(20, 23), [35], BRIDGE_BOTTOM, True) + _rect(range(20, 23), range(33, 35), BRIDGE_FLOOR)),
    (2, [(25, 26), (25, 27), (25, 28)],
     _rect(range(17, 24), [26], BRIDGE_TOP) + _rect(range(17, 24), [29], BRIDGE_BOTTOM, True)
     + _rect(range(17, 24), range(27, 29), BRIDGE_FLOOR)),
    (3, [(19, 16), (20, 16), (21, 16)], _rect(range(19, 22), range(11, 16), BRIDGE_FLOOR)),
]


def gym_trainer_id(suffix):
    return 'TRAINER_PLASTIC_OX_BLACKTHORN_' + suffix


def gym_objects():
    objs = []
    for suffix, _n, _p, _g, gfx, x, y, facing, *_t in GYM_TRAINERS:
        objs.append(dict(graphics_id=gfx, x=x, y=y, elevation=0,
                         movement_type=f'MOVEMENT_TYPE_FACE_{facing}', movement_range_x=0,
                         movement_range_y=0, trainer_type='TRAINER_TYPE_NORMAL',
                         trainer_sight_or_berry_tree_id='4',
                         script=f'PlasticOx_ClairGym_EventScript_{suffix.title()}', flag='0'))
    for species, x, y in GYM_DECOR:
        objs.append(dict(graphics_id=f'OBJ_EVENT_GFX_SPECIES({species})', x=x, y=y, elevation=0,
                         movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
                         trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0',
                         script='0x0', flag='0'))
    return objs


def gym_scripts():
    p = 'PlasticOx_ClairGym_'
    out = [f'{p}MapScripts::\n\tmap_script MAP_SCRIPT_ON_LOAD, {p}OnLoad\n\t.byte 0\n\n'
           f'{p}OnLoad:\n'
           + ''.join(f'\tcall_if_gt {GYM_VAR}, {i}, {p}BuildBridge{i + 1}\n' for i in range(len(BRIDGES)))
           + '\tend\n']
    for i, (_state, _tiles, metatiles) in enumerate(BRIDGES, 1):
        out.append(f'{p}TriggerBridge{i}::\n\tcall {p}BuildBridge{i}\n\tplayse SE_BANG\n'
                   f'\tspecial DrawWholeMapView\n\tsetvar {GYM_VAR}, {i}\n\tend\n\n'
                   f'{p}BuildBridge{i}:\n'
                   + ''.join(f'\tsetmetatile {x}, {y}, 0x{t:03X}, {"TRUE" if s else "FALSE"}\n'
                             for x, y, t, s in metatiles)
                   + '\treturn\n')
    out.append(f'{p}EventScript_Statue::\n\tlockall\n\tgoto_if_set FLAG_BADGE08_GET, {p}EventScript_StatueWon\n'
               f'\tmsgbox {p}Text_Statue, MSGBOX_DEFAULT\n\treleaseall\n\tend\n\n'
               f'{p}EventScript_StatueWon:\n\tmsgbox {p}Text_StatueWon, MSGBOX_DEFAULT\n\treleaseall\n\tend\n\n'
               f'{p}Text_Statue:\n\t.string "BLACKTHORN CITY POKéMON GYM\\n"\n'
               f'\t.string "LEADER: CLAIR$"\n\n'
               f'{p}Text_StatueWon:\n\t.string "BLACKTHORN CITY POKéMON GYM\\n"\n'
               f'\t.string "LEADER: CLAIR\\p"\n\t.string "WINNING TRAINERS:\\n"\n'
               f'\t.string "{{PLAYER}}$"\n')
    for suffix, _n, _p, _g, _gfx, _x, _y, _f, intro, defeat, after in GYM_TRAINERS:
        s = f'{p}EventScript_{suffix.title()}'
        t = f'{p}Text_{suffix.title()}'
        out.append(f'{s}::\n\ttrainerbattle_single {gym_trainer_id(suffix)}, {t}Intro, {t}Defeat\n'
                   f'\tmsgbox {t}After, MSGBOX_AUTOCLOSE\n\tend\n\n'
                   + ''.join(f'{t}{k}:\n' + _strings(v) + '\n' for k, v in
                             (('Intro', intro), ('Defeat', defeat), ('After', after))))
    return '\n'.join(out)


def _strings(text):
    """One .string per line, keeping the control code that ends each line."""
    parts = re.split(r'(\\[npl])', text)
    lines, cur = [], ''
    for part in parts:
        cur += part
        if re.fullmatch(r'\\[npl]', part):
            lines.append(cur)
            cur = ''
    lines.append(cur + '$')
    return ''.join(f'\t.string "{line}"\n' for line in lines)


def install_gym(read, put):
    path = f'data/maps/{GYM}/map.json'
    d = json.loads(read(path))
    ours = {o['script'] for o in gym_objects()} - {'0x0'}
    d['object_events'] = [o for o in d['object_events'] if o['script'] not in ours
                          and not o['graphics_id'].startswith('OBJ_EVENT_GFX_SPECIES(')]
    d['object_events'] += gym_objects()
    d['coord_events'] = [dict(type='trigger', x=x, y=y, elevation=0, var=GYM_VAR, var_value=str(state),
                              script=f'PlasticOx_ClairGym_TriggerBridge{i}')
                         for i, (state, tiles, _m) in enumerate(BRIDGES, 1) for x, y in tiles]
    d['bg_events'] = [dict(type='sign', x=x, y=55, elevation=0, player_facing_dir='BG_EVENT_PLAYER_FACING_NORTH',
                           script='PlasticOx_ClairGym_EventScript_Statue') for x in (17, 23)]
    put(path, json.dumps(d, indent=2) + '\n')

    # room() wrote the greeter scripts after a bare MapScripts header; swap the
    # header for the bridge puzzle and keep everything after it.
    path = f'data/maps/{GYM}/scripts.inc'
    s = read(path)
    s = re.sub(r'\APlasticOx_ClairGym_MapScripts::\n\t\.byte 0\n', '', s)
    put(path, gym_scripts() + '\n' + s.lstrip('\n'))

    path = 'include/constants/opponents.h'
    s = read(path)
    for i, (suffix, *_rest) in enumerate(GYM_TRAINERS, GYM_TRAINER_ID_START):
        define = f'#define {gym_trainer_id(suffix)} {i}\n'
        if define not in s:
            s = s.replace('// End Plastic Ox story trainers.', define + '// End Plastic Ox story trainers.')
    last = GYM_TRAINER_ID_START + len(GYM_TRAINERS)
    for c in ['TRAINERS_COUNT_EMERALD', 'MAX_TRAINERS_COUNT_EMERALD']:
        s = re.sub(r'(#define ' + c + r'\s+)(\d+)', lambda m: m[1] + str(max(last, int(m[2]))), s)
    put(path, s)

    # Party stubs; apply_trainer_teams_v2.py owns the Pokemon.
    party = read('src/data/trainers.party')
    for suffix, name, pic, gender, *_rest in GYM_TRAINERS:
        tid = gym_trainer_id(suffix)
        if f'=== {tid} ===' in party:
            continue
        party = party.rstrip('\n') + (f'\n\n=== {tid} ===\nName: {name}\nClass: Cooltrainer\nPic: {pic}\n'
                                       f'Gender: {gender}\nMusic: Cool\nDouble Battle: No\n'
                                       'AI: Basic Trainer / Smart Switching / PP Stall Prevention\n\n'
                                       'Dragonair\nLevel: 55\n')
    put('src/data/trainers.party', party.rstrip('\n') + '\n')


def install(read, put):
    install_gym(read, put)
    path = f'data/maps/{TOWN}/map.json'
    d = json.loads(read(path))
    d['music'] = TOWN_MUSIC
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
